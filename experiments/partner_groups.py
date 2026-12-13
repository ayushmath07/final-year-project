"""Exploratory reconstruction after contracting historical name components."""
import numpy as np
import pandas as pd

from experiments.partner_rank import OUT, YEARS, locked, layout, comparisons, shortlist
from experiments.partner_evidence import _cutoff, BUDGETS
from experiments.partner_stress import name_groups
from src.bridge_pairs import bridge_counts, projected_counts


def contracts(base, components):
    # Only original buyer-role and vendor-role IDs can receive credit. Filter
    # outside the function before converting to frozen component labels.
    result = base.copy()
    for role in ("buyer","vendor"):
        result[role] = base[role].map(components)
        if result[role].isna().any():
            raise ValueError("Unknown historical party")
    return result[result.buyer!=result.vendor].copy()


def evaluate(year):
    base,_,buyers,vendors = locked(year)
    components = name_groups(base,buyers,vendors)
    merged = contracts(base,components)
    left,right,x,y,past,valid = layout(merged,year)
    rankings = []
    for method,values in comparisons(merged,year,left,right,x,y,past):
        predictions = shortlist(year,method,values,valid,left,right)
        rankings.append(predictions)
    # Endpoint groups are fixed. Bound the effect of letting intermediaries
    # switch reporting IDs midway through a path.
    b = {u:i for i,group in enumerate(left) for u in components.index[components==group]}
    v = {u:j for j,group in enumerate(right) for u in components.index[components==group]}
    observed = base.loc[merged.index]
    lower,paired = projected_counts(zip(observed.buyer,observed.vendor),b,v,valid)
    upper,full = bridge_counts(past)
    if (lower>upper).any() or (paired>full).any():
        raise ValueError("Projected path bounds reversed")
    scale = (past.sum(1)[:,None]*past.sum(0))**.25
    rankings.append(shortlist(year,"projected",scale*np.log1p(lower+paired),valid,left,right))
    future = pd.read_csv(OUT/f"flows_{year+1}_6.csv.gz",dtype={"buyer":str,"vendor":str,
                       "award":str,"sub":str,"internal_id":str})
    eligible = future[future.buyer.isin(buyers)&future.vendor.isin(vendors)].copy()
    eligible["buyer_id"] = eligible.buyer
    eligible["vendor_id"] = eligible.vendor
    mapped = contracts(eligible,components)
    mapped = mapped[mapped.buyer.isin(left)&mapped.vendor.isin(right)]
    mapped = mapped[valid[pd.Index(left).get_indexer(mapped.buyer),
                          pd.Index(right).get_indexer(mapped.vendor)]]
    events = (mapped.sort_values(["date","award","sub","internal_id"])
              .drop_duplicates(["buyer","vendor"]).set_index(["buyer","vendor"]))
    tables,details = [],[]
    found = np.zeros_like(valid)
    found[pd.Index(left).get_indexer(events.index.get_level_values(0)),
          pd.Index(right).get_indexer(events.index.get_level_values(1))] = True
    bounds = []
    for name,lo,hi in (("paths",lower,upper),("disjoint",paired,full)):
        for subset,mask in (("exact",lo>0),("switch_only",(lo==0)&(hi>0)),("none",hi==0)):
            region = valid&mask
            bounds.append(dict(year=year,kind=name,subset=subset,candidates=region.sum(),
                               hits=found[region].sum(),changed=(lo[region]!=hi[region]).sum()))
    for frame in rankings:
        joined = frame.join(events[["buyer_id","vendor_id","award","date","sub"]],
                            on=["buyer","vendor"],validate="m:1")
        joined["hit"] = joined.date.notna()
        details.append(joined.iloc[:500])
        for k in BUDGETS:
            part = joined.iloc[:k]
            good = part[part.hit]
            tables.append(dict(year=year,method=part.method.iloc[0],k=k,
                               buyers=len(left),vendors=len(right),
                               historical=int(past.sum()),candidates=int(valid.sum()),
                               eligible=len(events),hits=len(good),unique_buyers=good.buyer.nunique(),
                               unique_vendors=good.vendor.nunique(),**_cutoff(joined,k)))
    ids = components.rename("component").rename_axis("uei").reset_index().assign(year=year)
    return pd.DataFrame(tables),pd.concat(details),ids,pd.DataFrame(bounds)


def main():
    rows = [evaluate(year) for year in YEARS]
    aggregate,checks,ids,bounds = (pd.concat(part,ignore_index=True) for part in zip(*rows))
    bounds.to_csv(OUT/"group_bounds.csv",index=False,lineterminator="\n")
    aggregate.to_csv(OUT/"group_results.csv",index=False,lineterminator="\n")
    for name,table in (("group_checks",checks),("group_ids",ids)):
        table.to_csv(OUT/(name+".csv.gz"),index=False,lineterminator="\n",
                     compression={"method":"gzip","mtime":0})
    print(aggregate.pivot_table(index="method",columns="k",values="hits",aggfunc="sum"))
    print(aggregate[aggregate.method.eq("bridge")].to_string(index=False))


if __name__=="__main__":
    main()
