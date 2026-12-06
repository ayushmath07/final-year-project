"""Rank Huawei suppliers on independently dated policy announcements."""
from hashlib import sha256

import duckdb
import numpy as np
import pandas as pd

from experiments.boeing_grounding import prior_correlation
from experiments.large_network import DATA, OUT
from experiments.merger_decision_recovery import return_score
from experiments.svb_deposit_recovery import chart_prices
from experiments.uaw_strike_recovery import concordance
from src.link_screen import price_residuals


CACHE = DATA / "huawei_charts"
START = pd.Timestamp("2017-12-20")
END = pd.Timestamp("2020-09-10")
METHODS = ("market_response", "sector_response", "prior_industry")


def prepare_prices(supplier_names):
    frame = duckdb.sql("""
        SELECT date, ticker, adj_close, close * volume AS turnover FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet"), START, END]).df()
    prices = frame.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    prices = prices.loc[prices.SPY.notna()]
    turnover = frame.pivot(index="date", columns="ticker", values="turnover").reindex(prices.index)
    sources = {}
    for ticker in sorted(supplier_names):
        path = CACHE / f"{ticker}.json"
        archive = CACHE / f"{ticker}_kaggle.csv"
        if ticker in prices:
            sources[ticker] = ("bulk prices", "")
        elif path.is_file():
            downloaded = chart_prices(ticker, False, cache=CACHE, start=START, end=END)
            prices[ticker] = downloaded.reindex(prices.index)
            chart = pd.read_json(path, typ="series")
            raw = chart["indicators"]["quote"][0]
            value = np.asarray(raw["close"], dtype=float) * np.asarray(raw["volume"], dtype=float)
            turnover[ticker] = pd.Series(value, index=downloaded.index).reindex(prices.index)
            sources[ticker] = ("Yahoo adjusted close", sha256(path.read_bytes()).hexdigest())
        elif archive.is_file():
            snapshot = pd.read_csv(archive, parse_dates=["Date"], index_col="Date")
            if snapshot.empty or not snapshot.index.is_monotonic_increasing or not snapshot.index.is_unique:
                raise ValueError(f"invalid historical snapshot for {ticker}")
            prices[ticker] = snapshot["Adj Close"].reindex(prices.index)
            turnover[ticker] = (snapshot.Close * snapshot.Volume).reindex(prices.index)
            sources[ticker] = ("April 2020 public Kaggle snapshot", sha256(archive.read_bytes()).hexdigest())
        else:
            sources[ticker] = ("no price history in current sources", "")
    return prices, turnover, sources


def event_responses(residuals, events):
    return pd.DataFrame({
        event.event: return_score(residuals, residuals.index.get_loc(event.first_session), event.sign)
        for event in events.itertuples(index=False)
    })


def outcome(score, controls):
    comparison = []
    for supplier, peers in controls.items():
        sample = score.loc[peers]
        comparison.append(((score[supplier] > sample) + .5 * (score[supplier] == sample)).mean())
    return float(np.mean(comparison))


def matched_controls(features, eligible, known):
    standardized = (features - features.mean()) / features.std()
    pool = standardized.loc[sorted(eligible - known)]
    if len(pool) < 10 or not np.isfinite(standardized.to_numpy()).all():
        raise ValueError("incomplete comparison features")
    return {
        supplier: (pool - standardized.loc[supplier]).pow(2).sum(axis=1).nsmallest(10).index
        for supplier in sorted(eligible & known)
    }


def calendar_checks(market, events, controls):
    locations = market.index.get_indexer(events.first_session)
    offsets = locations - locations[0]
    rows = []
    matched_names = set(controls) | {name for peers in controls.values() for name in peers}
    for start in range(locations[0] - 6 - offsets[-1], -1, -1):
        sample = pd.DataFrame({
            event.event: return_score(market, start + offset, event.sign)
            for offset, event in zip(offsets, events.itertuples(index=False), strict=True)
        }).dropna()
        if len(sample) < .90 * market.shape[1] or not matched_names <= set(sample.index):
            continue
        composite = sample.rank(pct=True).mean(axis=1)
        rows.append({"first_window_start": market.index[start].date(),
                     "second_window_start": market.index[start + offsets[-1]].date(),
                     "matched_win": outcome(composite, controls)})
        if len(rows) == 60:
            break
    return pd.DataFrame(rows)


def analyze_year(year, events, exposure, prices, turnover, sources, membership):
    start = pd.Timestamp(year, 1, 1)
    stop = events.first_session.max() + pd.Timedelta(days=10)
    main = events.loc[events.primary.eq(1)]
    cutoff = prices.index[prices.index < main.first_session.min()][-1]
    active = membership.start.le(cutoff) & membership.end.fillna(cutoff).ge(cutoff)
    known = set(exposure.index)
    names = sorted((set(membership.loc[active, "ticker"]) | known) & set(prices.columns) - {"SPY", "SOXX"})
    value = prices.loc[:, ["SPY", "SOXX", *names]]
    calibration = np.log(value.where(value.gt(0))).diff().loc[str(year - 1)]
    market = price_residuals(value.drop(columns="SOXX"), "SPY", start, stop)
    sector = price_residuals(value, "SPY", start, stop, sector_etfs=["SOXX"])
    market_event = event_responses(market, events)
    sector_event = event_responses(sector, events)
    index = market_event.loc[:, main.event].dropna().index.intersection(sector_event.loc[:, main.event].dropna().index)
    affinity = prior_correlation(calibration, index, origin="SOXX").dropna()
    features = pd.DataFrame({"affinity": affinity, "log_vol": np.log(calibration.std()),
                             "log_turnover": np.log(turnover.loc[str(year - 1)].where(turnover.gt(0)).median())})
    features = features.loc[affinity.index].replace([np.inf, -np.inf], np.nan).dropna()
    eligible = set(features.index)
    controls = matched_controls(features, eligible, known)
    if len(controls) < 2:
        raise ValueError(f"fewer than two verified suppliers can be compared in {year}")

    roster = features.index.sort_values()
    market_event, sector_event = market_event.loc[roster], sector_event.loc[roster]
    scores = pd.DataFrame({
        "market_response": market_event[main.event].rank(pct=True).mean(axis=1),
        "sector_response": sector_event[main.event].rank(pct=True).mean(axis=1),
        "prior_industry": affinity.reindex(roster),
    })
    ranks = scores.rank(ascending=False).add_suffix("_rank")
    share = exposure.share_pct.reindex(roster).dropna()
    higher, lower = np.where(share.to_numpy()[:, None] > share.to_numpy())
    comparisons = share.index[higher], share.index[lower]
    annual = share.loc[~exposure.loc[share.index, "basis"].str.contains("First six months")]
    annual_high, annual_low = np.where(annual.to_numpy()[:, None] > annual.to_numpy())
    annual_comparisons = annual.index[annual_high], annual.index[annual_low]
    placebo = calendar_checks(market.loc[:, roster], main, controls)
    if placebo.empty:
        raise ValueError(f"no comparable prior calendars available in {year}")

    summary = []
    linked = pd.Index(sorted(controls))
    for method in METHODS:
        wins = outcome(scores[method], controls)
        summary.append(dict(year=year, method=method, candidates=len(roster), documented=len(known),
                            covered=len(linked), matched_win=wins,
                            top_ten=ranks.loc[linked, f"{method}_rank"].le(10).sum(),
                            share_pairs=len(higher), share_concordance=concordance(scores[method], comparisons),
                            annual_share_pairs=len(annual_high),
                            annual_share_concordance=concordance(scores[method], annual_comparisons),
                            prior_calendars=len(placebo) if method == "market_response" else np.nan,
                            calendars_at_least_observed=placebo.matched_win.ge(wins - 1e-12).sum()
                            if method == "market_response" else np.nan))

    cases = []
    for event in events.event:
        event_values = market_event[event]
        complete = set(event_values.dropna().index) & set(sector_event[event].dropna().index)
        related_controls = {name: peers for name, peers in controls.items() if {name, *peers} <= complete}
        cases.append(dict(year=year, event=event, comparisons=len(related_controls),
                          matched_win=outcome(event_values, related_controls) if related_controls else np.nan,
                          suppliers_with_expected_sign=event_values.loc[linked].gt(0).sum(),
                          suppliers_with_returns=event_values.loc[linked].count(),
                          sector_matched_win=outcome(sector_event[event], related_controls)
                          if related_controls else np.nan))

    coverage = []
    for ticker in exposure.index:
        price_source, digest = sources[ticker]
        coverage.append(dict(year=year, ticker=ticker, scored=ticker in controls,
                             price_source=price_source, sha256=digest, controls="|".join(controls.get(ticker, []))))
    full = (scores.join(ranks).join(market_event.add_prefix("market_")).join(sector_event.add_prefix("sector_"))
            .assign(year=year, confirmed=roster.isin(known), reported_share_pct=share).rename_axis("ticker"))
    return pd.DataFrame(summary), pd.DataFrame(cases), full, pd.DataFrame(coverage), placebo.assign(year=year)


def main():
    events = pd.read_csv(DATA / "huawei_policy_events.csv", parse_dates=["first_session"])
    labels = pd.read_csv(DATA / "huawei_supplier_exposure.csv", index_col="ticker")
    prices, turnover, sources = prepare_prices(set(labels.index))
    members = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    results = []
    for year, calendar in events.groupby(events.first_session.dt.year):
        exposure = labels.loc[labels.first_year.le(year) & labels.last_year.ge(year)]
        results.append(analyze_year(year, calendar, exposure, prices, turnover, sources, members))
    names = ("summary", "events", "rankings", "coverage", "placebo")
    for name, frames in zip(names, zip(*results, strict=True), strict=True):
        table = pd.concat(frames)
        table.to_csv(OUT / f"huawei_policy_{name}.csv", index=name == "rankings")
        if name in ("summary", "events"):
            print(table.to_string(index=False))


if __name__ == "__main__":
    main()
