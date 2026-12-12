"""Tie, support and repeated-buyer diagnostics for contract flows."""
import numpy as np
import pandas as pd
from scipy.stats import hypergeom
from experiments.flow_rank import panels, score, read, save, OUT


def audit(year):
    base = read(f"flows_{year}_12")
    future = read(f"flows_{year+1}_6")
    (buyers,x),(vendors,y) = panels(base,year)
    valid = buyers[:,None]!=vendors
    positive = np.zeros_like(valid)
    i = pd.Index(buyers).get_indexer(future.buyer)
    j = pd.Index(vendors).get_indexer(future.vendor)
    take = (i>=0)&(j>=0)
    positive[i[take],j[take]] = True
    print(year, len(base),len(future), len(buyers),len(vendors),valid.sum(),positive.sum())
    rows = []
    data = score(x,y)
    for method in ["pearson","log","binary"]:
        for threshold in (3,5,10):
            data[method+str(threshold)] = np.where(data["shared"]>=threshold,data[method],-1)
    for method,m in data.items():
        m = m.round(10)
        m[~valid] = -np.inf
        for k in (50,100,250,500):
            cut = np.partition(m.ravel(),-k)[-k]
            if cut < 0:
                continue
            fixed = m>cut
            ties = m==cut
            n = int(ties.sum())
            slots = k-int(fixed.sum())
            successes = int(positive[ties].sum())
            locked = int(positive[fixed].sum())
            lo,hi = hypergeom.ppf([.025,.975],n,successes,slots)+locked
            rows.append(dict(year=year,method=method,k=k,ties=n,free=slots,
                       expected=locked+slots*successes/n,lo=lo,hi=hi,
                       best=locked+min(slots,successes),worst=locked+max(0,slots-n+successes)))
    report = pd.DataFrame(rows)
    print(report[report.k==100].to_string(index=False))
    save(report,f"ties_{year}")


if __name__ == "__main__":
    import sys
    audit(int(sys.argv[1]))
