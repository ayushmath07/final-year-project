"""Three-state channel scan. All scores except the explicit controls use counts."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/research/state_paths"


def scan(x, y, state, delays=(0, 1, 2), contextual=True):
    """Rows are sessions, columns are candidates. Use the weakest half."""
    x, y, state = map(np.asarray, (x, y, state))
    scores, keys = [], []
    for h in delays:
        for sign in (1, -1):
            for context in ((0, 1, -1) if contextual else (0,)):
                votes = []
                for ix in np.array_split(np.arange(len(x)), 2):
                    t = ix[:len(ix)-h]
                    d = (y[t+h] - (sign*x[t]+context*state[t])[:, None]) % 3
                    votes.append(np.stack([(d == b).mean(axis=0) for b in range(3)]))
                scores.extend(np.minimum(*votes))
                keys.extend((h, sign, context, b) for b in range(3))
    a = np.array(scores)
    return a.max(axis=0), np.array(keys)[a.argmax(axis=0)]


def symbols(r):
    return (r.rank(method="average", pct=True)*3).apply(np.ceil).astype(int)-1


def prepare(path):
    import duckdb
    members = duckdb.read_parquet(
        str(ROOT/"data/real/membership_intervals.parquet")).df()
    for year, origins in [(2021, ["INTC", "TXN", "GM", "F", "PG"]), (2022, ["CSCO", "MMM", "INTC", "LDOS", "BA", "PG"])]:
        date = pd.Timestamp(year-1, 12, 31)
        names = set(members.loc[(members.start <= date) & (members.end.fillna(date) >= date), "ticker"])
        raw = duckdb.sql("""select date,ticker,adj_close from read_parquet(?)
            where year(date)=? and source <> 'carried-patch'""",params=[path,year]).df()
        p = raw.pivot(index="date", columns="ticker", values="adj_close").sort_index()
        p = p.loc[p.SPY.notna(), sorted((names & set(p)) | {"SPY"})]
        r = np.log(p.where(p>0)).diff().iloc[1:].dropna(axis=1)
        r = r.loc[:, r.std()>0]
        r.to_csv(OUT/f"returns_{year}.csv.gz",index=False,compression={"method":"gzip","mtime":0})
        print(year, r.shape, set(origins)-set(r))


def rank():
    frames = []
    for year, origins in [(2021, ["INTC", "TXN", "GM", "F", "PG"]), (2022, ["CSCO", "MMM", "INTC", "LDOS", "BA", "PG"])]:
        r = pd.read_csv(OUT/f"returns_{year}.csv.gz")
        market = r.pop("SPY")
        excess = r.sub(market,axis=0)
        z = symbols(excess)
        state = symbols(market)
        # Conventional baselines only. No control enters the channel scores.
        design = np.column_stack([np.ones(len(r)),market])
        resid = pd.DataFrame(r.values-design@np.linalg.lstsq(design,r.values,rcond=None)[0],columns=r.columns)
        for origin in origins:
            names = r.columns.drop(origin)
            score, keys = scan(z[origin],z[names],state)
            plain, _ = scan(z[origin],z[names],state,contextual=False)
            f = pd.DataFrame(keys,columns=["delay","sign","context","offset"],index=names)
            f["channel"], f["plain"] = score, plain
            f["pearson"] = r[names].corrwith(r[origin]).abs()
            f["adjusted"] = resid[names].corrwith(resid[origin]).abs()
            for m in ("channel","plain","pearson","adjusted"):
                f[m+"_rank"] = f[m].round(12).rank(ascending=False,method="first").astype(int)
            frames.append(f.assign(year=year,origin=origin))
    pd.concat(frames).to_csv(OUT/"frozen.csv",index_label="candidate")


if __name__ == "__main__":
    import sys
    if len(sys.argv)>1:
        prepare(sys.argv[1])
    rank()
