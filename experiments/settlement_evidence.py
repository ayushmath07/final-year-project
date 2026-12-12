"""Validate eligibility, score the two locked price budgets and expose all misses."""
import json

import pandas as pd
from experiments.settlement_rank import METHODS, OUT, key, digest
from experiments.witness_evidence import tie_range


def join():
    meta = json.loads((OUT/"freeze.json").read_text())
    for name, sha in meta["files"].items():
        if digest(OUT/name)!=sha:
            raise ValueError("Modified "+name)
    frame = pd.read_csv(OUT/"ranks.csv.gz",float_precision="round_trip")
    cases = pd.read_csv(OUT/"coverage.csv")
    docs = pd.read_csv(OUT/"evidence.csv",dtype=str,keep_default_na=False)
    docs["origin"] = docs.ticker.map(key)
    used = cases[cases.usable].merge(docs,on="origin",validate="1:1")
    positive = used.status.isin(["fixed","election"])
    gaps = (pd.to_datetime(used.loc[positive,"closed"])-pd.to_datetime(used.loc[positive,"end"])).dt.days
    if (len(docs)!=len(used) or set(used.case)!=set(frame.case)
            or len(used)!=meta["cases"] or len(frame)!=meta["pairs"]
            or not (pd.to_datetime(cases["last"])<pd.to_datetime(cases.end)).all()
            or not used.status.isin(["fixed","election","index","cash","outside","replacement"]).all()
            or not positive.eq(used.partner.ne("")).all() or gaps.abs().gt(30).any()
            or not used.source.str.startswith("https://").all()
            or not used.loc[positive,"shares"].astype(float).gt(0).all()):
        raise ValueError("Eligibility or evidence mismatch")
    frame = frame.merge(used,on=["year","case"],validate="m:1")
    frame["hit"] = frame.candidate.eq(frame.partner.map(key))
    if (len(frame)!=meta["pairs"] or frame.hit.sum()!=positive.sum()
            or frame.duplicated(["case","candidate"]).any()
            or frame.candidate.eq(frame.origin).any()
            or not frame.groupby("case").candidate.transform("size").eq(frame.candidates).all()):
        raise ValueError("Missing partner or malformed slate")
    return frame.sort_values(["case","candidate"])


def evaluate():
    frame = join()
    results, leaders = [], []
    for method in METHODS:
        expected = frame.groupby("case")[method].rank(method="first",ascending=False)
        if not expected.eq(frame[method+"_rank"]).all():
            raise ValueError("Stored ranks differ")
        for year,g in frame.groupby("year"):
            first = g[g[method+"_rank"]==1]
            bounds = [tie_range(block,method,1) for _,block in g.groupby("case")]
            top = g.sort_values([method,"case","candidate"],ascending=[False,True,True]).head(10)
            for mode, selected, limits in [
                    ("one",first,tuple(map(sum,zip(*bounds)))),
                    ("global",top,tie_range(g,method,10))]:
                results.append(dict(method=method,year=year,budget=mode,slots=len(selected),
                                    available=g.hit.sum(),hits=selected.hit.sum(),
                                    fixed_hits=(selected.hit & selected.status.eq("fixed")).sum(),
                                    tie_min=limits[0],tie_max=limits[1],tie_mean=limits[2]))
                cols = ["year","ticker","candidate","status","hit"]
                leaders.append(selected[cols].assign(method=method,budget=mode,score=selected[method]))
    cols = ["year","ticker","partner","status","closed","shares","candidates","slope"]
    cols += [m+"_rank" for m in METHODS]
    return dict(results=pd.DataFrame(results),leaders=pd.concat(leaders),
                links=frame.loc[frame.hit,cols].sort_values("closed"))


if __name__=="__main__":
    for name,table in evaluate().items():
        table.to_csv(OUT/(name+".csv"),index=False,lineterminator="\n")
        if name!="leaders":
            print(table.to_string(index=False))
