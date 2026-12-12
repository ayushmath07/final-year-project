"""Controlled falsification and label joins for the two frozen experiments."""
import numpy as np
import pandas as pd
from experiments.state_paths import OUT, scan
from experiments.state_mixture import mixture


def experiment(seed, regime, n=256):
    rng=np.random.default_rng(seed)
    length={"short":60,"long":504}.get(regime,180)
    degree=10 if regime=="dense" else 4
    p=.44 if regime=="weak" else .65
    r=rng.integers(3,size=length)
    x=rng.integers(3,size=(8,length))
    y=rng.integers(3,size=(length,n))
    edges=rng.permutation(n)[:8*degree].reshape(8,degree)
    h=4 if regime=="late" else 1
    for i,targets in enumerate(edges):
        for j in targets:
            noise=rng.choice(3,size=length-h,p=[p,(1-p)/2,(1-p)/2])
            if regime=="rare":
                noise=np.where(rng.random(len(noise))<.15,noise,rng.integers(3,size=len(noise)))
            if regime!="null":
                y[h:,j]=(x[i,:-h]+r[:-h]+noise)%3
    if regime=="scrambled":
        r=rng.permutation(r)
    if regime=="wrong_origin":
        x=np.roll(x,1,axis=0)
    if regime=="common":
        # Every source copies a common driver. Source identity becomes ambiguous.
        x[:]=x[0]
        for targets in edges:
            for j in targets:
                y[h:,j]=(x[0,:-h]+r[:-h]+rng.choice(3,length-h,p=[p,(1-p)/2,(1-p)/2]))%3
    rows=[]
    for i,targets in enumerate(edges):
        a,keys=scan(x[i],y,r)
        scores={"split":a,"plain":scan(x[i],y,r,contextual=False)[0],
                "mixture":mixture(x[i],y,r)}
        # Oracle-lag control even in the outside-horizon regime.
        u=x[i,:-h].astype(float)
        v=y[h:].astype(float)
        u-=u.mean()
        v-=v.mean(axis=0)
        scores["pearson"]=abs(u@v)/(np.linalg.norm(u)*np.linalg.norm(v,axis=0))
        reverse=[scan(y[:,j],x[i,:,None],r)[0][0] for j in targets]
        blocks=np.array_split(np.arange(length),2)
        tops=[]
        for ix in blocks:
            s=mixture(x[i,ix],y[ix],r[ix])
            tops.append(set(np.argsort(-s,kind="stable")[:10]))
        stable=tops[0]&tops[1]
        matched=set(np.argsort(-scores["mixture"],kind="stable")[:len(stable)])
        row=dict(seed=seed,regime=regime,origin=i,degree=degree,candidates=n,sessions=length,
                 delay_correct=int((keys[targets,0]==h).sum()),
                 forward=float(((a[targets]>reverse)+.5*(a[targets]==reverse)).sum()),
                 overlap=len(stable),stable_hits=len(stable&set(targets)),
                 matched_hits=len(matched&set(targets)))
        for method,score in scores.items():
            row[method]=len(set(np.argsort(-score,kind="stable")[:10])&set(targets))
        rows.append(row)
    return rows


def awards():
    for data,labels in [("frozen","awards"),("second","later")]:
        scores=pd.read_csv(OUT/f"{data}.csv")
        truths=pd.read_csv(OUT/f"{labels}.csv")
        joined=truths.merge(scores,how="left",validate="1:1")
        assert joined.pearson_rank.notna().all()
        joined.to_csv(OUT/f"{labels}_joined.csv",index=False)
        primary=joined.loc[joined.source.ne(4)]
        methods=[c for c in primary if c.endswith("_rank")]
        print(labels,[(k,primary[methods].le(k).sum().to_dict()) for k in [10,25]])
        print("hits by issuer",primary[methods].le(10).groupby(primary.origin).sum())


if __name__=="__main__":
    awards()
    results=[]
    for regime in ["base","short","long","weak","dense","rare","late","scrambled",
                   "wrong_origin","common","null","wide"]:
        for seed in range(20):
            results.extend(experiment(41200+seed,regime,1000 if regime=="wide" else 256))
    df=pd.DataFrame(results)
    df.to_csv(OUT/"trials.csv",index=False)
    cols=["degree","split","plain","mixture","pearson","delay_correct","forward","overlap","stable_hits","matched_hits"]
    mean=df.groupby("regime")[cols].mean()
    mean.to_csv(OUT/"simulation.csv")
    print(mean.round(3).to_string())
    for name,g in df.groupby("regime"):
        paired=g.groupby("seed")[["mixture","pearson"]].mean().values
        draws=np.random.default_rng(123).integers(20,size=(10000,20))
        m,p=paired[draws].mean(axis=1).T
        print(name,np.quantile(m-10*p,[.025,.975]))
