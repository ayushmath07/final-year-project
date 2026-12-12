"""Re-rank every candidate after excluding previously documented pairs."""
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from experiments.flow_rank import panels, read, score, OUT

DEST = OUT.parent / "flow_novel"
KEY = ["buyer", "vendor"]
BUDGETS = (100, 250)


def incidence(rows, buyers, vendors):
    i = pd.Index(buyers).get_indexer(rows.buyer)
    j = pd.Index(vendors).get_indexer(rows.vendor)
    use = (i >= 0) & (j >= 0) & (rows.buyer.to_numpy() != rows.vendor.to_numpy())
    links = np.zeros((len(buyers), len(vendors)), dtype=bool)
    links[i[use], j[use]] = True
    return links


def paths(history):
    """Extra-information benchmark using past adjacency, outside the masked task."""
    graph = csr_matrix(history, dtype=np.float64)
    return ((graph @ graph.T) @ graph).toarray()


def select(values, valid, budget):
    """Rank without outcome access, keeping all boundary ties for auditing."""
    flat = values.round(10).ravel()
    flat[~valid.ravel()] = -np.inf
    cutoff = np.partition(flat, -budget)[-budget]
    if not np.isfinite(cutoff) or cutoff < 0:
        return None
    fixed = np.flatnonzero(flat > cutoff)
    fixed = fixed[np.argsort(-flat[fixed], kind="stable")]
    tied = np.flatnonzero(flat == cutoff)
    chosen = np.r_[fixed, tied[:budget-len(fixed)]]
    return tuple(np.unravel_index(idx, valid.shape) for idx in (chosen, fixed, tied))


def prepare(base, year):
    (buyers, x), (vendors, y) = panels(base, year)
    rng = np.random.default_rng(83017)
    i, j = rng.permutation(len(x)), rng.permutation(len(y))
    buyers, x, vendors, y = buyers[i], x[i], vendors[j], y[j]
    past = incidence(base, buyers, vendors)
    valid = (buyers[:, None] != vendors) & ~past
    methods = score(x, y)
    methods["log5"] = np.where(methods["shared"] >= 5, methods["log"], -1.)
    methods["paths"] = paths(past)
    methods["degree"] = past.sum(axis=1)[:, None] * past.sum(axis=0)
    selections = {(method, k): select(values.astype(float, copy=False), valid, k)
                  for method, values in methods.items() for k in BUDGETS}
    return buyers, vendors, valid, selections


def evaluate(year):
    buyers, vendors, valid, selections = prepare(read(f"flows_{year}_12"), year)
    future = read(f"flows_{year+1}_6")
    positive = incidence(future, buyers, vendors) & valid
    evidence = future.sort_values("date").drop_duplicates(KEY).set_index(KEY)
    rows, audits = [], []
    for (method, k), selection in selections.items():
        row = dict(year=year, method=method, k=k, candidates=int(valid.sum()),
                   eligible_hits=int(positive.sum()), filled=selection is not None)
        if selection is not None:
            chosen, fixed, tied = selection
            a, b = chosen
            assert valid[chosen].all() and len(a) == k
            hits = int(positive[chosen].sum())
            locked, good = int(positive[fixed].sum()), int(positive[tied].sum())
            n, slots = len(tied[0]), k-len(fixed[0])
            row.update(hits=hits, tie_size=n, tie_slots=slots,
                       tie_min=locked+max(0, slots+good-n), tie_max=locked+min(slots,good),
                       tie_mean=locked+slots*good/n)
            audit = pd.DataFrame(dict(year=year, method=method, k=k, rank=np.arange(1,k+1),
                                      buyer=buyers[a], vendor=vendors[b], hit=positive[chosen]))
            audit = audit.join(evidence[["date","award","sub"]], on=KEY)
            assert audit.hit.eq(audit.date.notna()).all()
            audits.append(audit)
        rows.append(row)
    return pd.DataFrame(rows), pd.concat(audits)


def main():
    DEST.mkdir(exist_ok=True)
    results, audit = zip(*(evaluate(year) for year in (2023, 2025)))
    summary = pd.concat(results)
    records = pd.concat(audit)
    summary.to_csv(DEST/"results.csv", index=False, lineterminator="\n")
    records.to_csv(DEST/"checks.csv.gz", index=False, lineterminator="\n",
                   compression={"method":"gzip", "mtime":0})
    print(summary.pivot(index="method",columns=["year","k"],values="hits"))
    print(summary.groupby("year")[["candidates","eligible_hits"]].first())


if __name__ == "__main__":
    main()
