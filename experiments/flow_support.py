"""Sensitivity to singleton activity and public amount rounding."""
import numpy as np
import pandas as pd
from experiments.flow_rank import panels, score, read, save, pearson


def robustness(year):
    base = read(f"flows_{year}_12")
    (buyers,x),(vendors,y) = panels(base,year)
    def exact(field):
        days = pd.date_range(str(year), f"{year}-12-31").strftime("%Y-%m-%d")
        return base.groupby([field,"date"]).amount.sum().unstack().reindex(columns=days).fillna(0.).values
    rng = np.random.default_rng(83017)
    i,j = rng.permutation(len(x)),rng.permutation(len(y))
    buyers,x,vendors,y = buyers[i],x[i],vendors[j],y[j]
    raw = pearson(exact("buyer")[i],exact("vendor")[j])
    a,b = (x>0).sum(axis=1), (y>0).sum(axis=1)
    scores = score(x,y)
    scores["unrounded"] = raw
    scores["log3"] = np.where(scores["shared"]>=3,scores["log"],-1)
    output = []
    for m in ("repeat","pearson","unrounded","log3","shared","two_days"):
        data = scores[m].round(10)
        data[buyers[:,None]==vendors]=-np.inf
        for days in (1,2,5,10):
            data[a<days,:] = -np.inf
            data[:,b<days] = -np.inf
            top = np.argsort(-data.ravel(),kind="stable")[:100]
            left,right = np.unravel_index(top,data.shape)
            assert data[left,right].min()>=0
            output.append(pd.DataFrame(dict(method=m,days=days,buyer=buyers[left],
                          vendor=vendors[right],score=data[left,right],rank=np.arange(1,101))))
    save(pd.concat(output),f"support_{year}")


if __name__ == "__main__":
    import sys
    robustness(int(sys.argv[1]))
