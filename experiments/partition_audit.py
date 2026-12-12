"""Recompute secondary outcomes and explicitly exploratory checks from archived tables."""
import numpy as np
import pandas as pd

from experiments.partition_controls import inputs
from experiments.partition_evidence import OUT, METHODS, evaluate, locked, resolve, scores
from experiments.partition_proofs import verify
from experiments.partition_rank import replay, tensor
from experiments.settlement_rank import absolute
from src.basket_partition import assignment_bounds, objective


def assignments(data):
    """One fund recommendation per issuer per sponsor, including no-match cases."""
    rows = []
    for family, group in data.groupby("family"):
        available = group.groupby("ticker").held.sum()
        for method in METHODS:
            block = group.assign(score=group[method].round(10))
            first = block.sort_values(["score","fund"],ascending=[False,True]).drop_duplicates("ticker")
            if method+"_member" in first and not first[method+"_member"].all():
                raise ValueError("Group assignment is not the highest-scored choice")
            ties = block[block.score==block.groupby("ticker").score.transform("max")]
            bounds = ties.groupby("ticker").held.agg(["min","max","size"])
            rows.append(dict(family=family,method=method,slots=len(first),
                             available=available.gt(0).sum(),multiple=available.gt(1).sum(),
                             hits=first.held.sum(),tied=bounds["size"].gt(1).sum(),
                             low=bounds["min"].sum(),high=bounds["max"].sum()))
    return pd.DataFrame(rows)


def sensitivity(data):
    rows = []
    for fund, g in data.groupby("fund"):
        for extra in (0,1,5,10):
            chosen = g[g.gap>extra+1e-7]
            floor = (chosen.gap-extra)/chosen.margin
            n = len(chosen)
            row = dict(fund=fund,family=g.family.iloc[0],extra_bp=extra,positive=n,
                       top_ten=chosen.hit.sum(),held=chosen.held.sum(),mass_floor=floor.sum(),
                       above_report=(floor>chosen.net_pct.fillna(0)/100+1e-6).sum())
            for method in METHODS:
                matched = g[g[method+"_rank"]<=n]
                row[method+"_hits"] = matched.hit.sum()
                row[method+"_held"] = matched.held.sum()
            rows.append(row)
    return pd.DataFrame(rows)


def outside(data, resolved):
    """Exploratory. Each unmatched reported name competes for a slot."""
    missing = resolved[resolved.match=="unmatched"].copy()
    if missing.issuer.isna().any() or missing.issuer.eq("").any():
        raise ValueError("Missing issuer name")
    outside = missing.groupby(["fund","issuer"],as_index=False).usd.sum()
    combined = data.copy()
    extra = []
    for fund,g in data.groupby("fund"):
        competitors = outside.loc[outside.fund==fund,"usd"].to_numpy()
        covered = g.loc[g.held]
        values = covered.usd.to_numpy()[:,None]
        if (competitors==values).any():
            raise ValueError("Unresolved dollar tie")
        combined.loc[covered.index,"filed_rank"] += (competitors>values).sum(axis=1)
        new = combined.loc[g.index]
        extra.append(dict(fund=fund,unmatched_names=len(competitors),
                          largest_unmatched_usd=competitors.max() if len(competitors) else 0.,
                          largest_covered_usd=covered.usd.max(),
                          reachable_first=new.filed_rank.eq(1).sum(),
                          reachable_top_ten=new.filed_rank.le(10).sum()))
    combined["hit"] = combined.filed_rank.le(10)
    return scores(combined), pd.DataFrame(extra)


def windows(data, paths):
    """Exploratory stability of the raw Pearson denominator. No reranking of joint."""
    returns = paths.pct_change(fill_method=None).iloc[1:]
    rows = []
    for fund,group in data.groupby("fund"):
        g = group.sort_values("ticker")
        for lookback in (20,42,63,84,len(returns)):
            panel = returns.tail(lookback)
            r = absolute(panel[g.ticker].to_numpy(),panel[fund].to_numpy())
            ranks = pd.Series(r,index=g.index).round(10).rank(method="first",ascending=False)
            if lookback==84 and not ranks.eq(g.pearson_rank).all():
                raise ValueError("Pearson replication")
            rows.append(dict(fund=fund,family=g.family.iloc[0],days=lookback,
                             first=(g.filed_rank.eq(1)&ranks.eq(1)).sum(),
                             hits=(g.hit&ranks.le(10)).sum()))
    return pd.DataFrame(rows)


def diagnostics(data, paths, funds, issuers):
    """Explore what the frozen numerical bound alone can rule out."""
    names = funds.loc[funds.family=="Invesco","fund"].tolist()
    costs = tensor(paths,names,issuers.index.tolist())
    z = np.load(OUT/"witness.npy",allow_pickle=False)
    a = data[data.family=="Invesco"]
    def matrix(field):
        return a.pivot(index="fund",columns="ticker",values=field).loc[names,issuers.index].to_numpy()
    group = matrix("joint_member").argmax(0)
    upper = objective(costs,group)
    lower,allowed,max_changes = assignment_bounds(costs,z,group)
    rows = []
    for method in ("joint","soft_mode","pearson_group","sector_rule"):
        choice = matrix(method).argmax(0)
        rows.append(dict(method=method,cost=objective(costs,choice),
                         hits=matrix("held")[choice,np.arange(len(choice))].sum(),
                         changes=(choice!=group).sum(),lower=lower,upper=upper,
                         eliminated=(~allowed).sum(),forced=(allowed.sum(0)==1).sum(),
                         max_changes_at_upper=max_changes))
    return pd.DataFrame(rows)


def audit():
    replay()
    controls,certificates = verify()
    funds,stocks,frame = locked()
    pd.testing.assert_frame_equal(controls,frame[controls.columns],check_exact=True)
    data = evaluate()["audit"]
    paths,_,issuers = inputs()
    raw = pd.read_csv(OUT/"equities.csv.gz",float_precision="round_trip",keep_default_na=False)
    expanded,coverage = outside(data,resolve(raw,stocks))
    fields = ["fund","ticker","filed_rank","net_pct","pearson"]+[m+"_rank" for m in METHODS]
    return dict(assignments=assignments(data),sensitivity=sensitivity(data),
                certificates=certificates,near_zero=data.loc[data.hit&(data.pearson<.1),fields],
                leaders=data.loc[data.filed_rank==1,fields],outside_results=expanded,
                outside_coverage=coverage,windows=windows(data,paths),
                diagnostics=diagnostics(data,paths,funds,issuers))


if __name__=="__main__":
    tables = audit()
    for name, table in tables.items():
        table.to_csv(OUT/(name+".csv"),index=False,lineterminator="\n")
    print(tables["assignments"].pivot(index="method",columns="family",values="hits"))
    print(tables["sensitivity"].groupby("extra_bp")[
        ["positive","top_ten","held","above_report","joint_hits","pearson_hits","lad_hits"]].sum())
    print(tables["outside_results"].groupby("method")[["hits","first"]].sum())
    print(tables["outside_coverage"].sum(numeric_only=True))
    print(tables["windows"].groupby("days")[["hits","first"]].sum())
    print(tables["diagnostics"].to_string(index=False))
