"""Evaluate replicated changes in lagged return distributions without correlation."""
import argparse
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from experiments.correlation_review import DEST, cohort_edges, digest, split_blocks

OUT = DEST.parent / "distribution_recovery"
LEVELS = [.2, .4, .6, .8]


def fit_thresholds(origins, destinations):
    source = np.nanquantile(np.abs(origins), [1/3, 2/3], axis=0)
    target = np.nanquantile(destinations, LEVELS, axis=0)
    return source, target


def cdf_contrasts(origins, destinations, source, target):
    """Return origin × destination × cutoff contrasts at lag one."""
    magnitude = np.abs(origins[:-1])
    valid_origin = np.isfinite(magnitude)
    low = (valid_origin & (magnitude <= source[0])).astype(float).T
    high = (valid_origin & (magnitude > source[1])).astype(float).T
    future = destinations[1:]
    available = np.isfinite(future).astype(float)
    count_low, count_high = low @ available, high @ available
    cut = (np.isfinite(future[:, :, None]) & (future[:, :, None] <= target.T))
    cut = cut.reshape(len(future), -1).astype(float)
    shape = (*count_low.shape, len(target))
    with np.errstate(divide="ignore", invalid="ignore"):
        contrast = ((high @ cut).reshape(shape) / count_high[:, :, None]
                    - (low @ cut).reshape(shape) / count_low[:, :, None])
    contrast[np.minimum(count_low, count_high) < 5] = np.nan
    return contrast


def replicated_score(left, right):
    return np.mean(left * right, axis=-1)


def paired_returns(a, b, origins, destinations):
    origin = np.concatenate([a[:-1, origins], b[:-1, origins]])
    future = np.concatenate([a[1:, destinations], b[1:, destinations]])
    return origin, future


def pearson_one(origin, candidates):
    # pandas uses pairwise complete observations and the same absolute Pearson as the archive.
    return pd.DataFrame(candidates).corrwith(pd.Series(origin)).abs().to_numpy()


def best(values, k):
    """Column order breaks ties. Missing scores remain eligible at the end."""
    return np.argsort(-np.where(np.isfinite(values), values, -np.inf), axis=-1, kind="stable")[..., :k]


def simulation(sessions=504):
    rows = []
    origins, targets, budget = 120, 160, 4
    end = 252 + sessions
    midpoint = 252 + sessions // 2
    for seed in range(20):
        rng = np.random.default_rng(271800 + seed)
        source = rng.normal(size=(end + 1, origins))
        intervention = rng.normal(size=source.shape)
        noise = rng.normal(size=(end + 1, targets))
        edges = np.zeros((origins, targets), dtype=bool)
        for row in edges:
            row[rng.choice(targets, size=2, replace=False)] = True

        def destination(exposure):
            scale = 1 + 1.8 * ((np.abs(exposure[:-1]) > 1.15).astype(float) @ edges)
            observed = noise.copy()
            observed[1:] *= scale
            return observed

        observed = destination(source)
        masked = destination(source.copy())
        np.testing.assert_array_equal(observed, masked)
        for arm, x, y in (
            ("passive_direct", source, observed),
            ("randomized_direct", intervention, destination(intervention)),
            ("randomized_latent", intervention, masked),
            ("independent", source, noise),
        ):
            thresholds = fit_thresholds(x[:252], y[:252])
            first, second = slice(252, midpoint - 5), slice(midpoint, end)
            left = cdf_contrasts(x[first], y[first], *thresholds)
            right = cdf_contrasts(x[second], y[second], *thresholds)
            distribution = replicated_score(left, right)
            px = np.concatenate([x[first][:-1], x[second][:-1]])
            py = np.concatenate([y[first][1:], y[second][1:]])
            px = (px - px.mean(0)) / px.std(0)
            py = (py - py.mean(0)) / py.std(0)
            pearson = np.abs(px.T @ py) / len(px)
            for name, score in (("distribution", distribution), ("pearson_lag", pearson)):
                hits = np.take_along_axis(edges, best(score, budget), axis=1).sum()
                rows.append((seed, arm, name, hits, int(edges.sum()), origins * budget,
                             np.nanmean(score[edges]), np.nanmean(score[~edges])))
    return pd.DataFrame(rows, columns=["seed", "arm", "method", "reference_hits", "reference_edges",
                                       "reviews", "edge_score_mean", "other_score_mean"])


def real():
    records, leads = [], []
    hashes = {
        2025: "b7991ab1bb259d813c3b91152d701d71cfcec36c66bd23136d6f703d66d02241",
        2026: "cbaabe3da1534ed162cb2c82548d78222225e3c66ca48b14bf9551da941f366a",
    }
    for cohort, year, start in (("2025 H2", 2025, "2025-07-01"), ("FY2026", 2026, "2026-01-01")):
        path = DEST / f"prepared_{year}.parquet"
        if digest(path) != hashes[year]:
            raise ValueError(f"Unexpected input {path}")
        panel = duckdb.read_parquet(str(path)).df().set_index("date").sort_index()
        prior = panel.loc[str(year-1)]
        for (origin, end), group in cohort_edges(cohort).groupby(["customer", "end"]):
            full = panel.loc[start:end]
            a, b = split_blocks(full)
            eligible = panel.columns[(a.count() >= .90*len(a)) & (b.count() >= .90*len(b))
                                     & (prior.count() >= 230)].sort_values()
            if origin not in eligible:
                continue
            candidates = eligible.drop(origin)
            x, y = [origin], candidates
            thresholds = fit_thresholds(prior[x].to_numpy(), prior[y].to_numpy())
            left = cdf_contrasts(a[x].to_numpy(), a[y].to_numpy(), *thresholds)
            right = cdf_contrasts(b[x].to_numpy(), b[y].to_numpy(), *thresholds)
            distribution = replicated_score(left, right)[0]
            chosen = [origin, *candidates]
            lx, ly = paired_returns(a[chosen].to_numpy(), b[chosen].to_numpy(), 0, slice(1, None))
            lag = pearson_one(lx, ly)
            full_pearson = full[y].corrwith(full[origin]).abs().to_numpy()
            covered = set(group.supplier).intersection(candidates)
            values = {"distribution": distribution, "pearson_lag": lag, "pearson_full": full_pearson}
            for method, score in values.items():
                top = candidates[best(score, 10)]
                records.append((cohort, origin, end, method, len(candidates), len(group), len(covered),
                                len(top), len(covered.intersection(top)), min(len(covered), len(top)),
                                int(np.isfinite(score).sum())))
                leads.extend((cohort, origin, end, method, rank, ticker, score[candidates.get_loc(ticker)],
                              ticker in covered) for rank, ticker in enumerate(top, 1))
    windows = pd.DataFrame(records, columns=["cohort", "origin", "end", "method", "candidates", "labels",
                                             "covered", "reviews", "hits", "oracle_hits", "scored"])
    ranks = pd.DataFrame(leads, columns=["cohort", "origin", "end", "method", "rank", "candidate",
                                        "score", "documented"])
    summary = []
    for cohort, sub in windows.groupby("cohort"):
        metrics = sub.groupby(["origin", "method"]).hits.mean().unstack()
        draws = np.random.default_rng(271801).integers(len(metrics), size=(10000, len(metrics)))
        reference = sub.loc[sub.method.eq("pearson_full"), "hits"].sum()
        for method, rows in sub.groupby("method"):
            delta = (metrics[method] - metrics.pearson_full).to_numpy()
            lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
            summary.append((cohort, method, len(metrics), len(rows), rows.reviews.sum(), rows.hits.sum(),
                            rows.oracle_hits.sum(), rows.oracle_hits.sum() / reference if reference else np.nan,
                            delta.mean(), float(lo), float(hi)))
    return windows, ranks, pd.DataFrame(summary, columns=[
        "cohort", "method", "origins", "lists", "reviews", "hits", "oracle_hits", "max_ratio_vs_pearson_full",
        "paired_delta_hits_per_ten", "paired_lo95", "paired_hi95"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["simulation", "real"])
    parser.add_argument("--sessions", type=int, choices=[504, 2016], default=504)
    args = parser.parse_args()
    if args.stage == "simulation":
        result = simulation(args.sessions)
        suffix = "" if args.sessions == 504 else f"_{args.sessions}"
        result.to_csv(OUT / f"simulation_trials{suffix}.csv", index=False)
        print(result.groupby(["arm", "method"]).reference_hits.agg(["mean", "min", "max"]))
    else:
        windows, ranks, result = real()
        windows.to_csv(OUT / "real_windows.csv", index=False)
        ranks.to_csv(OUT / "real_leads.csv", index=False)
        result.to_csv(OUT / "real_summary.csv", index=False)
        print(result.to_string(index=False))
