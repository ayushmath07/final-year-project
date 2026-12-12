"""Rank anonymous transfer pairs on two separate historical transitions."""
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from experiments.conversion_inputs import panel
from experiments.conversion_rank import cohort, holdings, pearson
from experiments.correlation_review import digest
from experiments.witness_inputs import PERIODS, OUT
from src.witness import Witness, scan

METHODS = ("surprise", "consensus", "pearson", "signed_log", "positive_log", "spearman", "jaccard")


def compare(focus, change):
    positive = change.clip(min=0)
    fx = np.log1p(focus)
    indicator = focus[:,None]>0
    return dict(pearson=pearson(focus,change),
                signed_log=pearson(fx,np.sign(change)*np.log1p(np.abs(change))),
                positive_log=pearson(fx,np.log1p(positive)),
                spearman=pearson(rankdata(focus),rankdata(change,axis=0)),
                jaccard=((positive>0)&indicator).sum(0)/((positive>0)|indicator).sum(0))


def rank_period(label, dates, *, out=OUT, methods=METHODS, refine=None):
    managers, counts = panel(dates)
    cases, universe = cohort(counts)
    ids = universe.append(pd.Index(cases.origin))
    before, after = [holdings(day, managers, ids) for day in dates]
    focuses = [((before if c.kind=="exit" else after)[:,len(universe)+i]).toarray().ravel()
               for i,c in enumerate(cases.itertuples())]
    pieces = []
    for start in range(0, len(universe), 192):
        section = slice(start,min(start+192,len(universe)))
        current = after[:,section].toarray()
        increments = current-before[:,section].toarray()
        for case, focus in zip(cases.itertuples(), focuses):
            delta = increments if case.kind=="exit" else current
            take = focus >= 20
            amounts = focus[take]
            values = []
            for vector in delta[take].T:
                good = vector >= 20
                x,y = amounts[good],vector[good]
                values.append(scan(x,y) if case.kind=="exit" else scan(y,x))
            frame = pd.DataFrame.from_records(values,columns=Witness._fields)
            # The correlation controls always receive the full unfiltered panel.
            for name,column in compare(focus,delta).items():
                frame[name] = column
            frame["origin"] = case.origin
            frame["candidate"] = universe[section]
            frame["kind"] = case.kind
            pieces.append(frame)
        print(label, start+current.shape[1], "/", len(universe), flush=True)
    ranks = pd.concat(pieces,ignore_index=True).sort_values(["origin","candidate"])
    if refine is not None:
        refine(ranks, ids, universe, before, after)
    for method in methods:
        if not np.isfinite(ranks[method]).all():
            raise ValueError(method)
        ranks[method+"_rank"] = ranks.groupby("origin")[method].rank(
            method="first", ascending=False).astype(int)
    dest = out/label
    dest.mkdir(exist_ok=True,parents=True)
    cases.to_csv(dest/"cases.csv",index=False,lineterminator="\n")
    path = dest/"ranks.csv.gz"
    ranks.to_csv(path,index=False,lineterminator="\n",compression={"method":"gzip","mtime":0})
    meta = dict(managers=len(managers), origins=len(cases), candidates=len(universe),
                pairs=len(ranks), rank_sha256=digest(path))
    (dest/"freeze.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(label,meta,flush=True)


if __name__ == "__main__":
    for label, dates in PERIODS.items():
        rank_period(label,dates)
