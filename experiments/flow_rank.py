"""Screen pairs using only rounded daily buyer and vendor totals."""
import hashlib
import sys
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from experiments.contract_flows import read, save, OUT

METHODS = ["repeat","pearson","log","binary","two_days","activity","shared"]


def panels(df, year):
    days = pd.date_range(str(year), f"{year}-12-31").strftime("%Y-%m-%d")
    def build(col):
        f = df.groupby([col,"date"]).amount.sum().unstack().reindex(columns=days).fillna(0.)
        return f.index.to_numpy(), np.where(f.values>0,
            2.**(np.rint(2*np.log2(np.maximum(1.,f.values)))/2),0)
    return build("buyer"), build("vendor")


def pearson(a,b):
    a = a-a.mean(axis=1,keepdims=True)
    b = b-b.mean(axis=1,keepdims=True)
    return abs((a/np.linalg.norm(a,axis=1)[:,None]) @ (b/np.linalg.norm(b,axis=1)[:,None]).T)


def score(x,y):
    # Each joint day can explain at most one repeated observation.
    # Assign greater evidence when a small total has few plausible counterparts.
    a,b = (x>0).astype(float), (y>0).astype(float)
    common = (csr_matrix(a) @ csr_matrix(b).T).toarray()
    weight = np.zeros_like(common)
    maximum = np.zeros_like(common)
    for day in range(x.shape[1]):
        i,j = np.flatnonzero(x[:,day]), np.flatnonzero(y[:,day])
        if not len(i) or not len(j):
            continue
        gap = abs(np.log2(x[i,day,None]/y[j,day]))
        kernel = 2.**(-gap)
        # Congestion penalty on both sides at the observed scale.
        mass = kernel / np.sqrt(kernel.sum(axis=0)*kernel.sum(axis=1)[:,None])
        value = np.log1p(10*mass)
        index = np.ix_(i,j)
        weight[index] += value
        maximum[index] = np.maximum(maximum[index],value)
    # Drop the strongest coincidence. Normalize by the number of possible repeats.
    denom = np.maximum(1, a.sum(axis=1)[:,None]*b.sum(axis=1))
    raw = pearson(x,y)
    return dict(repeat=(weight-maximum)/denom**.25,
                pearson=raw, log=pearson(np.log1p(x), np.log1p(y)),
                binary=pearson(a,b), two_days=np.where(common>=2,raw,-1),
                activity=denom, shared=common)


def rank(year, limit=500):
    (buyers,x),(vendors,y) = panels(read(f"flows_{year}_12"),year)
    # Permute both axes deterministically so identifiers carry no ranking signal.
    rng = np.random.default_rng(83017)
    i,j = rng.permutation(len(x)),rng.permutation(len(y))
    buyers,x,vendors,y = buyers[i],x[i],vendors[j],y[j]
    results = []
    for method, data in score(x,y).items():
        data[buyers[:,None]==vendors] = -np.inf
        data = data.round(10)
        idx = np.argsort(-data.ravel(),kind="stable")[:limit]
        a,b = np.unravel_index(idx,data.shape)
        print(year,method,len(x),len(y), (data==data[a[99],b[99]]).sum(),flush=True)
        results.append(pd.DataFrame(dict(method=method,buyer=buyers[a],vendor=vendors[b],
                                          score=data[a,b],rank=np.arange(1,len(a)+1))))
    save(pd.concat(results),f"leaders_{year}")


def evaluate(year):
    leaders = read(f"leaders_{year}")
    base = read(f"flows_{year}_12")
    future = read(f"flows_{year+1}_6")
    keys = ["buyer","vendor"]
    def edges(df):
        return set(zip(df.buyer,df.vendor))
    test = edges(future)
    earlier = edges(base)
    new_award = edges(future[~future.award.isin(base.award)])
    for label,pairs in dict(past=earlier,hit=test,other_award=new_award,
                            unseen=test-earlier).items():
        leaders[label] = [pair in pairs for pair in zip(leaders.buyer,leaders.vendor)]
    save(leaders,f"evaluation_{year}")
    for k in (50,100,250,500):
        print(year,k,leaders[leaders["rank"]<=k].groupby("method")[
            ["past","hit","other_award","unseen"]].sum(),flush=True)


if __name__ == "__main__":
    {"rank":rank,"evaluate":evaluate}[sys.argv[1]](int(sys.argv[2]))
