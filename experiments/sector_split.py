"""Freeze June 2025 predictions with separate sector controls on each side."""
import argparse
import json
from itertools import product

import numpy as np
import pandas as pd
from scipy.special import logsumexp

from experiments import mandate_inputs as source
from experiments.correlation_review import digest
from experiments.large_network import DATA
from experiments.paired_exposure import digest_key, paths, price_panel, sample, scores, universe

OUT = source.OUT.with_name("sector_split")
CACHE = source.CACHE.with_name("sector_split")
START, END = "2024-07-01", "2025-06-30"
METHODS = ("split", "split_pearson", "shared", "paired", "pearson", "weight", "prior")


def download(stage):
    source.download(stage, cache=CACHE, out=OUT, sp=source.SP.replace("20240628", "20250630"),
                    quarter="01jun2025-31aug2025.parquet")


def folds(sector):
    order = sorted(sector.index, key=digest_key)
    return (sector.loc[order].groupby(sector.loc[order]).cumcount() % 4).loc[sector.index]


def differences(raw, sector, groups, scale):
    """Return one panel per reference fold and an overlapping sector control."""
    panels = {}
    for g in [0, 1, 2, 3, "shared"]:
        peers = sector if g == "shared" else sector[groups == g]
        if set(peers) != set(sector):
            raise ValueError("Each reference fold must cover each sector")
        med = raw[peers.index].T.groupby(peers).median().T
        values = (raw.to_numpy() - med[sector].to_numpy()) / scale.loc[raw.columns].to_numpy()
        if not np.isfinite(values).all():
            raise ValueError("Bad returns or normalization")
        panels[g] = values.clip(-8, 8)
    return panels


def alternatives(g, h):
    a, b = sorted(set(range(4)) - {g, h})[:2]
    return [(a, b), (b, a)]


def block(y, x, months):
    log_paths = np.stack([paths(driver, y, months) for driver in x.T], axis=-1)
    return logsumexp(log_paths, axis=0) - np.log(len(log_paths))


def baseline(y, x):
    def unit(z):
        centered = z - z.mean(axis=0)
        return centered / np.linalg.norm(centered, axis=0)
    return np.abs(unit(y).T @ unit(x))


def separate(panels, groups, months):
    n = len(groups)
    paired = np.empty((n, n))
    pearson = np.empty_like(paired)
    for g, h in product(range(4), repeat=2):
        origins, candidates = [np.flatnonzero(groups == k) for k in (g, h)]
        index = np.ix_(origins, candidates)
        paths_by_side, comparisons = [], []
        for left, right in alternatives(g, h):
            y, x = panels[left][:, origins], panels[right][:, candidates]
            paths_by_side.append(block(y, x, months))
            comparisons.append(baseline(y, x))
        paired[index] = logsumexp(paths_by_side, axis=0) - np.log(2.)
        pearson[index] = np.mean(comparisons, axis=0)
    return paired, pearson


def prior_scores(issuers, names):
    """Replay last year's top overweight list by CIK. Fill remaining slots by weight."""
    last = pd.read_csv(source.OUT / "issuers.csv").drop_duplicates("ticker").set_index("ticker").CIK
    current = issuers.drop_duplicates("ticker").set_index("CIK").ticker
    positions = pd.read_csv(source.OUT / "labels.csv")
    positions = positions[positions.kind == "overweight"].copy()
    for col in ["origin", "candidate"]:
        positions[col] = positions[col].map(last).map(current)
    ranks = positions.dropna().pivot(index="origin", columns="candidate", values="position")
    return ranks.reindex(index=names, columns=names).to_numpy()


def freeze():
    roster = universe(CACHE)
    wiki = pd.read_csv(CACHE / "wikipedia.csv")
    sectors = wiki.set_index(wiki.Symbol.str.replace(".", "-", regex=False))["GICS Sector"]
    z = sample(roster, START, END)
    names = z.columns
    sector = sectors.loc[names]
    groups = folds(sector)
    roster["eligible"] = roster.ticker.isin(names)
    roster["sector"] = roster.ticker.map(sectors)
    roster["fold"] = roster.ticker.map(groups).astype("Int64")
    roster.to_csv(OUT / "issuers.csv", index=False, lineterminator="\n")
    prices = price_panel(roster, START, END)[names]
    returns = np.log(prices.where(prices > 0)).diff()
    panels = differences(returns.loc[z.index], sector, groups, returns.loc["2023"].std(ddof=0))
    months = z.index.to_period("M").asi8
    weights = roster.groupby("ticker").weight_pct.sum().loc[names].to_numpy()
    tables = scores(z, weights)
    prior = prior_scores(roster, names)
    tables["prior"] = np.where(np.isfinite(prior), 111 - prior, tables["weight"])
    shared = panels["shared"]
    tables["shared"] = block(shared, shared, months)
    print("Finished controls", flush=True)
    tables["split"], tables["split_pearson"] = separate(panels, groups, months)
    i, j = np.where(~np.eye(len(names), dtype=bool))
    frame = pd.DataFrame(dict(origin=names[i], candidate=names[j]))
    for key in METHODS:
        if not np.isfinite(tables[key][i, j]).all():
            raise ValueError(key)
        frame[key] = tables[key][i, j]
        frame[key+"_rank"] = frame.groupby("origin")[key].rank(method="first", ascending=False).astype(int)
    path = OUT / "ranks.csv.gz"
    frame.to_csv(path, index=False, lineterminator="\n", compression={"method": "gzip", "mtime": 0})
    meta = dict(issuers=len(names), ordered_pairs=len(frame), sessions=len(z),
                price_sha256=digest(DATA/"prices.parquet"), rank_sha256=digest(path),
                issuer_sha256=digest(OUT/"issuers.csv"), prior_sha256=digest(source.OUT/"labels.csv"))
    print(meta)
    (OUT / "freeze.json").write_text(json.dumps(meta, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["roster", "freeze", "filings"])
    stage = parser.parse_args().stage
    if stage == "freeze":
        freeze()
    else:
        download(stage)
