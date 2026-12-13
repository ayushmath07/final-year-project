"""Freeze two historical new-pair rankings before retrieving later evidence."""
import argparse
import hashlib
import json

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from experiments import contract_flows as source
from experiments.flow_novel import incidence
from experiments.flow_rank import panels, pearson, score
from experiments.partner_controls import controls
from src.bridge_pairs import bridge_scores

OUT = source.OUT.parent/"partner_prediction"
YEARS = (2017,2019)
SEED = 83017
LIMIT = 500
METHODS = ("bridge","one_bridge","no_exposure","disjoint","degree","paths","resource",
           "jaccard","count_paths","award_paths","buyer_pearson","repeat","pearson",
           "log","activity","shared","log3","log5","unrounded")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(year):
    f = pd.read_csv(OUT/f"flows_{year}_12.csv.gz",dtype={"buyer":str,"vendor":str,"award":str})
    days = pd.to_datetime(f.date)
    if (not days.dt.year.eq(year).all() or days.dt.month.nunique()!=12 or
            not f.amount.gt(0).all() or not np.isfinite(f.amount).all() or
            f.buyer.eq(f.vendor).any() or f.duplicated(["buyer","vendor","date","award","sub"]).any()
            or any(not f[c].str.fullmatch("[A-Z0-9]{12}",na=False).all() for c in ("buyer","vendor"))):
        raise ValueError("Unexpected activity records")
    return f


def layout(base,year):
    (buyers,x),(vendors,y) = panels(base,year)
    rng = np.random.default_rng(SEED)
    i,j = rng.permutation(len(x)),rng.permutation(len(y))
    buyers,x,vendors,y = buyers[i],x[i],vendors[j],y[j]
    past = incidence(base,buyers,vendors)
    valid = ~past & (buyers[:,None]!=vendors)
    return buyers,vendors,x,y,past,valid


def comparisons(base,year,buyers,vendors,x,y,past):
    # The proposed score and ablations see only past. All Pearson rules are controls.
    yield from bridge_scores(past).items()
    yield from controls(base,buyers,vendors,x,y)
    graph = past.astype(float)
    yield "buyer_pearson", (csr_matrix(graph).T@pearson(graph,graph).T).T
    daily = score(x,y)
    for name in ("repeat","pearson","log","activity","shared"):
        yield name,daily[name]
    for threshold in (3,5):
        # Give absolute priority to supported pairs. Fill every slot even if too few.
        yield "log"+str(threshold),daily["log"]+2.*(daily["shared"]>=threshold)
    def exact(field,order):
        days = pd.date_range(str(year),f"{year}-12-31").strftime("%Y-%m-%d")
        return (base.groupby([field,"date"]).amount.sum().unstack()
                .reindex(index=order,columns=days).fillna(0.).to_numpy())
    yield "unrounded",pearson(exact("buyer",buyers),exact("vendor",vendors))


def shortlist(year,method,values,valid,buyers,vendors,limit=LIMIT):
    if (values.shape!=valid.shape or not np.isfinite(values).all() or
            (values<0).any() or not 0<limit<=valid.sum()):
        raise ValueError("Invalid scores or budget")
    rounded = np.round(values.astype(float),10)
    cut = np.partition(rounded[valid],-limit)[-limit]
    which = np.flatnonzero(valid & (rounded>=cut))
    order = which[np.argsort(-rounded.ravel()[which],kind="stable")]
    i,j = np.unravel_index(order,valid.shape)
    return pd.DataFrame(dict(year=year,method=method,candidates=int(valid.sum()),
                             rank=np.arange(1,len(i)+1,dtype=np.int64),buyer=buyers[i],
                             vendor=vendors[j],score=rounded[i,j]))


def rank(base,year):
    buyers,vendors,x,y,past,valid = layout(base,year)
    rows = []
    for name,values in comparisons(base,year,buyers,vendors,x,y,past):
        rows.append(shortlist(year,name,values,valid,buyers,vendors))
    results = pd.concat(rows,ignore_index=True)
    if tuple(results.method.unique())!=METHODS:
        raise ValueError("Method coverage")
    return results


def freeze():
    OUT.mkdir(exist_ok=True,parents=True)
    if (OUT/"freeze.json").exists() or any((OUT/f"flows_{y+1}_6.csv.gz").exists() for y in YEARS):
        raise FileExistsError("Existing lock or disclosure. Use --replay to verify instead.")
    checks = {}
    for year in YEARS:
        base = read(year)
        frame = rank(base,year)
        frame.to_csv(OUT/f"leaders_{year}.csv.gz",index=False,lineterminator="\n",
                     compression={"method":"gzip","mtime":0})
        for name in (f"flows_{year}_12.csv.gz",f"leaders_{year}.csv.gz"):
            checks[name] = digest(OUT/name)
        print(year,frame.candidates.iloc[0],len(frame),flush=True)
    (OUT/"freeze.json").write_text(json.dumps(checks,indent=2)+"\n",encoding="utf8")


def locked(year):
    hashes = json.loads((OUT/"freeze.json").read_text())
    expected = {name for y in YEARS for name in (f"flows_{y}_12.csv.gz",f"leaders_{y}.csv.gz")}
    if (year not in YEARS or set(hashes)!=expected or
            any(digest(OUT/name)!=checksum for name,checksum in hashes.items())):
        raise ValueError("Invalid lock")
    base = read(year)
    buyers,vendors,_,_,_,valid = layout(base,year)
    frame = pd.read_csv(OUT/f"leaders_{year}.csv.gz",dtype={"buyer":str,"vendor":str},
                        float_precision="round_trip")
    i = pd.Index(buyers).get_indexer(frame.buyer)
    j = pd.Index(vendors).get_indexer(frame.vendor)
    if ((i<0).any() or (j<0).any() or not valid[i,j].all() or
            not frame.candidates.eq(valid.sum()).all() or not frame.year.eq(year).all() or
            tuple(frame.method.unique())!=METHODS or frame.duplicated(["method","buyer","vendor"]).any()):
        raise ValueError("Unexpected pair or method in lock")
    return base,frame,buyers,vendors


def replay():
    for year in YEARS:
        base,frame,_,_ = locked(year)
        pd.testing.assert_frame_equal(rank(base,year),frame,check_exact=True)
        print("Reproduced",year,len(frame),"entries, including cutoff ties.",flush=True)


def acquire(outcomes=False):
    source.OUT = OUT
    if outcomes:
        for year in YEARS:
            locked(year)
    for year in YEARS:
        period,months = (year+1,6) if outcomes else (year,12)
        if not (OUT/f"flows_{period}_{months}.csv.gz").exists():
            source.download(period,months=months)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    for action in ("activity","freeze","outcomes","replay"):
        group.add_argument("--"+action,action="store_true")
    args = cli.parse_args()
    if args.activity or args.outcomes:
        acquire(args.outcomes)
    elif args.freeze:
        freeze()
    else:
        replay()
