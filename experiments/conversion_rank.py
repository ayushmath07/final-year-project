"""Blindly rank continuing securities using numbers of shares, without issuer names."""
import hashlib
import json
import duckdb
import numpy as np
import pandas as pd
from scipy.sparse import csc_matrix

from experiments.conversion_inputs import OUT, CACHE, DATES, panel
from experiments.correlation_review import digest
from src.allotment import transfer

METHODS = ("transfer", "consensus", "pearson", "signed_log", "positive_log", "levels", "jaccard")


def cohort(counts):
    exits = counts[(counts.n0 >= 200) & (20*counts.n1 <= counts.n0)].assign(kind="exit")
    arrivals = counts[(counts.n1 >= 200) & (20*counts.n0 <= counts.n1)].assign(kind="arrival")
    cases = pd.concat([exits, arrivals]).rename_axis("origin").reset_index()
    universe = counts[(counts.n0 >= 100) & (counts.n1 >= 100)].index
    if len(set(universe) & set(cases.origin)):
        raise ValueError("Ambiguous roles")
    return cases, universe


def holdings(day, managers, ids):
    selected = pd.DataFrame({"security": ids})
    filers = pd.DataFrame({"manager": managers})
    amounts = duckdb.read_parquet(str(CACHE/(day+"_counts.parquet")))
    table = duckdb.sql("""
        SELECT manager,security,shares FROM amounts JOIN selected USING (security)
        JOIN filers USING (manager)
    """).df()
    row = pd.Index(managers).get_indexer(table.manager)
    col = ids.get_indexer(table.security)
    return csc_matrix((table.shares.to_numpy(), (row, col)), shape=(len(managers), len(ids)))


def pearson(x, y):
    a = x.astype(float)
    b = y.astype(float)
    a -= a.mean()
    b -= b.mean(axis=0)
    den = np.linalg.norm(a)*np.linalg.norm(b, axis=0)
    return np.divide(np.abs(a @ b), den, out=np.zeros_like(den), where=den > 0)


def score_block(kind, focus, previous, current, fold):
    """A disappearing stock predicts share increases. An entrant is predicted by incumbent counts."""
    if kind == "exit":
        change = current - previous
    elif kind == "arrival":
        change = current
    else:
        raise ValueError(kind)
    positive = change.clip(min=0)
    results = []
    for col in positive.T:
        if kind == "exit":
            x, y = focus, col
        else:
            x, y = col, focus
        eligible = (x >= 20) & (y >= 20)
        results.append(transfer(x[eligible], y[eligible], fold[eligible]))
    frame = pd.DataFrame(results)
    lx = np.log1p(focus)
    frame["pearson"] = pearson(focus, change)
    frame["signed_log"] = pearson(lx, np.sign(change)*np.log1p(np.abs(change)))
    frame["positive_log"] = pearson(lx, np.log1p(positive))
    frame["levels"] = pearson(focus, current)
    frame["jaccard"] = (((focus[:, None]>0) & (positive>0)).sum(0) /
                        ((focus[:, None]>0) | (positive>0)).sum(0))
    return frame


def run():
    managers, counts = panel()
    cases, universe = cohort(counts)
    ids = universe.append(pd.Index(cases.origin))
    before, after = [holdings(day, managers, ids) for day in DATES]
    fold = np.array([int(hashlib.sha256(str(i).encode()).hexdigest(), 16)%2 for i in managers])
    output = []
    for i, case in enumerate(cases.itertuples()):
        source = before if case.kind == "exit" else after
        focus = source[:, ids.get_loc(case.origin)].toarray().ravel()
        blocks = []
        for start in range(0, len(universe), 256):
            section = slice(start, min(start+256, len(universe)))
            blocks.append(score_block(case.kind, focus, before[:, section].toarray(),
                                      after[:, section].toarray(), fold))
        rows = pd.concat(blocks, ignore_index=True)
        rows["candidate"] = universe.to_numpy()
        rows["origin"] = case.origin
        rows["kind"] = case.kind
        for key in METHODS:
            if not np.isfinite(rows[key]).all():
                raise ValueError(key)
            rows[key+"_rank"] = rows[key].rank(method="first", ascending=False).astype(int)
        output.append(rows)
        print(i+1, case.kind, len(rows), flush=True)
    frame = pd.concat(output, ignore_index=True)
    file = OUT/"ranks.csv.gz"
    frame.to_csv(file, index=False, lineterminator="\n", compression={"method":"gzip", "mtime":0})
    cases.to_csv(OUT/"cases.csv", index=False, lineterminator="\n")
    meta = dict(managers=len(managers), total_keys=len(counts), origins=len(cases),
                candidates=len(universe), pairs=len(frame), threshold=np.log(len(frame)/.05),
                rank_sha256=digest(file))
    (OUT/"freeze.json").write_text(json.dumps(meta, indent=2)+"\n")
    print(meta)


if __name__ == "__main__":
    run()
