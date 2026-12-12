"""Exploratory timing check using the same opportunity set at three horizons."""
import numpy as np
import pandas as pd

from experiments.settlement_rank import DATA, OUT, FILES, digest, compare, exposure, key
from experiments.settlement_evidence import join

OFFSETS = (504,252,5,0)


def build():
    import duckdb
    if any(digest(DATA/(name+".parquet"))!=sha for name,sha in FILES.items()):
        raise ValueError("Unexpected snapshot")
    m = duckdb.read_parquet(str(DATA/"membership_intervals.parquet")).df()
    names = {key(t):t for t in m.ticker}
    raw = duckdb.sql("""SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE year(date) BETWEEN 2012 AND 2016 AND adj_close>0
        AND source NOT LIKE '%patch%'""",params=[str(DATA/"prices.parquet")]).df()
    quotes = raw.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    quotes = quotes[quotes.SPY.notna()]
    log = pd.read_csv(OUT/"coverage.csv")
    data = {}
    with np.load(OUT/"rebased.npz",allow_pickle=False) as frozen:
        for row in log[log.usable].itertuples():
            tickers = [names[k] for k in frozen[row.case+"_keys"].astype(str)]
            panel = quotes.loc[quotes.index < row.end,[names[row.origin],"SPY",*tickers]]
            for offset in OFFSETS[:-1]:
                block = panel.iloc[-61-offset:-offset]
                if len(block)!=61:
                    raise ValueError("Truncated history")
                data[row.case+str(offset)] = block.to_numpy()/block.iloc[0].to_numpy()
                data[row.case+"date"+str(offset)] = str(block.index[-1].date())
    np.savez_compressed(OUT/"earlier.npz",**data)


def evaluate(offsets=OFFSETS):
    rows,omitted = [],[]
    frame = join()
    with np.load(OUT/"rebased.npz",allow_pickle=False) as frozen, np.load(
            OUT/"earlier.npz",allow_pickle=False) as early:
        for case,g in frame.groupby("case"):
            dates = {k:str(early[case+"date"+str(k)]) for k in offsets[:-1]}
            dates[0] = g["last"].iloc[0]
            blocks = {k:early[case+str(k)] for k in offsets[:-1]}
            blocks[0] = frozen[case]
            valid = np.logical_and.reduce([np.isfinite(v).all(axis=0) for v in blocks.values()])
            if not valid[:2].all():
                omitted.append((g.ticker.iloc[0],"missing target or benchmark"))
                continue
            assert np.array_equal(g.candidate.to_numpy(),frozen[case+"_keys"].astype(str))
            candidate = g.loc[valid[2:]]
            if g.hit.any() and not candidate.hit.any():
                omitted.append((g.ticker.iloc[0],"missing documented partner"))
                continue
            for offset in offsets:
                panel = blocks[offset][:,valid]
                scores = exposure(panel[:,2:],panel[:,0])
                scores.update(compare(panel))
                for method in ("balanced","pearson","adjusted"):
                    values = pd.Series(scores[method],index=candidate.index).round(12)
                    ranks = values.rank(method="first",ascending=False).astype(int)
                    if offset==0 and not np.allclose(values,candidate[method],atol=2e-12,rtol=0):
                        raise ValueError("Near-window score drift")
                    actual = ranks[candidate.hit]
                    rows.append(dict(ticker=g.ticker.iloc[0],sessions_earlier=offset,
                                     last=dates[offset],method=method,candidates=len(candidate),
                                     eligible=bool(len(actual)),hit=bool(actual.eq(1).any()),
                                     rank=int(actual.iloc[0]) if len(actual) else None))
    return pd.DataFrame(rows),pd.DataFrame(omitted,columns=["ticker","reason"])


if __name__=="__main__":
    import sys
    if "--build" in sys.argv:
        build()
    table, missing = evaluate((504,252,0))
    table.to_csv(OUT/"timing.csv",index=False,lineterminator="\n")
    missing.to_csv(OUT/"omitted.csv",index=False,lineterminator="\n")
    print(missing.to_string(index=False))
    print(table.groupby(["sessions_earlier","method"]).hit.agg(["size","sum"]))
    print(table[table.eligible].pivot(index="ticker",columns=["sessions_earlier","method"],values="rank").to_string())
    prior, omitted = evaluate((5,0))
    prior.to_csv(OUT/"before_close.csv",index=False,lineterminator="\n")
    print(omitted.to_string(index=False))
    print(prior.groupby(["sessions_earlier","method"]).hit.agg(["size","sum"]))
