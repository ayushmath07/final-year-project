"""Sensitivity to budget, ties, repeated edges and group concentration."""
import numpy as np
import pandas as pd
from scipy.stats import hypergeom
from experiments.contract_flows import OUT, read


def budgets():
    years = (2023,2025)
    all_rows = pd.concat([read(f"evaluation_{y}").assign(year=y) for y in years])
    ties = pd.concat([read(f"ties_{y}") for y in years])
    rows = []
    for k in [50,100,250,500]:
        frame = all_rows[all_rows["rank"].le(k)&all_rows.method.isin(["repeat","pearson"])]
        r = dict(k=k)
        for m,g in frame.groupby("method"):
            h = g[g.hit]
            r[m] = len(h)
            r[m+"_distinct"] = len(h.drop_duplicates(["buyer","vendor"]))
            r[m+"_unseen"] = h.unseen.sum()
        dist = np.array([1.])
        for t in ties[(ties.k==k)&(ties.method=="pearson")].itertuples():
            assert t.free==k and t.best<k and t.worst==0
            dist = np.convolve(dist,hypergeom.pmf(np.arange(t.best+1),t.ties,t.best,k))
        r["tie_mean"] = np.arange(len(dist))@dist
        r["tie_q975"] = np.searchsorted(dist.cumsum(),.975)
        r["tie_prob_exceed_tenth"] = dist[int(r["repeat"]//10)+1:].sum()
        r["log5"] = ties[(ties.k==k)&(ties.method=="log5")].expected.sum()
        for key in ("buyer","vendor"):
            counts = frame.groupby([key,"method"]).hit.sum().unstack(fill_value=0)
            delta = (counts["repeat"]-10*counts.pearson).to_numpy()
            rng = np.random.default_rng(830)
            draws = np.concatenate([rng.choice(delta,(500,len(delta))).sum(axis=1)
                                    for _ in range(20)])
            r[key+"_lo"],r[key+"_hi"] = np.quantile(draws,[.025,.975])
        rows.append(r)
    table = pd.DataFrame(rows)
    table.to_csv(OUT/"budgets.csv",index=False)
    print(table.to_string(index=False))


if __name__=="__main__":
    budgets()
