"""Exploratory stress tests of eligibility, spelling aliases and direct activity."""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.stats import hypergeom

from experiments.partner_rank import OUT, YEARS, comparisons, layout, locked, shortlist
from experiments.partner_evidence import _evidence, _cutoff, BUDGETS
from experiments.flow_rank import pearson


def name_groups(base,buyers,vendors):
    """Join matching names transitively across both roles using historical data alone.

    Exact name collisions can merge distinct firms. Conservative sensitivity only.
    """
    from scipy.sparse.csgraph import connected_components
    all_ids = pd.Index(np.union1d(buyers,vendors))
    labels = pd.concat([base.pname,base.sname],ignore_index=True)
    labels = labels.fillna("").str.upper().str.replace(r"[^A-Z0-9]","",regex=True)
    ids = pd.concat([base.buyer,base.vendor],ignore_index=True)
    observed = labels.ne("")
    code,unique = pd.factorize(labels[observed])
    i = all_ids.get_indexer(ids[observed])
    n = len(all_ids)+len(unique)
    graph = csr_matrix((np.ones(len(i)),(i,code+len(all_ids))),shape=(n,n))
    _,group = connected_components(graph,directed=False)
    return pd.Series(group[:len(all_ids)],index=all_ids)


def linked_id_exclusions(base,buyers,vendors):
    group = name_groups(base,buyers,vendors)
    old = pd.MultiIndex.from_arrays([base.buyer.map(group),base.vendor.map(group)]).unique()
    size = int(group.max())+1
    joined = np.eye(size,dtype=bool)
    joined[old.get_level_values(0),old.get_level_values(1)] = True
    return joined[np.ix_(group.loc[buyers].to_numpy(),group.loc[vendors].to_numpy())]


def aliases(base,buyers,vendors):
    """An endpoint already has an alternative registered ID with the same name."""
    mask = np.zeros((len(buyers),len(vendors)),dtype=bool)
    for col,name in (("buyer","pname"),("vendor","sname")):
        f = base[["buyer","vendor",name]].copy()
        f[name] = f[name].fillna("").str.upper().str.split().str.join(" ")
        f = f[f[name]!=""].drop_duplicates()
        other = "buyer" if col=="vendor" else "vendor"
        rows = f[[col,name]].drop_duplicates().merge(f[[other,name]].drop_duplicates(),on=name)
        mask[pd.Index(buyers).get_indexer(rows.buyer),
             pd.Index(vendors).get_indexer(rows.vendor)] = True
    return mask


def stress(year):
    base,frame,_,_ = locked(year)
    buyers,vendors,x,y,past,valid = layout(base,year)
    alias = aliases(base,buyers,vendors)
    linked = linked_id_exclusions(base,buyers,vendors)
    if not linked[alias|past].all():
        raise ValueError("Exact matches missing from the transitive audit")
    shared = (csr_matrix(x>0,dtype=np.int32)@csr_matrix(y>0,dtype=np.int32).T).toarray()
    days = np.minimum((x>0).sum(1)[:,None],(y>0).sum(1))
    masks = dict(original=valid,no_alias=valid&~alias,
                 two_days=valid&(days>=2),five_days=valid&(days>=5),
                 no_common_day=valid&(shared==0),no_linked=valid&~linked,
                 disjoint_clean=valid&(shared==0)&~linked)
    records = []
    for method,value in comparisons(base,year,buyers,vendors,x,y,past):
        for regime,mask in masks.items():
            # These two rules are identically zero in this restricted universe.
            if regime in {"no_common_day","disjoint_clean"} and method in {"repeat","shared"}:
                continue
            ranked = shortlist(year,method,value,mask,buyers,vendors)
            if regime=="original":
                pd.testing.assert_frame_equal(ranked,frame[frame.method.eq(method)]
                                               .reset_index(drop=True),check_exact=True)
            records.append(ranked.assign(regime=regime))
    # Create the full lists before looking up any positives.
    future = pd.read_csv(OUT/f"flows_{year+1}_6.csv.gz",dtype={"buyer":str,"vendor":str})
    _,_,evidence = _evidence(year,base,future,buyers,vendors)
    good = np.zeros_like(past)
    good[pd.Index(buyers).get_indexer(evidence.index.get_level_values(0)),
         pd.Index(vendors).get_indexer(evidence.index.get_level_values(1))] = True
    totals = {key:int(good[mask].sum()) for key,mask in masks.items()}
    raw = pearson(x,y)
    rows,details = [],[]
    for g in records:
        method,regime = g.method.iloc[0],g.regime.iloc[0]
        i,j = pd.Index(buyers).get_indexer(g.buyer),pd.Index(vendors).get_indexer(g.vendor)
        g["hit"] = good[i,j]
        g["shared"] = shared[i,j]
        g["alias"] = alias[i,j]
        g["linked"] = linked[i,j]
        g["absolute_pearson"] = raw[i,j]
        if method=="bridge":
            details.append(g[g["rank"]<=500].join(evidence[["date","award","sub"]],
                                                   on=["buyer","vendor"],validate="m:1"))
        for k in BUDGETS:
            top = g.iloc[:k]
            h = top[top.hit]
            rows.append(dict(year=year,method=method,regime=regime,k=k,
                             candidates=g.candidates.iloc[0],eligible=totals[regime],
                             hits=len(h),low_r=h.absolute_pearson.lt(.1).sum(),
                             disjoint_days=h.shared.eq(0).sum(),alias_hits=h.alias.sum(),
                             linked_hits=h.linked.sum(),
                             **_cutoff(g,k)))
    return pd.DataFrame(rows),pd.concat(details)


def tie_law(stress_table):
    """Only uncertainty from randomized Pearson cutoff ties, conditional on the lists."""
    base = stress_table[(stress_table.method=="pearson") & (stress_table.regime=="original")]
    rows = []
    for k,block in base.groupby("k"):
        dist = np.array([1.])
        for r in block.itertuples():
            fixed = int(round(r.tie_mean-r.tie_slots*r.tie_hits/r.tie_size))
            x = np.arange(min(r.tie_slots,r.tie_hits)+1)
            p = hypergeom.pmf(x,r.tie_size,r.tie_hits,r.tie_slots)
            dist = np.convolve(dist,np.pad(p,(fixed,0)))
        if not np.isclose(dist.sum(),1):
            raise ValueError("Invalid tie distribution")
        hits = stress_table[(stress_table.method=="bridge") &
                            (stress_table.regime=="original") & (stress_table.k==k)].hits.sum()
        rows.append(dict(k=k,bridge=hits,pearson=block.hits.sum(),mean=np.arange(len(dist))@dist,
                         prob_zero=dist[0],q975=np.searchsorted(dist.cumsum(),.975),
                         prob_above_tenth=dist[int(hits//10)+1:].sum()))
    return pd.DataFrame(rows)


def main():
    tables = [stress(year) for year in YEARS]
    results,details = (pd.concat(t,ignore_index=True) for t in zip(*tables))
    original = results[results.regime=="original"]
    keys = ["year","method","k"]
    reference = pd.read_csv(OUT/"results.csv")
    if not original.set_index(keys).hits.sort_index().equals(reference.set_index(keys).hits.sort_index()):
        raise ValueError("Original counts differ")
    for fn,t in (("stress",results),("reviewed",details),("tie_law",tie_law(results))):
        t.to_csv(OUT/(fn+".csv"),index=False,lineterminator="\n")
    print(results[results.k==100].pivot_table(index="method",columns="regime",
                                              values="hits",aggfunc="sum").to_string())
    print(tie_law(results).to_string(index=False))


if __name__=="__main__":
    main()
