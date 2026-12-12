"""Post-evaluation upper bounds for monotone combinations, never used to rank leads."""
import argparse
from itertools import combinations

import numpy as np
import pandas as pd

from experiments.subaward_evidence import frozen_ranks
from experiments.subaward_rankings import DATA, DEST, K, digest, score_matrices

FEATURES = ["distribution", "predictive_scale"]


def requirements(x, target):
    """Rows that must be included if the specified target is selected."""
    if not np.isfinite(x).all():
        raise ValueError("Incomplete feature vector")
    above = (x >= x[target]).all(axis=1) & (x > x[target]).any(axis=1)
    return set(np.flatnonzero(above)) | {target}


def joint_capacity(required, budget):
    """Exhaustive over documented targets only. Here at most nine per origin."""
    feasible = [s for s in required if len(s) <= budget]
    for size in range(min(budget, len(feasible)), 0, -1):
        if any(len(set.union(*group)) <= budget for group in combinations(feasible, size)):
            return size
    return 0


def labels(year):
    evidence = pd.read_csv(DEST / f"evidence_{year}.csv")
    return evidence.loc[evidence.status.eq("covered"), ["origin", "candidate"]].drop_duplicates()


def check_scores(frame, frozen, meta):
    if frame.duplicated(["origin", "candidate"]).any() or (frame.origin == frame.candidate).any():
        raise ValueError("Duplicate or self pair")
    for origin, block in frame.groupby("origin"):
        if set(block.candidate) != set(frozen.origin) - {origin} or len(block) != meta["candidates_per_origin"]:
            raise ValueError("Incomplete candidate panel")
        for method in FEATURES:
            old = frozen[(frozen.origin == origin) & (frozen.method == method)].sort_values("rank")
            top = block.sort_values([method, "candidate"], ascending=[False, True]).head(K)
            if old.candidate.tolist() != top.candidate.tolist():
                raise ValueError(f"Top ten differ from freeze for {origin} {method}")
            np.testing.assert_allclose(old.score, top[method], rtol=1e-10, atol=1e-13)


def rebuild(year):
    frozen, meta = frozen_ranks(year)
    for key, name in [("prices", "prices"), ("membership", "membership_intervals")]:
        if digest(DATA / f"{name}.parquet") != meta[key + "_sha256"]:
            raise ValueError("Input differs from original price ranking snapshot")
    names, scores, _ = score_matrices(year)
    # Only origins with a covered label can contribute to the upper bound.
    keep = labels(year).origin.unique()
    frames = []
    for i, origin in enumerate(names):
        if origin in keep:
            frame = pd.DataFrame({m: scores[m][i] for m in FEATURES})
            frame = frame.assign(origin=origin, candidate=names)
            frames.append(frame.loc[frame.candidate != origin])
    panel = pd.concat(frames, ignore_index=True)
    check_scores(panel, frozen, meta)
    panel.to_csv(DEST / f"limit_features_{year}.csv.gz", index=False, lineterminator="\n",
                 compression={"method": "gzip", "mtime": 0})


def audit(year):
    frozen, meta = frozen_ranks(year)
    panel = pd.read_csv(DEST / f"limit_features_{year}.csv.gz", float_precision="round_trip")
    check_scores(panel, frozen, meta)
    known = labels(year)
    if set(panel.origin) != set(known.origin) or meta["budget"] != K:
        raise ValueError("Origin or budget mismatch")
    pairs, summary = [], []
    for origin, links in known.groupby("origin"):
        block = panel.loc[panel.origin == origin].set_index("candidate")
        x = block[FEATURES].to_numpy()
        forced = []
        for ticker in sorted(links.candidate):
            pos = block.index.get_loc(ticker)
            must = requirements(x, pos)
            forced.append(must)
            # Report a second, conservative count ignoring any numerical near-ties.
            clear = int(((x - x[pos]) > 1e-9).all(axis=1).sum())
            pairs.append((year, origin, ticker, len(must), len(must) <= K, clear))
        original = frozen[(frozen.origin == origin) & (frozen.method == "pearson_full")]
        hits = original.candidate.isin(links.candidate).sum()
        summary.append((year, origin, len(block), len(links), joint_capacity(forced, K), hits))
    return (pd.DataFrame(pairs, columns="year origin candidate best_rank possible clearly_better_both".split()),
            pd.DataFrame(summary, columns="year origin candidates covered monotone_limit pearson_hits".split()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rebuild", action="store_true")
    args = cli.parse_args()
    tables = []
    for year in (2024, 2025):
        if args.rebuild:
            rebuild(year)
        tables.append(audit(year))
    for name, parts in zip(["pair_limits", "origin_limits"], zip(*tables)):
        data = pd.concat(parts, ignore_index=True)
        data.to_csv(DEST / f"{name}.csv", index=False, lineterminator="\n")
    print(data.groupby("year")[["covered", "monotone_limit", "pearson_hits"]].sum())
