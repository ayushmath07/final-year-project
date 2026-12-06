"""Rank independently identified component suppliers around recall filing and upload dates."""
import argparse
from hashlib import sha256

import duckdb
import numpy as np
import pandas as pd
import requests

from experiments.boeing_grounding import prior_correlation
from experiments.large_network import DATA, OUT
from experiments.merger_decision_recovery import return_score
from experiments.svb_deposit_recovery import chart_prices
from src.link_screen import price_residuals


PRICE_CACHE = DATA / "nhtsa_cache" / "prices"
EARLY_CLOSES = pd.to_datetime([
    "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24",
])
METHODS = ["upload", "receipt", "prior_corr"]
CHART_SYMBOLS = {"AXL": "DCH"}


def first_session(timestamp, calendar):
    local = pd.Timestamp(timestamp).tz_convert("America/New_York")
    date = local.tz_localize(None).normalize()
    closing_hour = 13 if date in EARLY_CLOSES else 16
    side = "right" if local.hour >= closing_hour else "left"
    offset = calendar.searchsorted(date, side=side)
    if offset + 1 >= len(calendar):
        raise ValueError("two sessions are unavailable after the timestamp")
    return calendar[offset]


def price_panel(cases, download):
    earliest_year = int(cases.year.min())
    start = pd.Timestamp(earliest_year - 2, 12, 20)
    last_anchor = pd.to_datetime(cases.loaded_at, utc=True).max().tz_convert(None).normalize()
    end = last_anchor + pd.Timedelta(days=10)
    frame = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet"), start, end]).df()
    prices = frame.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    prices = prices.loc[prices.SPY.notna()]
    sources = {}
    supplements = set(cases.supplier) | set(cases.automaker)
    required_years = {
        ticker: set(cases.loc[cases.supplier.eq(ticker) | cases.automaker.eq(ticker), "year"] - 1)
        for ticker in supplements
    }
    for ticker, years in sorted(required_years.items()):
        if ticker in prices and all(prices.loc[str(year), ticker].count() >= 231 for year in years):
            sources[ticker] = {"source": "bulk prices", "sha256": ""}
            continue
        symbol = CHART_SYMBOLS.get(ticker, ticker)
        try:
            series = chart_prices(symbol, download, cache=PRICE_CACHE, start=start, end=end)
            prices[ticker] = series.reindex(prices.index)
            checksum = sha256((PRICE_CACHE / f"{symbol}.json").read_bytes()).hexdigest()
            sources[ticker] = {"source": f"Yahoo adjusted close ({symbol})", "sha256": checksum}
        except (OSError, requests.RequestException, ValueError, KeyError, IndexError, TypeError):
            sources[ticker] = {"source": "unavailable supplement", "sha256": ""}
    return prices, sources


def score_case(case, market, calibration, members, supplements):
    receipt = first_session(case.api_received, market.index)
    upload = first_session(case.loaded_at, market.index)
    earliest = min(receipt, upload)
    position = market.index.get_loc(earliest)
    if position == 0:
        raise ValueError(f"missing prior session for {case.campaign}")
    cutoff = market.index[position - 1]
    current = members.start.le(cutoff) & members.end.fillna(cutoff).ge(cutoff)
    eligible = (set(members.loc[current, "ticker"]) | supplements) - {case.automaker}
    response = pd.DataFrame({
        "upload": return_score(market, market.index.get_loc(upload), -1),
        "receipt": return_score(market, market.index.get_loc(receipt), -1),
    }).dropna()
    response = response.loc[sorted(eligible & set(response.index))]
    info = {"campaign": case.campaign, "year": case.year, "automaker": case.automaker,
            "supplier": case.supplier, "family": case.family, "receipt_session": receipt.date(),
            "upload_session": upload.date()}
    if case.automaker not in calibration or case.supplier not in response.index:
        return dict(info, status="missing origin or supplier window"), None, None
    response["prior_corr"] = prior_correlation(calibration, response.index, origin=case.automaker)
    response = response.dropna()
    if case.supplier not in response.index or len(response) < 2:
        return dict(info, status="insufficient prior return coverage"), None, None
    ranks = response.rank(ascending=False).add_suffix("_rank")
    result = dict(info, candidates=len(response), **response.loc[case.supplier].add_suffix("_score").to_dict(),
                  **ranks.loc[case.supplier].to_dict())
    return dict(info, status="scored"), result, response.join(ranks).assign(**info).rename_axis("candidate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="fetch missing supplier-price charts")
    args = parser.parse_args()
    source = pd.read_csv(DATA / "recall_supplier_cohort.csv")
    labels = pd.read_csv(DATA / "recall_supplier_labels.csv")
    cases = source.merge(labels, on="campaign", validate="one_to_many")
    if cases.empty or len(cases) != len(labels):
        raise ValueError("every frozen supplier label needs a sampled campaign")
    for case in cases.itertuples(index=False):
        from_form = str(case.component_manufacturers).split(" | ")
        if case.component_entity not in from_form and pd.isna(case.component_source):
            raise ValueError(f"unverified component-manufacturer name for {case.campaign}")
    PRICE_CACHE.mkdir(parents=True, exist_ok=True)
    prices, provenance = price_panel(cases, args.download)
    membership = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    log_returns = np.log(prices.where(prices.gt(0))).diff()
    coverage, results, rankings = [], [], []
    for year, cohort in cases.groupby("year"):
        start = pd.Timestamp(year - 1, 12, 20)
        market = price_residuals(prices, "SPY", pd.Timestamp(year, 1, 1), prices.index[-1])
        # Keep the last calibration-year session for early January membership queries.
        market = market.reindex(prices.loc[start:].index)
        calibration = log_returns.loc[str(year - 1)]
        for case in cohort.itertuples(index=False):
            check, result, full = score_case(case, market, calibration, membership, set(cohort.supplier))
            provenance_fields = {
                f"{endpoint}_{key}": value
                for endpoint in ("automaker", "supplier")
                for key, value in provenance[getattr(case, endpoint)].items()
            }
            coverage.append(dict(check, **provenance_fields))
            if result is not None:
                results.append(result)
                rankings.append(full)
    pd.DataFrame(coverage).to_csv(OUT / "recall_supplier_price_coverage.csv", index=False)
    if not results:
        raise ValueError("no frozen labels can be scored; see recall_supplier_price_coverage.csv")
    summary = pd.DataFrame(results)
    for method in METHODS:
        summary[f"{method}_percentile"] = 1 - (summary[f"{method}_rank"] - 1) / (summary.candidates - 1)
        summary[f"{method}_top_ten"] = summary[f"{method}_rank"].le(10)
    summary.to_csv(OUT / "recall_supplier_results.csv", index=False)
    pd.concat(rankings).to_csv(OUT / "recall_supplier_rankings.csv")
    metrics = [f"{method}_{metric}" for method in METHODS for metric in ["percentile", "top_ten"]]
    by_family = summary.groupby(["year", "family"])[metrics].mean()
    totals = by_family.groupby("year").mean().join(by_family.groupby("year").size().rename("families"))
    totals.to_csv(OUT / "recall_supplier_summary.csv")
    print(summary[["campaign", "supplier", "candidates", *[f"{m}_rank" for m in METHODS]]].to_string(index=False))
    print(totals.to_string())


if __name__ == "__main__":
    main()
