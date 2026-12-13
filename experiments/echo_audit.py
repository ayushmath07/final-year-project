"""Predefined diagnostics for the frozen A-share study. Never change the rankings."""
import numpy as np
import pandas as pd

from experiments.echo_inputs import OUT, YEARS
from experiments.echo_rank import METHODS, PRIMARY, archive, panel
from experiments.echo_validation import BUDGETS, PRIMARY_K


def tie_bounds(scores, candidates, boundary, targets, k):
    """Exact hit range over permutations of the cutoff tie for one query."""
    cutoff = scores[k-1]
    certain = candidates[scores > cutoff]
    if scores[-1] == cutoff:
        tied = np.flatnonzero(np.unpackbits(boundary))
    else:
        tied = candidates[scores == cutoff]
    slots = k - len(certain)
    hits = len(set(certain) & targets)
    available = len(set(tied) & targets)
    if not 0 < slots <= len(tied):
        raise ValueError("Invalid tie set")
    return (hits + max(0, slots-(len(tied)-available)), hits + slots*available/len(tied),
            hits + min(slots, available))


def tie_audit(edges):
    out = []
    for year in YEARS:
        with archive(year) as data:
            ids = pd.Index(data["symbols"])
            selected = edges[edges.year == year]
            for method in METHODS:
                ranks, scores = data[method], data[method+"_values"]
                boundary = data[method+"_boundary"]
                for direction, rows in selected.groupby("direction"):
                    queries = [(ids.get_loc(source), set(ids.get_indexer(group.target)))
                               for source, group in rows.groupby("origin")]
                    for k in BUDGETS:
                        bounds = [tie_bounds(scores[i], ranks[i], boundary[i], targets, k)
                                  for i, targets in queries]
                        low, average, high = np.sum(np.array(bounds).reshape(-1, 3), axis=0)
                        actual = int((rows[method] <= k).sum())
                        if not low <= actual <= high:
                            raise ValueError("Published hits outside tie bounds")
                        out.append(dict(year=year, direction=direction, method=method, k=k,
                                        minimum=int(low), expected=average, maximum=int(high),
                                        hits=actual, random_hits=k*len(rows)/(len(ids)-1)))
    frame = pd.DataFrame(out)
    pooled = frame.drop(columns="year").groupby(["direction", "method", "k"], as_index=False).sum()
    return pd.concat([frame, pooled.assign(year="pooled")], ignore_index=True)


def paired_audit(edges):
    # All years for one origin travel together. Correlated buyers and market
    # shocks across origins remain possible, so these ranges are descriptive.
    out = []
    for direction, rows in edges.groupby("direction"):
        selected = rows[[PRIMARY, "pearson"]].le(PRIMARY_K).astype(int)
        selected["origin"] = rows.origin
        hits = selected.groupby("origin").sum()
        differences = (hits[PRIMARY]-hits.pearson).to_numpy()
        rng = np.random.default_rng(324018)
        sampled = rng.choice(differences, size=(10000, len(hits)), replace=True).sum(1)
        left, right = np.quantile(sampled, [.025, .975])
        a, b = rows[PRIMARY] <= PRIMARY_K, rows.pearson <= PRIMARY_K
        out.append(dict(direction=direction, origins=len(hits), echo_only=int((a & ~b).sum()),
                        both=int((a & b).sum()), pearson_only=int((~a & b).sum()),
                        neither=int((~a & ~b).sum()), difference=int(differences.sum()),
                        resampled_low=left, resampled_high=right))
    return pd.DataFrame(out)


def weak_pairs(edges):
    """Descriptive only. Compute signed coefficients *after* candidate selection."""
    rows = edges[edges.direction == "supplier_to_buyer"].copy()
    rows["signed_pearson"] = np.nan
    for year in YEARS:
        symbols, _, x = panel(year)
        with archive(year) as data:
            np.testing.assert_array_equal(symbols, data["symbols"])
        ids = pd.Index(symbols)
        for row in rows[rows.year == year].itertuples():
            a, b = x[:, ids.get_loc(row.origin)], x[:, ids.get_loc(row.target)]
            ok = np.isfinite(a) & np.isfinite(b)
            rows.at[row.Index, "signed_pearson"] = np.corrcoef(a[ok], b[ok])[0, 1]
    if not np.isfinite(rows.signed_pearson).all():
        raise ValueError("Undefined coefficient")
    return rows[["year", "supplier", "buyer", PRIMARY, "pearson", "signed_pearson"]]


if __name__ == "__main__":
    frame = pd.read_csv(OUT / "edge_ranks.csv", dtype={c: str for c in
                        ("supplier", "buyer", "origin", "target")}, keep_default_na=False)
    ties = tie_audit(frame)
    paired = paired_audit(frame)
    weak = weak_pairs(frame)
    for name, table in (("ties", ties), ("paired", paired), ("coefficients", weak)):
        table.to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n", float_format="%.12g")
    print(ties[(ties.year == "pooled") & (ties.k == PRIMARY_K)].to_string(index=False))
    print(paired.to_string(index=False))
    low = weak[weak.signed_pearson.abs() <= .05]
    print("Low-correlation pairs, hits", len(low), (low[PRIMARY] <= PRIMARY_K).sum())
