"""Test whether staggered 2023 UAW strikes rank independently measured supplier exposures."""
import argparse
from hashlib import sha256

import duckdb
import numpy as np
import pandas as pd
import requests

from experiments.boeing_grounding import prior_correlation
from experiments.large_network import DATA, OUT
from experiments.svb_deposit_recovery import chart_prices
from src.link_screen import price_residuals


START = pd.Timestamp("2021-12-20")
END = pd.Timestamp("2023-10-24")
STRIKE_START = pd.Timestamp("2023-09-15")
CACHE = DATA / "uaw_charts"
# American Axle common stock changed its ticker without a change of CUSIP.
CHART_SYMBOLS = {"AXL": "DCH"}


def load_prices(roster, extra, sessions, download):
    frame = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet"), START, END]).df()
    prices = frame[frame.ticker.isin(roster | extra)].pivot(
        index="date", columns="ticker", values="adj_close"
    ).sort_index()
    prices = prices.loc[prices.SPY.notna()]
    if not set(sessions) <= set(prices.index):
        raise ValueError("a frozen reaction session is missing from the market calendar")
    coverage = []
    for ticker in sorted(extra):
        source = "bulk prices"
        digest = ""
        error = ""
        if (ticker not in prices or prices.loc["2022", ticker].count() < 231
                or prices.loc[sessions, ticker].isna().any()):
            symbol = CHART_SYMBOLS.get(ticker, ticker)
            try:
                series = chart_prices(symbol, download, cache=CACHE, start=START, end=END)
                prices[ticker] = series.reindex(prices.index)
                source = f"Yahoo Finance adjusted close ({symbol})"
                digest = sha256((CACHE / f"{symbol}.json").read_bytes()).hexdigest()
            except (OSError, requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
                source = "unavailable supplement"
                error = str(exc)
        if ticker not in prices:
            prices[ticker] = np.nan
        coverage.append({"ticker": ticker, "source": source, "sha256": digest, "error": error,
                         "calibration_closes": int(prices.loc["2022", ticker].count()),
                         "reaction_closes": int(prices.loc[sessions, ticker].count())})
    return prices, pd.DataFrame(coverage)


def concordance(scores, ordered_pairs):
    higher, lower = ordered_pairs
    if len(higher) == 0:
        return np.nan
    delta = scores.reindex(higher).to_numpy() - scores.reindex(lower).to_numpy()
    if not np.isfinite(delta).all():
        return np.nan
    return float(np.mean((delta > 0) + 0.5 * (delta == 0)))


def evaluate(event, market, sector, prior, members, labels, extra, exclusions):
    date = event.first_session
    cutoff = market.index[market.index.get_loc(date) - 1]
    current = members.start.le(cutoff) & members.end.fillna(cutoff).ge(cutoff)
    roster = (set(members.loc[current, "ticker"]) | extra) - exclusions
    prices = (-market.loc[date]).dropna()
    candidates = sorted(roster & set(prices.index))
    if event.origin not in market.columns or not np.isfinite(market.loc[date, event.origin]):
        raise ValueError(f"missing reaction or calibration prices for {event.origin}")
    scores = prior_correlation(prior, candidates, origin=event.origin).dropna().to_frame("prior_corr")
    scores["event"] = prices
    scores["sector_event"] = -sector.loc[date]
    exposure = labels[event.origin].dropna()
    eligible = exposure.index.intersection(scores.index)
    observed = exposure.loc[eligible]
    pairs = np.where(observed.to_numpy()[:, None] > observed.to_numpy())
    ordered_pairs = observed.index[pairs[0]], observed.index[pairs[1]]
    metrics = {f"{column}_wins": concordance(scores[column], ordered_pairs) for column in scores}
    ranks = scores.rank(ascending=False).add_suffix("_rank")
    info = {"origin": event.origin, "first_session": date.date(), "primary": bool(event.primary)}
    output = scores.join(ranks).assign(exposure_pct=exposure, **info).rename_axis("candidate")
    summary = dict(info, candidates=len(scores), known_exposures=len(exposure),
                   scored_exposures=len(eligible), pairs=len(pairs[0]),
                   origin_market_z=market.loc[date, event.origin], **metrics)
    return summary, output.sort_values("event_rank"), ordered_pairs


def shifted_sessions(market, events, comparisons):
    dates = events.first_session.tolist()
    positions = market.index.get_indexer(dates)
    offsets = positions - positions[0]
    last_prior = market.index.searchsorted(STRIKE_START) - 1
    windows = []
    for start in range(last_prior - offsets[-1], -1, -1):
        selected = market.iloc[start + offsets]
        wins = [concordance(-row, pairs)
                for (_, row), pairs in zip(selected.iterrows(), comparisons, strict=True)]
        if not np.isfinite(wins).all():
            continue
        row = {f"{origin}_session": date.date() for origin, date in zip(events.origin, selected.index, strict=True)}
        windows.append(dict(row, event_wins=float(np.mean(wins))))
        if len(windows) == 60:
            break
    return pd.DataFrame(windows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="fetch price supplements missing from the local cache")
    args = parser.parse_args()
    events = pd.read_csv(DATA / "uaw_strike_events.csv", parse_dates=["first_session"]).sort_values("first_session")
    labels = pd.read_csv(DATA / "uaw_supplier_exposures.csv", index_col="supplier").rename(
        columns={"ford_pct": "F", "stellantis_pct": "STLA", "gm_pct": "GM"}
    )
    members = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    exclusions = set(events.origin) | {"SPY", "XLY"}
    suppliers = set(labels.index)
    prices, coverage = load_prices(set(members.ticker), suppliers | exclusions, events.first_session, args.download)
    coverage.to_csv(OUT / "uaw_strike_coverage.csv", index=False)
    missing = coverage.loc[coverage.source.eq("unavailable supplement"), "ticker"]
    if not missing.empty:
        raise ValueError(f"missing frozen price coverage for {', '.join(missing)}; see uaw_strike_coverage.csv")
    prior = np.log(prices.where(prices > 0)).diff().loc["2022"]
    market = price_residuals(prices.drop(columns="XLY"), "SPY", "2023-01-01", END)
    sector = price_residuals(prices, "SPY", "2023-01-01", END, sector_etfs=["XLY"])
    summaries, rankings, primary_pairs = [], [], []
    for event in events.itertuples(index=False):
        stats, full, comparison = evaluate(event, market, sector, prior, members, labels, suppliers, exclusions)
        if stats["scored_exposures"] != stats["known_exposures"] or not np.isfinite(stats["sector_event_wins"]):
            raise ValueError(f"incomplete scores for {event.origin} on {event.first_session.date()}")
        summaries.append(stats)
        rankings.append(full)
        if event.primary:
            primary_pairs.append(comparison)
    summary = pd.DataFrame(summaries)
    primary = summary.loc[summary.primary]
    placebo = shifted_sessions(market, events.loc[events.primary.eq(1)], primary_pairs)
    if len(placebo) != 60:
        raise ValueError("insufficient complete pre-strike windows for calibration")
    aggregate = primary[["event_wins", "prior_corr_wins", "sector_event_wins"]].mean().to_dict()
    aggregate["shifted_windows"] = len(placebo)
    aggregate["shifted_at_least_actual"] = int(placebo.event_wins.ge(aggregate["event_wins"] - 1e-12).sum())
    summary.to_csv(OUT / "uaw_strike_summary.csv", index=False)
    pd.DataFrame([aggregate]).to_csv(OUT / "uaw_strike_primary.csv", index=False)
    pd.concat(rankings).to_csv(OUT / "uaw_strike_rankings.csv")
    placebo.to_csv(OUT / "uaw_strike_placebo.csv", index=False)
    print(summary.to_string(index=False))
    print(pd.DataFrame([aggregate]).to_string(index=False))


if __name__ == "__main__":
    main()
