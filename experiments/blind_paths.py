"""Recover the common shift from unlabeled state multiplicities."""
import numpy as np
import pandas as pd
from experiments.state_paths import OUT, symbols


def blind(x,y):
    """Integer states, shape (time, firms). No pairing or market state provided."""
    dx,dy=np.diff(x,axis=0)%3,np.diff(y,axis=0)%3
    def histogram(z):
        return np.stack([(z==b).mean(axis=1) for b in range(3)],axis=1)
    a,b=map(histogram,(dx,dy))
    loss=np.stack([abs(np.roll(a,s,axis=1)-b).sum(axis=1) for s in range(3)])
    best=loss.argmin(axis=0)
    active=(np.isclose(loss,loss.min(axis=0)).sum(axis=0)==1)
    corrected=(dy[active]-best[active,None])%3
    if not active.any():
        return np.zeros((x.shape[1],y.shape[1])),active,best
    return np.array([(corrected==col[:,None]).mean(axis=0)
                     for col in dx[active].T]),active,best


def simulate():
    rows=[]
    for seed in range(20):
        for label,n,t,p in [("exact",250,32,1.),("short",250,5,1.),("noise",250,64,.8),
                            ("weak",250,64,.5),("null",250,64,1/3),("scale",500,64,.8),
                            ("balanced",249,64,1.),("unequal",250,64,1.)]:
            rng=np.random.default_rng(1700+seed)
            x=rng.integers(3,size=(t,n))
            if label=="balanced":
                dx=np.stack([rng.permutation(np.arange(n)%3) for _ in range(t-1)])
                x[1:]=(x[0]+dx.cumsum(axis=0))%3
            r=rng.integers(3,size=(t,1))
            parent=rng.permutation(n)
            if label=="unequal":
                parent=rng.integers(n,size=n)
            y=(x[:,parent]+r+rng.integers(3,size=n)+
               rng.choice(3,size=(t,n),p=[p,(1-p)/2,(1-p)/2]))%3
            score,active,shift=blind(x,y)
            with np.errstate(invalid="ignore", divide="ignore"):
                pearson=abs(np.corrcoef(x.T,y.T)[:n,n:])
            def hits(s):
                # Each destination investigates one possible parent.
                return int((np.nan_to_num(s).argmax(axis=0)==parent).sum())
            rows.append(dict(seed=seed,regime=label,n=n,sessions=t,active=int(active.sum()),
                             errors=int(((shift!=np.diff(r[:,0])%3)&active).sum()),
                             blind=hits(score),pearson=hits(pearson)))
    f=pd.DataFrame(rows)
    f.to_csv(OUT/"blind_trials.csv",index=False)
    print(f.groupby("regime").mean().round(2).to_string())


def real():
    import sys
    import duckdb
    from experiments.state_paths import ROOT
    frames=[]
    for year in (2019,2020):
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
        origins=z.columns.intersection("GM INTC LDOS BA F CSCO NOC LMT DE TXN MMM PG".split())
        design=np.column_stack([np.ones(len(r)),market])
        resid=pd.DataFrame(r.values-design@np.linalg.lstsq(design,r.values,rcond=None)[0],columns=r.columns)
        for origin in origins:
            names=r.columns.drop(origin)
            f=pd.DataFrame(index=names)
            for h in [0,1,2]:
                s,active,_=blind(z[origins].values[:len(z)-h],z[names].values[h:])
                f[f"h{h}"]=s[origins.get_loc(origin)]
            f["blind"]=f.max(axis=1)
            f["pearson"]=r[names].corrwith(r[origin]).abs()
            f["adjusted"]=resid[names].corrwith(resid[origin]).abs()
            for m in ("blind","pearson","adjusted"):
                f[m+"_rank"]=f[m].round(12).rank(ascending=False,method="first").astype(int)
            frames.append(f.assign(origin=origin,year=year))
        print(year,len(names),list(origins))
    pd.concat(frames).to_csv(OUT/"blind.csv",index_label="candidate")


if __name__=="__main__":
    real()
    simulate()
