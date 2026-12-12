"""Infer future suppliers from boiler assays and other plants' receipt measurements."""
import argparse
import json
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.spatial.distance import cdist

from experiments.correlation_review import digest
from experiments.fuel_assays import DEST, CHEM, FUEL
from experiments.subaward_rankings import pearson

WIDTH = np.array([.6, .15, 1.2])
POWERS = (.25, .5, .75, 1.)
SCALES = (1., .6, .3)
METHODS = ["s0.3_p0.5", "weighted_similarity", "weighted_assay_pearson",
           "removal", "similarity", "mean_distance", "assay_pearson",
           "volume_pearson", "popularity", "history"]


def tables(year):
    def read(name):
        return pd.read_csv(DEST / (name + ".csv.gz"))
    supply = read("supply")
    supply["quarter"] = pd.PeriodIndex(supply.quarter, freq="Q")
    quarters = pd.period_range(f"{year-3}Q1", periods=12, freq="Q")
    prod = supply.pivot(index="quarter", columns="mine", values="tons").reindex(quarters)

    def samples(name):
        frame = read(name)
        frame = frame.loc[frame.year.between(year-3, year-1)].copy()
        frame["period"] = pd.to_datetime(dict(year=frame.year, month=frame.month, day=1))
        return frame

    burns = samples("boilers")
    grouped = burns.groupby([burns.period.dt.to_period("Q"), "plant"]).tons.sum()
    consumption = grouped.unstack().reindex(quarters)
    historical = pd.read_csv(FUEL / "coal_shipments.csv.gz", parse_dates=["date"])
    historical = historical[historical.date.dt.year < year]
    return burns, samples("assays"), consumption, prod, historical


def eligible(frame, field, totals, year):
    good = frame.loc[frame.tons.gt(0) & frame.heat.between(5, 35)
                     & frame.sulfur.between(0, 10) & frame.ash.between(0, 60)]
    count = good.groupby(field).period.nunique()
    recent = set(good.loc[good.year == year-1, field])
    active = totals.count().ge(8) & totals.std().gt(0) & totals.iloc[-4:].gt(0).any()
    ids = sorted(set(count[count >= 6].index) & recent & set(totals.columns[active]))
    return good.loc[good[field].isin(ids)], totals[ids]


def weights(rows, field, ids):
    group = pd.Index(ids).get_indexer(rows[field])
    if (group < 0).any():
        raise ValueError("Unknown site")
    tons = rows.tons.to_numpy()
    total = np.bincount(group, weights=tons, minlength=len(ids))
    return csr_matrix((tons / total[group], (group, np.arange(len(rows)))),
                      shape=(len(ids), len(rows))), total


def marginal_loss(similarity, outside=.05):
    """Log density lost on deleting each component, holding the denominator fixed."""
    return -np.log1p(-similarity / (outside + similarity.sum(axis=1, keepdims=True)))


def histogram(x, weights_by_site, bins):
    index = np.floor(x).astype(int)
    row = np.ravel_multi_index(index.T, bins)
    mapping = csr_matrix((np.ones(len(x)), (np.arange(len(x)), row)),
                         shape=(len(x), int(np.prod(bins))))
    return weights_by_site @ mapping


def assay_scores(burns, refs, buyers, mines, valid, grid=False):
    x, y = [frame[CHEM].to_numpy() / WIDTH for frame in (burns, refs)]
    u, _ = weights(burns, "plant", buyers)
    v, tons = weights(refs, "mine", mines)
    bins = tuple(np.floor([35, 10, 60] / WIDTH).astype(int) + 1)
    a, b = histogram(x, u, bins), histogram(y, v, bins)
    # Each histogram sums to one. Subtract the mean over the fixed three-dimensional grid.
    offset = 1 / a.shape[1]
    norm = lambda h: np.sqrt(np.asarray(h.multiply(h).sum(axis=1)).ravel() - offset)
    hist = np.abs(((a @ b.T).toarray() - offset) / np.outer(norm(a), norm(b)))
    plain = np.zeros_like(hist)
    removal = np.zeros_like(hist)
    owners = pd.Index(buyers).get_indexer(burns.plant)
    variants = {"weighted_similarity": np.zeros_like(plain),
                "weighted_assay_pearson": hist * np.sqrt(tons / np.median(tons))}
    for start in range(0, len(x), 256):
        sl = slice(start, start+256)
        distances = cdist(x[sl], y, metric="sqeuclidean")
        for scale in (SCALES if grid else (1., .3)):
            kernel = np.exp(-.5 / scale**2 * distances)
            similarity = (v @ kernel.T).T
            similarity[~valid[owners[sl]]] = 0
            if scale == 1:
                plain += u[:, sl] @ similarity
                removal += u[:, sl] @ marginal_loss(similarity)
            for power in (POWERS if grid else ((.5,) if scale == .3 else ())):
                key = f"s{scale}_p{power}"
                weighted = similarity * (tons / np.median(tons))**power
                if scale == .3 and power == .5:
                    variants["weighted_similarity"] += u[:, sl] @ weighted
                if key not in variants:
                    variants[key] = np.zeros_like(plain)
                variants[key] += u[:, sl] @ marginal_loss(weighted)
    return dict(**variants, removal=removal, similarity=plain, mean_distance=-cdist(u @ x, v @ y),
                assay_pearson=hist, popularity=np.broadcast_to(tons, plain.shape))


def rank(year, grid=False):
    if grid and year != 2022:
        raise ValueError("Tuning is development only")
    boilers, assays, demand, supply, history = tables(year)
    history = history[history.date.dt.year.ge(year-3)].groupby(["plant", "mine"]).heat.sum()
    output = []
    for fold in range(5):
        burns, d = eligible(boilers[boilers.plant % 5 == fold], "plant", demand, year)
        refs, s = eligible(assays[assays.plant % 5 != fold], "mine", supply, year)
        if set(burns.plant) & set(refs.plant):
            raise ValueError("Cross-fold information leak")
        volumes = pearson(d.to_numpy(), s.to_numpy())
        joint = d.notna().astype(int).T @ s.notna().astype(int)
        valid = np.isfinite(volumes) & (joint.to_numpy() >= 8)
        scores = assay_scores(burns, refs, d.columns, s.columns, valid, grid)
        scores["volume_pearson"] = volumes
        scores["history"] = history.unstack().reindex(index=d.columns, columns=s.columns).fillna(0).values
        i, j = np.where(valid & (valid.sum(1)[:, None] >= 10))
        block = pd.DataFrame({"plant": d.columns.to_numpy()[i], "mine": s.columns.to_numpy()[j]})
        for method in (scores if grid else METHODS):
            block[method] = scores[method][i, j]
            if not np.isfinite(block[method]).all():
                raise ValueError(method)
            block[method + "_rank"] = block.groupby("plant")[method].rank(
                ascending=False, method="first").astype(int)
        output.append(block)
    results = pd.concat(output).sort_values(["plant", "mine"])
    if grid:
        edges = pd.read_csv(FUEL / "coal_shipments.csv.gz")
        links = edges[edges.date.str.startswith("2022")][["plant", "mine"]].drop_duplicates()
        matched = results.merge(links, on=["plant", "mine"], validate="one_to_one")
        counts = matched.filter(regex="_rank$").le(1).sum().rename("top1").to_frame()
        counts["top10"] = matched.filter(regex="_rank$").le(10).sum()
        counts.to_csv(DEST / "development.csv", lineterminator="\n")
        print(counts)
        return
    path = DEST / f"ranks_{year}.csv.gz"
    results.to_csv(path, index=False, lineterminator="\n",
                   compression={"method": "gzip", "mtime": 0})
    meta = dict(year=year, sha256=digest(path), plants=results.plant.nunique(),
                mines=results.mine.nunique(), pairs=len(results),
                candidate_range=[int(v) for v in results.groupby("plant").size().agg(["min", "max"])])
    print(meta)
    (DEST / f"freeze_{year}.json").write_text(json.dumps(meta, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("year", type=int, choices=[2022, 2025])
    parser.add_argument("--grid", action="store_true")
    args = parser.parse_args()
    rank(args.year, args.grid)
