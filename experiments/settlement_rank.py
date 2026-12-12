"""Lock anonymous price-only acquisition predictions and replay from derived panels."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from src.settlement import exposure

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"reports/research/settlement"
DATA = ROOT/"data/real"
FILES = {"membership_intervals":"c6397dfba383aa5eee97caaf6bed2f4a84d6f94224c1988915651086fbe8dd9a",
         "prices":"84c4a5d3347bda353387241b4622d60d27c84cbf53f97f270167ad5f48498411"}
METHODS = ("balanced","pooled","pearson","late","adjusted","spearman")


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()


def key(ticker):
    return hashlib.sha256(ticker.encode()).hexdigest()


def absolute(x, y):
    a = x-x.mean(axis=0)
    b = y-y.mean()
    scale = np.linalg.norm(a,axis=0)*np.linalg.norm(b)
    return np.divide(np.abs(b @ a),scale,out=np.zeros_like(scale),where=scale>0)


def compare(panel):
    # Target, market and candidates, respectively.
    r = np.diff(np.log(panel),axis=0)
    fit = np.column_stack([np.ones(len(r)),r[:,1]])
    residuals = r-fit@np.linalg.lstsq(fit,r,rcond=None)[0]
    x,y = r[:,2:],r[:,0]
    return dict(pearson=absolute(x,y),late=absolute(x[-20:],y[-20:]),
                adjusted=absolute(residuals[:,2:],residuals[:,0]),
                spearman=absolute(rankdata(x,axis=0),rankdata(y)))


def prepare():
    import duckdb
    for stem,expected in FILES.items():
        if digest(DATA/(stem+".parquet")) != expected:
            raise ValueError("Snapshot differs from pinned version")
    m = duckdb.read_parquet(str(DATA/"membership_intervals.parquet")).df()
    p = duckdb.sql("""SELECT date,ticker,adj_close FROM read_parquet(?)
        WHERE year(date) BETWEEN 2014 AND 2016 AND adj_close>0
        AND source NOT LIKE '%patch%'""",params=[str(DATA/"prices.parquet")]).df()
    p = p.pivot(index="date",columns="ticker",values="adj_close").sort_index()
    p = p[p.SPY.notna()]
    cases, arrays = [], {}
    for row in m[m.end.dt.year.isin([2015,2016])].itertuples():
        window = p[p.index<row.end].tail(61).dropna(axis=1)
        date = window.index[0]
        members = set(m[(m.start<=date)&(m.end.isna()|(m.end>=date))].ticker)
        candidates = sorted((members & set(window.columns))-{row.ticker},key=key)
        usable = row.ticker in window
        case = key(row.ticker+"@"+str(row.end.date()))
        if len(window)!=61 or case in arrays or len(candidates)<400:
            raise ValueError("Invalid price window")
        cases.append(dict(case=case,origin=key(row.ticker),year=row.end.year,
                          end=str(row.end.date()),start=str(date.date()),
                          last=str(window.index[-1].date()),usable=usable,candidates=len(candidates)))
        if usable:
            values = window[[row.ticker,"SPY",*candidates]].to_numpy(dtype=float)
            arrays[case] = values/values[0]
            arrays[case+"_keys"] = np.array(list(map(key,candidates)),dtype="S64")
    log = pd.DataFrame(cases).sort_values("case")
    if log.case.duplicated().any() or log.groupby("year").usable.sum().tolist()!=[18,20]:
        raise ValueError("Coverage changed")
    log.to_csv(OUT/"coverage.csv",index=False,lineterminator="\n")
    np.savez_compressed(OUT/"rebased.npz",**arrays)


def rank():
    log = pd.read_csv(OUT/"coverage.csv")
    pieces = []
    with np.load(OUT/"rebased.npz",allow_pickle=False) as arrays:
        for r in log[log.usable].itertuples():
            panel = arrays[r.case]
            keys = arrays[r.case+"_keys"].astype(str)
            if (panel.shape != (61,r.candidates+2) or len(keys)!=r.candidates
                    or sorted(set(keys))!=keys.tolist() or r.origin in keys):
                raise ValueError("Candidate identity mismatch")
            data = exposure(panel[:,2:],panel[:,0])
            data.update(compare(panel))
            frame = pd.DataFrame(dict(year=r.year,case=r.case,candidate=keys,**data))
            for m in METHODS:
                frame[m] = frame[m].round(12)
                frame[m+"_rank"] = frame[m].rank(method="first",ascending=False).astype("int64")
            pieces.append(frame)
    return pd.concat(pieces,ignore_index=True)


def freeze():
    prepare()
    ranks = rank()
    ranks.to_csv(OUT/"ranks.csv.gz",index=False,lineterminator="\n",
                 compression={"method":"gzip","mtime":0})
    files = {name:digest(OUT/name) for name in ("ranks.csv.gz","coverage.csv","rebased.npz")}
    meta = dict(sources=FILES,files=files,pairs=len(ranks),cases=ranks.case.nunique())
    (OUT/"freeze.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(meta)


def replay():
    meta = json.loads((OUT/"freeze.json").read_text())
    for name, check in meta["files"].items():
        if digest(OUT/name)!=check:
            raise ValueError("Modified "+name)
    frozen = pd.read_csv(OUT/"ranks.csv.gz",float_precision="round_trip")
    current = rank()
    pd.testing.assert_frame_equal(frozen,current,atol=2e-12,rtol=0)
    print("Verified",len(current),"ranked pairs")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze",action="store_true")
    if cli.parse_args().freeze:
        freeze()
    else:
        replay()
