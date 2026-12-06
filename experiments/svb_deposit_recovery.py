"""Recover documented Silicon Valley Bank deposit exposures after the March 2023 run."""
import argparse
import json

import duckdb
import numpy as np
import pandas as pd
import requests

from experiments.boeing_grounding import prior_correlation, win_rate
from experiments.large_network import DATA, OUT
from src.link_screen import price_residuals


START = pd.Timestamp("2021-12-23")
END = pd.Timestamp("2023-04-30")
EVENT = ["2023-03-09", "2023-03-10"]
GUARANTEE = "2023-03-13"
CACHE = DATA / "svb_charts"
# The same Sangamo common stock moved from Nasdaq to OTC in May 2026.
CHART_SYMBOLS = {"SGMO": "SGMOQ"}


def chart_prices(name, download, *, cache=CACHE, start=START, end=END):
    path = cache / f"{name}.json"
    if not path.is_file() and download:
        params = {
            "period1": int(start.tz_localize("UTC").timestamp()),
            "period2": int((end + pd.Timedelta(days=1)).tz_localize("UTC").timestamp()),
            "interval": "1d",
        }
        result = requests.get(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{name}", params=params,
            headers={"User-Agent": "Mozilla/5.0"}, timeout=15,
        )
        result.raise_for_status()
        chart = result.json()["chart"]["result"][0]
    else:
        chart = json.loads(path.read_text(encoding="utf-8"))
    meta = chart["meta"]
    if (meta["symbol"], meta["currency"], meta["exchangeTimezoneName"]) != (name, "USD", "America/New_York"):
        raise ValueError("chart symbol, currency or timezone mismatch")
    dates = pd.to_datetime(chart["timestamp"], unit="s", utc=True).tz_convert("America/New_York")
    values = chart["indicators"]["adjclose"][0]["adjclose"]
    series = pd.Series(values, index=dates.tz_localize(None).normalize(), name=name, dtype=float)
    if not series.index.is_unique or series.dropna().empty:
        raise ValueError("missing or duplicated adjusted closing prices")
    if not path.is_file():
        cache.mkdir(exist_ok=True)
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(chart), encoding="utf-8")
        temporary.replace(path)
    return series


def load_prices(labels, download):
    members = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    cutoff = pd.Timestamp("2023-03-08")
    roster = members.loc[members.start.le(cutoff) & members.end.fillna(cutoff).ge(cutoff), "ticker"]
    frame = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet"), START, END]).df()
    frame = frame[frame.ticker.isin([*roster, *labels, "SIVB", "SPY", "XBI"])]
    prices = frame.pivot(index="date", columns="ticker", values="adj_close")
    prices = prices.loc[prices.SPY.notna()]
    provenance = {}
    for ticker in sorted(set(labels) | {"XBI"}):
        if ticker in prices and prices.loc["2022", ticker].count() >= 231:
            provenance[ticker] = "bulk prices"
            continue
        symbol = CHART_SYMBOLS.get(ticker, ticker)
        try:
            series = chart_prices(symbol, download)
        except (OSError, requests.RequestException, ValueError, KeyError, IndexError, TypeError):
            provenance[ticker] = "no usable history"
            continue
        prices[ticker] = series.reindex(prices.index)
        provenance[ticker] = f"cached Yahoo chart ({symbol})"
    if "XBI" not in prices:
        raise ValueError("XBI history required for the frozen industry comparison")
    return prices, pd.Series(provenance, name="price_source")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="retrieve missing price histories")
    args = parser.parse_args()
    labels = pd.read_csv(DATA / "svb_2023_counterparties.csv").set_index("ticker", verify_integrity=True)
    prices, provenance = load_prices(labels.index, args.download)
    market = price_residuals(prices.drop(columns="XBI"), "SPY", "2023-01-01", END)
    industry = price_residuals(prices, "SPY", "2023-01-01", END, sector_etfs=["XBI"])
    calibration = np.log(prices.where(prices > 0)).diff().loc["2022"]
    scores = pd.DataFrame({
        "run": -market.loc[EVENT].sum(min_count=2),
        "industry_adjusted_run": -industry.loc[EVENT].sum(min_count=2),
        "guarantee": market.loc[GUARANTEE],
    }).drop(index="SIVB").dropna(subset=["run"])
    scores["prior_corr"] = prior_correlation(calibration, scores.index, origin="SIVB")
    methods = scores.columns.to_list()
    ranks = scores.join(scores.rank(ascending=False).add_suffix("_rank")).rename_axis("ticker").join(labels)
    coverage = labels.join(provenance).join(scores.notna().add_suffix("_available")).fillna(
        {f"{method}_available": False for method in methods}
    )
    study = coverage[coverage.life_sciences.eq(1) & coverage[[f"{m}_available" for m in methods]].all(axis=1)]
    depositors = study.index[study.deposit.eq(1)]
    controls = study.index[study.deposit.eq(0)]
    if len(depositors) < 2 or len(controls) < 2:
        raise ValueError("insufficient complete cases among documented firms")

    focal_day = market.index.get_loc(pd.Timestamp(EVENT[0]))
    placebo = []
    for index in range(59):
        if abs(index - focal_day) <= 5:
            continue
        window = market.iloc[index:index + 2][study.index]
        if window.notna().all().all():
            placebo.append({
                "window_start": window.index[0].date(),
                "win_rate": win_rate(-window.sum(), depositors, controls),
            })
    placebo = pd.DataFrame(placebo)
    summary = []
    for name, exposed in (("all", depositors), ("exclude_savara", depositors.drop("SVRA", errors="ignore"))):
        summary.append({
            "sample": name, "candidates": len(scores), "depositors": len(exposed), "verified_controls": len(controls),
            **{method: win_rate(scores[method], exposed, controls) for method in methods},
        })
    summary = pd.DataFrame(summary)
    ranks.sort_values("run_rank").to_csv(OUT / "svb_2023_rankings.csv")
    coverage.to_csv(OUT / "svb_2023_coverage.csv")
    summary.to_csv(OUT / "svb_2023_summary.csv", index=False)
    placebo.to_csv(OUT / "svb_2023_placebo.csv", index=False)
    print(summary.to_string(index=False))
    print("Placebos matching or exceeding actual:", placebo.win_rate.ge(summary.iloc[0].run).sum(), "of", len(placebo))
    print("March 9 standardized SIVB return:", market.at[EVENT[0], "SIVB"])


if __name__ == "__main__":
    main()
