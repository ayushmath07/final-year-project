"""Compute equal-budget hit counts and link them to source records."""
import pandas as pd
import numpy as np
from experiments.contract_flows import read, OUT

KEYS = ["buyer","vendor"]


def summarize(year):
    future = read(f"flows_{year+1}_6")
    mask = read(f"flows_{year}_12")
    evidence = future.sort_values(["date","award","sub"]).drop_duplicates(KEYS)
    evidence["url"] = "https://www.usaspending.gov/award/" + evidence.award
    f = read(f"evaluation_{year}")
    selected = f[f["rank"]<=100].copy()
    cases = selected.merge(evidence,on=KEYS,how="left",validate="m:1")
    assert cases.date.notna().equals(cases.hit)
    cases["year"] = year
    print(year,len(mask),len(future),mask.buyer.nunique(),mask.vendor.nunique(),
          len(set(mask.buyer)&set(mask.vendor)))
    supp = read(f"support_{year}").merge(evidence[KEYS+["date"]],on=KEYS,how="left",validate="m:1")
    print(supp.groupby(["method","days"]).date.count().unstack())
    supp["year"] = year
    return cases, supp.groupby(["year","method","days"]).date.count().rename("hits").reset_index()


def report(years):
    cases, support = zip(*(summarize(year) for year in years))
    df = pd.concat(cases,ignore_index=True)
    print(df.groupby(["year","method"])[["past","hit","other_award","unseen"]].sum())
    print(pd.concat(support).groupby(["method","days"]).hits.sum().unstack())
    hits = df[df.hit]
    for m,g in hits.groupby("method"):
        print(m,len(g),len(g.drop_duplicates(KEYS)),g.buyer.nunique(),g.vendor.nunique(),
              g.buyer.value_counts().max())
    hits.to_csv(OUT/"evidence.csv",index=False)
    pd.concat(support).to_csv(OUT/"support.csv",index=False)
    contrasts = []
    for group in ("buyer","vendor"):
        counts = df.groupby([group,"method"]).hit.sum().unstack(fill_value=0)
        delta = (counts["repeat"]-10*counts.pearson).to_numpy()
        rng = np.random.default_rng(106)
        means = rng.choice(delta,(10000,len(delta))).sum(axis=1)
        low,high = np.quantile(means,[.025,.975])
        print(group, delta.sum(),low,high,delta.sum()-delta.max())
        contrasts.append(dict(group=group,observed=delta.sum(),low=low,high=high,
                              min_delete=delta.sum()-delta.max()))
    pd.DataFrame(contrasts).to_csv(OUT/"contrast.csv",index=False)


if __name__ == "__main__":
    report([2023,2025])
