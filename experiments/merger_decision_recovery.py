"""Check an externally dated directional screen on proposed merger counterparties."""
import argparse
import json

import duckdb
import numpy as np
import pandas as pd

from experiments.boeing_grounding import prior_correlation
from experiments.large_network import DATA, OUT, SECTOR
from src.link_screen import price_residuals


def prepare(event, membership):
    year = event.decision_date.year
    start = pd.Timestamp(year - 2, 12, 20)
    end = event.decision_date + pd.Timedelta(days=12)
    frame = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet"), start, end]).df()
    calendar = pd.DatetimeIndex(frame.loc[frame.ticker.eq("SPY"), "date"]).sort_values()
    cutoff = calendar[calendar < event.decision_date][-1]
    current = membership.start.le(cutoff) & membership.end.fillna(cutoff).ge(cutoff)
    ticker_set = set(membership.loc[current, "ticker"]) | {"SPY", event.acquirer, event.target, *SECTOR}
    prices = frame.loc[frame.ticker.isin(ticker_set)].pivot(
        index="date", columns="ticker", values="adj_close"
    ).reindex(calendar)
    return prices, end


def return_score(sample, position, sign):
    return sign * sample.iloc[position:position + 2].sum(min_count=2)


def target_fraction(values, target):
    ranks = values.dropna().rank(ascending=False)
    if target not in ranks or len(ranks) < 2:
        return np.nan
    return (ranks[target] - 1) / (len(ranks) - 1)


def evaluate(event, membership, additional=None):
    prices, end = prepare(event, membership)
    if additional is not None:
        prices = prices.join(additional, how="left", validate="one_to_one")
    expected = {event.acquirer, event.target}
    info = {"acquirer": event.acquirer, "target": event.target, "decision_date": event.decision_date.date()}
    if not expected <= set(prices.columns):
        absent = sorted(expected - set(prices.columns))
        return dict(info, status=f"bulk prices unavailable for {' and '.join(absent)}"), None, None
    market_prices = prices.drop(columns=SECTOR, errors="ignore")
    start = pd.Timestamp(event.decision_date.year, 1, 1)
    market = price_residuals(market_prices, "SPY", start, end)
    session = market.index.searchsorted(event.decision_date)
    window = market.iloc[session:session + 2]
    if len(window) != 2 or not expected <= set(window.dropna(axis=1).columns):
        return dict(info, status="insufficient calibration or event-window prices"), None, None

    scores = return_score(market, session, event.target_sign).drop(index=event.acquirer).dropna().to_frame("event")
    roster = scores.index
    industry_factors = [name for name in SECTOR if name in prices]
    industry = price_residuals(prices, "SPY", start, end, sector_etfs=industry_factors)
    scores["sector_event"] = return_score(industry, session, event.target_sign)
    scores["pre_event"] = return_score(market, session - 2, event.target_sign)
    prior = np.log(market_prices.where(market_prices > 0)).diff().loc[str(event.decision_date.year - 1)]
    scores["prior_corr"] = prior_correlation(prior, roster, origin=event.acquirer)
    past_positions = range(max(0, session - 65), session - 5)
    if not past_positions:
        raise ValueError(f"no eligible prior windows for {event.acquirer} on {event.decision_date.date()}")

    comparison_sample = market.loc[:, [event.acquirer, *roster]]
    past = pd.DataFrame([return_score(comparison_sample, i, event.target_sign) for i in past_positions],
                        index=comparison_sample.index[list(past_positions)])
    largest_move = past[event.acquirer].abs().idxmax()
    scores["largest_acquirer_move"] = past.loc[largest_move, roster]

    event_fraction = target_fraction(scores.event, event.target)
    comparisons = past.loc[:, roster].apply(target_fraction, axis=1, target=event.target).dropna()
    ranks = scores.rank(ascending=False)
    target_ranks = ranks.loc[event.target].add_suffix("_rank").to_dict()
    summary = dict(info, first_session=window.index[0].date(), second_session=window.index[1].date(),
                   candidates=len(scores), target_sign=event.target_sign,
                   target_two_session_z=float(window[event.target].sum()),
                   acquirer_max_abs_z=float(window[event.acquirer].abs().max()),
                   largest_move_date=largest_move.date(), prior_windows=len(comparisons),
                   prior_windows_at_least_actual=int(comparisons.le(event_fraction).sum()),
                   prior_corr_candidates=int(scores.prior_corr.count()),
                   largest_move_candidates=int(scores.largest_acquirer_move.count()), **target_ranks)
    full = scores.join(ranks.add_suffix("_rank")).assign(**info).rename_axis("candidate")
    return dict(info, status="scored"), summary, full.sort_values("event_rank")


def load_aci():
    chart = json.loads((DATA / "merger_aci_chart.json").read_text(encoding="utf-8"))["chart"]["result"][0]
    metadata = chart["meta"]
    if (metadata["symbol"], metadata["currency"], metadata["exchangeTimezoneName"]) != ("ACI", "USD", "America/New_York"):
        raise ValueError("ACI price chart identity does not match the supplemental case")
    dates = pd.to_datetime(chart["timestamp"], unit="s", utc=True).tz_convert("America/New_York")
    adjusted = chart["indicators"]["adjclose"][0]["adjclose"]
    return pd.Series(adjusted, index=dates.tz_localize(None).normalize(), name="ACI", dtype=float)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supplement", action="store_true", help="evaluate only the separate Kroger and Albertsons case")
    args = parser.parse_args()
    events = pd.read_csv(DATA / "merger_decisions.csv", parse_dates=["decision_date"])
    additional = None
    prefix = "merger_decision"
    if args.supplement:
        events = events.loc[events.acquirer.eq("KR") & events.target.eq("ACI")]
        additional = load_aci()
        prefix = "merger_decision_supplement"
    membership = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    coverage, summary, rankings = [], [], []
    for event in events.itertuples(index=False):
        status, result, full = evaluate(event, membership, additional)
        coverage.append(status)
        if result is not None:
            summary.append(result)
            rankings.append(full)
    pd.DataFrame(coverage).to_csv(OUT / f"{prefix}_coverage.csv", index=False)
    table = pd.DataFrame(summary)
    table.to_csv(OUT / f"{prefix}_summary.csv", index=False)
    pd.concat(rankings).to_csv(OUT / f"{prefix}_rankings.csv")
    print(table.to_string(index=False))
    print(pd.DataFrame(coverage).to_string(index=False))


if __name__ == "__main__":
    main()
