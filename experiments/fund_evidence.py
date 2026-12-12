"""Join prices to previously unseen N-PORT stock positions after ranking."""
import argparse
import json

import duckdb
import numpy as np
import pandas as pd

from experiments.fund_inputs import OUT, CACHE, BASE, fetch, fund_roster
from experiments.fund_verify import METHODS, verify
from experiments.witness_evidence import tie_range


def extract():
    record = fetch("holdings5.parquet",BASE.format("FUND_REPORTED_HOLDING"))
    path = OUT/"holding_input.json"
    if path.exists() and record!=json.loads(path.read_text()):
        raise ValueError("Holdings archive revision")
    path.write_text(json.dumps(record,indent=2)+"\n")
    funds = fund_roster()
    if not funds.accession.equals(pd.read_csv(OUT/"funds.csv").accession):
        raise ValueError("Different reports")
    holdings = duckdb.read_parquet(str(CACHE/record["file"]))
    rows = duckdb.sql("""SELECT fund, accession, HOLDING_ID AS id, ISSUER_NAME AS issuer,
            sha256(trim(ISSUER_CUSIP)) AS security_hash, CURRENCY_CODE AS currency,
            CAST(CURRENCY_VALUE AS DOUBLE) AS usd, CAST(PERCENTAGE AS DOUBLE) AS net_pct
        FROM holdings JOIN funds ON accession=ACCESSION_NUMBER
        WHERE ASSET_CAT='EC' AND PAYOFF_PROFILE='Long' AND CURRENCY_VALUE>0 AND BALANCE>0
        ORDER BY fund,id""").df()
    if (not rows.currency.eq("USD").all() or rows.duplicated(["accession","id"]).any()
            or set(rows.fund)!=set(funds.fund)):
        raise ValueError("Inconsistent security data")
    rows.to_csv(OUT/"equities.csv.gz",index=False,lineterminator="\n",
                compression={"method":"gzip","mtime":0})
    print("Long positive equities",len(rows))


def label(frame,extra=None):
    roster = pd.read_csv(OUT.parent/"mandates/issuers.csv")
    raw = pd.read_csv(OUT/"equities.csv.gz",float_precision="round_trip")
    funds = pd.read_csv(OUT/"funds.csv").set_index("fund")
    if (not raw.accession.eq(raw.fund.map(funds.accession)).all()
            or not raw.usd.gt(0).all() or not raw.currency.eq("USD").all()
            or raw.duplicated(["accession","id"]).any()):
        raise ValueError("Inconsistent position records")
    mapped = raw.merge(roster.loc[roster.eligible,["ticker","security_hash"]],
                       on="security_hash",validate="m:1")
    if extra is not None:
        added = raw.merge(extra[["id","ticker"]],on="id",validate="1:1")
        if set(added.id)&set(mapped.id) or len(added)!=len(extra):
            raise ValueError("Overlapping evidence")
        mapped = pd.concat([mapped,added])
    positions = mapped.groupby(["fund","ticker"],as_index=False)[["usd","net_pct"]].sum()
    data = frame.merge(positions,on=["fund","ticker"],how="left",validate="1:1")
    data["held"] = data.usd.notna()
    data["filed_rank"] = data.groupby("fund").usd.rank(method="first",ascending=False)
    data["hit"] = data.filed_rank.le(10)
    coverage = data.groupby("fund").agg(candidates=("ticker","size"),covered=("held","sum"),
                                        covered_pct=("net_pct","sum"),targets=("hit","sum"))
    coverage["equity_rows"] = raw.groupby("fund").size()
    coverage["total_equity_pct"] = raw.groupby("fund").net_pct.sum()
    return data,coverage.reset_index()


def evaluate(extra=None):
    frame,_ = verify()
    data,coverage = label(frame,extra)
    results, sensitivities = [], []
    for fund,g in data.groupby("fund"):
        for method in METHODS:
            top = g[g[method+"_rank"]<=10]
            first = top[top[method+"_rank"]==1]
            rounded = g.assign(score=g[method].round(10))
            lo, hi, avg = tie_range(rounded,"score",10)
            one = rounded.assign(hit=rounded.filed_rank.eq(1))
            a,b,c = tie_range(one,"score",1)
            results.append(dict(fund=fund,family=g.family.iloc[0],method=method,slots=len(top),
                                hits=top.hit.sum(),any_held=top.held.sum(),first=first.filed_rank.eq(1).sum(),
                                tie_low=lo,tie_high=hi,tie_mean=avg,first_low=a,first_high=b,first_mean=c))
        for budget in (0,1,5,10):
            selected = g[g.gap>budget+1e-7]
            weights = (selected.gap-budget)/selected.margin
            sensitivities.append(dict(fund=fund,extra_bp=budget,positive=len(selected),
                                      top_ten=selected.hit.sum(),held=selected.held.sum(),
                                      mass_floor=weights.sum(),above_report=(weights>selected.net_pct.fillna(0)/100+1e-6).sum()))
    columns = ["fund","ticker","filed_rank","usd","net_pct","held","hit","floor","gap",
               "margin","lad","loss"]+[m+"_rank" for m in METHODS]
    return dict(coverage=coverage,results=pd.DataFrame(results),
                sensitivity=pd.DataFrame(sensitivities),audit=data[columns])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract",action="store_true")
    if parser.parse_args().extract:
        extract()
    tables = evaluate()
    for name,table in tables.items():
        if name=="audit":
            table.to_csv(OUT/"audit.csv.gz",index=False,lineterminator="\n",
                         compression={"method":"gzip","mtime":0})
        else:
            table.to_csv(OUT/(name+".csv"),index=False,lineterminator="\n")
    totals = tables["results"].groupby("method").sum(numeric_only=True)
    print(totals.to_string())
    print(tables["results"].groupby(["method","family"]).hits.sum().unstack())
    print(tables["sensitivity"].groupby("extra_bp").sum(numeric_only=True))
    print(tables["coverage"].sum(numeric_only=True))
