"""Post-evaluation identifier sensitivity and matched alert budgets."""
import json

import duckdb
import numpy as np
import pandas as pd

from experiments.fund_inputs import BASE, CACHE, OUT, fetch, digest
from experiments.fund_evidence import evaluate, METHODS
from experiments.fund_rank import panels


def identifier_audit():
    archive = fetch("identifiers5.parquet",BASE.format("IDENTIFIERS"))
    (OUT/"identifier_input.json").write_text(json.dumps(archive,indent=2)+"\n")
    info = OUT.parent/"mandates"
    source = CACHE.parent/"mandates/ishares.csv"
    item = next(r for r in json.loads((info/"roster_inputs.json").read_text()) if r["file"]=="ishares.csv")
    if digest(source)!=item["sha256"]:
        raise ValueError("Changed historical ISIN roster")
    stocks = pd.read_csv(info/"issuers.csv")
    stocks = stocks[stocks.eligible]
    dated = pd.read_csv(source)
    dated["symbol"] = dated.symbol.replace({"BRKB":"BRK-B","BFB":"BF-B"})
    paired = stocks.merge(dated[["symbol","ISIN"]],on="symbol",validate="1:1")
    if len(paired)!=len(stocks) or not paired.ISIN.is_unique:
        raise ValueError("Ambiguous ISIN")
    raw = pd.read_csv(OUT/"equities.csv.gz")
    ids = duckdb.read_parquet(str(CACHE/"identifiers5.parquet"))
    table = duckdb.sql("""SELECT DISTINCT id, sha256(trim(IDENTIFIER_ISIN)) AS isin_hash,
        trim(IDENTIFIER_ISIN) AS ISIN FROM raw JOIN ids ON HOLDING_ID=raw.id
        WHERE IDENTIFIER_ISIN IS NOT NULL""").df()
    names = table.merge(paired[["ticker","ISIN"]],on="ISIN",validate="m:1")
    alt = raw.merge(names[["id","ticker","isin_hash"]],on="id",validate="1:1")
    base = raw.merge(stocks[["security_hash","ticker"]],on="security_hash",validate="m:1")
    both = base.merge(alt,on="id",validate="1:1")
    if not both.ticker_x.eq(both.ticker_y).all():
        raise ValueError("Disagreement between primary and alternative identifiers")
    extra = alt[~alt.id.isin(base.id)].sort_values("id")
    print(len(base),len(alt),len(both),len(extra))
    extra[["fund","id","issuer","isin_hash","ticker"]].to_csv(
        OUT/"additional.csv",index=False,lineterminator="\n")


def matched(audit):
    rows = []
    for bp in (1,5,10):
        for fund,group in audit.groupby("fund"):
            selected = group.loc[group.gap>bp+1e-7]
            k = len(selected)
            for method in ("survivors",*METHODS):
                chosen = selected if method=="survivors" else group[group[method+"_rank"]<=k]
                rows.append(dict(fund=fund,bp=bp,method=method,slots=k,hits=chosen.hit.sum(),
                                 held=chosen.held.sum()))
    return pd.DataFrame(rows)


def diagnostic(audit):
    """Use end weights for a feasibility check only, never for discovery ranking."""
    rows, examples = [], []
    for fund,tickers,x,y,*_ in panels():
        g = audit[audit.fund==fund.fund]
        if g.ticker.tolist()!=tickers:
            raise ValueError("Panel mismatch")
        w = g.net_pct.fillna(0).to_numpy()/100
        if (w<0).any() or w.sum()>1:
            raise ValueError("Disclosed subset outside simplex")
        error = np.abs(y-x@w).mean()
        extra = error-g.loss.iloc[0]
        if extra < -1e-7:
            raise ValueError("Better than optimum")
        forced = (g.gap>extra+1e-7).to_numpy()
        floor = (g.gap.to_numpy()[forced]-extra)/g.margin.to_numpy()[forced]
        if np.any(floor>w[forced]+1e-7):
            raise ValueError("Inconsistent disclosed-weight bound")
        rows.append(dict(fund=fund.fund,end_loss=error,extra_bp=extra,forced=forced.sum(),
                         top_ten=g.hit.to_numpy()[forced].sum(),
                         names=" ".join(g.ticker.to_numpy()[forced])))
        for j in np.flatnonzero(g.hit.to_numpy()):
            v = x[:,j]-x[:,j].mean()
            slope = v@(y-y.mean())/(v@v)
            corr = v@(y-y.mean())/(np.linalg.norm(v)*np.linalg.norm(y-y.mean()))
            examples.append(dict(fund=fund.fund,ticker=tickers[j],corr=corr,
                                 end_weight=w[j],slope=slope,remainder=slope-w[j],
                                 filed_rank=g.filed_rank.iloc[j],floor_rank=g.floor_rank.iloc[j],
                                 pearson_rank=g.pearson_rank.iloc[j]))
    return pd.DataFrame(rows),pd.DataFrame(examples)


if __name__=="__main__":
    import sys
    if "--extract" in sys.argv:
        identifier_audit()
    tables = evaluate(pd.read_csv(OUT/"additional.csv"))
    for name in ("results","coverage","sensitivity"):
        tables[name].to_csv(OUT/("extended_"+name+".csv"),index=False,lineterminator="\n")
    print(tables["results"].groupby("method")[["hits","any_held","first"]].sum())
    print(tables["sensitivity"].groupby("extra_bp").sum(numeric_only=True))
    primary = evaluate()["audit"]
    frame = matched(primary)
    frame.to_csv(OUT/"matched.csv",index=False,lineterminator="\n")
    print(frame.groupby(["method","bp"]).hits.sum().unstack())
    checks, examples = diagnostic(primary)
    checks.to_csv(OUT/"end_weights.csv",index=False,lineterminator="\n")
    examples.to_csv(OUT/"cancellation.csv",index=False,lineterminator="\n")
