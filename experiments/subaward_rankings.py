"""Freeze price-only rankings before joining independent federal contract evidence."""
import argparse
import json

import duckdb
import numpy as np
import pandas as pd

from experiments.correlation_review import digest, split_blocks
from experiments.distribution_recovery import OUT, best, cdf_contrasts, fit_thresholds, replicated_score
from experiments.large_network import DATA
from src.link_screen import price_residuals

DEST = OUT / "subawards"
K = 10


def panels(year):
    as_of = pd.Timestamp(year, 6, 30)
    members = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    roster = sorted(set(members.loc[(members.start <= as_of)
                                    & (members.end.isna() | (members.end >= as_of)), "ticker"]))
    quotes = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch' AND ticker IN (SELECT unnest(?))
        """, params=[str(DATA / "prices.parquet"), f"{year-2}-12-20", f"{year}-12-31",
                     [*roster, "SPY"]]).df()
    prices = quotes.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    prices = prices.loc[prices.SPY.notna()]
    residuals = price_residuals(prices, "SPY", f"{year}-07-01", f"{year}-12-31",
                                include_calibration=True).clip(-8, 8)
    prior, full = residuals.loc[str(year - 1)], residuals.loc[str(year)]
    first, second = split_blocks(full)
    eligible = (first.count() >= .90 * len(first)) & (second.count() >= .90 * len(second))
    return [frame.loc[:, eligible].sort_index(axis=1) for frame in (prior, full, first, second)]


def pearson(x, y):
    """Pairwise-complete absolute correlations for every pair of columns."""
    mask_x, mask_y = np.isfinite(x).astype(float), np.isfinite(y).astype(float)
    x, y = np.nan_to_num(x), np.nan_to_num(y)
    n = mask_x.T @ mask_y
    sx, sy = x.T @ mask_y, mask_x.T @ y
    with np.errstate(divide="ignore", invalid="ignore"):
        covariance = x.T @ y - sx * sy / n
        variance_x = (x*x).T @ mask_y - sx*sx/n
        variance_y = mask_x.T @ (y*y) - sy*sy/n
        return np.abs(covariance / np.sqrt(variance_x * variance_y))


def variance_groups(block, source_breaks):
    """Count outcomes and sum squared returns for high/low origin moves."""
    exposure = np.abs(block[:-1])
    targets = block[1:]
    finite = np.isfinite(targets).astype(float)
    energy = np.nan_to_num(targets)**2
    selectors = [exposure <= source_breaks[0], exposure > source_breaks[1]]
    return [(group.astype(float).T @ finite, group.astype(float).T @ energy)
            for group in selectors]


def predictive_scale(train, test):
    """Average held-out Gaussian log-score gain from two scale estimates."""
    counts, energy = map(np.stack, zip(*train))
    check_counts, check_energy = map(np.stack, zip(*test))
    pooled = (energy.sum(axis=0) + 5) / (counts.sum(axis=0) + 5)
    fitted = (energy + 5 * pooled) / (counts + 5)
    gain = (check_counts * np.log(pooled/fitted)
            + check_energy * (1/pooled - 1/fitted)).sum(axis=0)
    total = check_counts.sum(axis=0)
    valid = (counts.min(axis=0) >= 5) & (check_counts.min(axis=0) >= 5)
    return np.divide(gain, 2*total, out=np.full_like(gain, np.nan), where=valid)


def score_matrices(year):
    prior, full, left, right = panels(year)
    candidates = full.columns.to_numpy()
    p, f, a, b = [frame.to_numpy() for frame in (prior, full, left, right)]
    source, target = fit_thresholds(p, p)
    lda, ldb = cdf_contrasts(a, a, source, target), cdf_contrasts(b, b, source, target)
    first, second = variance_groups(a, source), variance_groups(b, source)
    methods = {
        "distribution": replicated_score(lda, ldb),
        "predictive_scale": (predictive_scale(first, second) + predictive_scale(second, first))/2,
        "pearson_lag": pearson(np.concatenate([a[:-1], b[:-1]]), np.concatenate([a[1:], b[1:]])),
        "pearson_full": pearson(f, f),
    }
    return candidates, methods, len(full)


def rank(year):
    candidates, methods, sessions = score_matrices(year)
    DEST.mkdir(parents=True, exist_ok=True)
    rows = []
    for method, scores in methods.items():
        np.fill_diagonal(scores, -np.inf)
        order = best(scores, len(candidates))
        for i, origin in enumerate(candidates):
            top = order[i][order[i] != i][:K]
            rows.extend((origin, candidates[j], method, position, scores[i, j])
                        for position, j in enumerate(top, start=1))
    frame = pd.DataFrame(rows, columns=["origin", "candidate", "method", "rank", "score"])
    output = DEST / f"rankings_{year}.csv"
    frame.to_csv(output, index=False, float_format="%.12g", lineterminator="\n")
    manifest = {"year": year, "origins": len(candidates), "candidates_per_origin": len(candidates)-1,
                "sessions": sessions, "budget": K, "rows": len(frame),
                "prices_sha256": digest(DATA / "prices.parquet"),
                "membership_sha256": digest(DATA / "membership_intervals.parquet"),
                "rankings_sha256": digest(output)}
    (DEST / f"rankings_{year}.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(manifest)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("year", type=int, choices=[2024, 2025])
    rank(cli.parse_args().year)
