"""Can recurrence of price shocks recover the same kind of business link?"""
import re
import sys
import numpy as np
import pandas as pd
from experiments.contract_flows import OUT, ROOT, save, read
from experiments.flow_rank import score, pearson


def key(name):
    parts = re.findall(r"[A-Z0-9]+", str(name).upper())
    if parts and parts[-1]=="THE":
        parts = parts[:-1]
    if parts and parts[0]=="THE":
        parts = parts[1:]
    return re.sub(r" (INCORPORATED|CORPORATION|COMPANY|INC|CORP|CO|L L C|LLC|PLC)$", "", " ".join(parts))


def mapping():
    names = pd.read_csv(OUT.parent/"distribution_recovery/subawards/issuer_crosswalk.csv")
    names = names[names.last_date=="2025-12-31"].copy()
    names["key"] = names.name.map(key)
    assert names.groupby("key").ticker.nunique().max()==1
    return names.set_index("key").ticker.to_dict()


def prepare(path):
    import duckdb
    members = duckdb.read_parquet(str(ROOT/"data/real/membership_intervals.parquet")).df()
    d = pd.Timestamp("2024-12-31")
    roster = set(members.loc[(members.start<=d)&(members.end.fillna(d)>=d),"ticker"])
    raw = duckdb.sql("""SELECT date,ticker,adj_close FROM read_parquet(?)
        WHERE year(date)=2025 AND source <> 'carried-patch'""",params=[path]).df()
    p = raw.pivot(index="date",columns="ticker",values="adj_close").sort_index()
    p = p.loc[p.SPY.notna(),sorted((roster & set(p))|{"SPY"})]
    r = np.log(p.where(p>0)).diff().iloc[1:].dropna(axis=1)
    save(r.loc[:,r.std()>0],"stock_returns")


def rank():
    r = read("stock_returns")
    market = r.pop("SPY")
    z = r.sub(market,axis=0)
    z = z/z.std()
    shocks = z.abs().where(z.abs()>=2,0).T.values
    known = read("flows_2025_12")
    primes = set(known.pname.map(key).map(mapping()))
    origins = r.columns.isin(primes)
    x = r.T.values
    design = np.column_stack([np.ones(len(r)), market])
    resid = (r.values-design@np.linalg.lstsq(design,r.values,rcond=None)[0]).T
    # Avoid normalization of inactive series in unused correlation comparators.
    with np.errstate(invalid="ignore"):
        repeat = score(shocks[origins],shocks)["repeat"]
    scores = dict(repeat=repeat,raw=pearson(x[origins],x),adjusted=pearson(resid[origins],resid))
    f = pd.MultiIndex.from_product([r.columns[origins],r.columns],names=["buyer","vendor"]).to_frame(index=False)
    for m,s in scores.items():
        f[m] = s.ravel()
    f = f[f.buyer!=f.vendor].copy()
    for m in scores:
        f[m+"_rank"] = f[m].round(10).groupby(f.buyer).rank(method="first",ascending=False).astype(int)
    print("stock",origins.sum(),len(r.columns)-1)
    save(f,"stock_rank")


def evaluate():
    future = read("flows_2026_6")
    future["buyer"] = future.pname.map(key).map(mapping())
    future["vendor"] = future.sname.map(key).map(mapping())
    f = read("stock_rank")
    pairs = future.drop_duplicates(["buyer","vendor"]).merge(f,on=["buyer","vendor"],validate="1:1")
    print(len(pairs),pairs.filter(regex="_rank$").le(10).sum())
    pairs.to_csv(OUT/"stock_pairs.csv",index=False)


if __name__=="__main__":
    if sys.argv[1]=="prepare":
        prepare(sys.argv[2])
    elif sys.argv[1]=="rank":
        rank()
    else:
        evaluate()
