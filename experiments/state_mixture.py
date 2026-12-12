"""Second, separately locked experiment. Finite mixture of ternary channels."""
import sys
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from experiments.state_paths import OUT, ROOT, symbols, scan


def mixture(x,y,state,delays=(0,1,2)):
    x,y,state = map(np.asarray,(x,y,state))
    terms = []
    t = np.arange(len(x)-max(delays))
    for h in delays:
        for sign in (1,-1):
            for c in (0,1,-1):
                d = (y[t+h] - (sign*x[t]+c*state[t])[:,None]) % 3
                for b in range(3):
                    m = (d==b).sum(axis=0)
                    for p in (.40,.50,.65):
                        terms.append(m*np.log(3*p)+(len(t)-m)*np.log(1.5*(1-p)))
    return logsumexp(terms,axis=0)-np.log(len(terms))


def main():
    import duckdb
    frames=[]
    for year in (2023,2024):
        file=OUT/f"returns_{year}.csv.gz"
        if len(sys.argv)>1:
            members=duckdb.read_parquet(str(ROOT/"data/real/membership_intervals.parquet")).df()
            date=pd.Timestamp(year-1,12,31)
            names=set(members.loc[(members.start<=date)&(members.end.fillna(date)>=date),"ticker"])
            raw=duckdb.sql("""select date,ticker,adj_close from read_parquet(?)
                where year(date)=? and source <> 'carried-patch'""",params=[sys.argv[1],year]).df()
            p=raw.pivot(index="date",columns="ticker",values="adj_close").sort_index()
            p=p.loc[p.SPY.notna(), sorted((names & set(p))|{"SPY"})]
            r=np.log(p.where(p>0)).diff().iloc[1:].dropna(axis=1)
            r.loc[:,r.std()>0].to_csv(file,index=False,compression={"method":"gzip","mtime":0})
        r=pd.read_csv(file)
        market=r.pop("SPY")
        z=symbols(r.sub(market,axis=0))
        state=symbols(market)
        design=np.column_stack([np.ones(len(r)),market])
        resid=pd.DataFrame(r.values-design@np.linalg.lstsq(design,r.values,rcond=None)[0],columns=r.columns)
        for origin in "INTC LDOS GM NOC LMT DE".split():
            if origin not in r:
                print("missing",origin,year)
                continue
            names=r.columns.drop(origin)
            args=z[origin],z[names],state
            f=pd.DataFrame(dict(mixture=mixture(*args),channel=scan(*args)[0],
                                pearson=r[names].corrwith(r[origin]).abs(),
                                adjusted=resid[names].corrwith(resid[origin]).abs()),index=names)
            for m in list(f):
                f[m+"_rank"]=f[m].round(12).rank(ascending=False,method="first").astype(int)
            frames.append(f.assign(year=year,origin=origin))
    pd.concat(frames).to_csv(OUT/"second.csv",index_label="candidate")


if __name__=="__main__":
    main()
