"""Does disclosed revenue exposure track a frozen screen's held-out performance?"""
from itertools import combinations

import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT


def cohorts():
    index = pd.read_csv(OUT/"pair_results.csv")
    suppliers = pd.read_csv(OUT/"supplier_replication.csv")
    later = pd.read_csv(OUT/"overnight_fy2026.csv")
    return [
        ("index_2025", index[(index.phase=="test") & (index.adjustment=="market")],
         "shock_2_1_10", "shock_2_1_10", 2025),
        ("supplier_2025",suppliers[suppliers.phase=="test"],"blend_0.1","lag",2025),
        ("overnight_2026",later,"blend","event",2026),
    ]


def within_supplier(frame):
    """Equal weight per supplier and half credit for tied screening outcomes."""
    rows = []
    for supplier, group in frame.groupby("supplier"):
        votes = []
        for a,b in combinations(group.sort_values("share").itertuples(),2):
            if np.isclose(a.share,b.share):
                continue
            diff = np.array([getattr(b,k)-getattr(a,k) for k in ("screen","correlation","event")])
            votes.append(np.where(np.isclose(diff,0),.5,.5+.5*np.sign(diff)))
        if votes:
            rows.append([supplier,len(votes),*np.mean(votes,axis=0)])
    return pd.DataFrame(rows,columns=["supplier","comparisons","screen","correlation","event"])


def main():
    labels = pd.read_csv(DATA/"edgar_edges.csv")
    labels = labels[labels.basis.isin(["revenue","sales"]) &
                    (labels.reported_by==labels.supplier) & labels.share.between(0,1)]
    records, paired = [], []
    for name, data, screen, event, year in cohorts():
        scores = data.pivot(index=["supplier","customer"],columns="method",values="win")
        rows = scores[["correlation"]].assign(screen=scores[screen],event=scores[event]).reset_index()
        rows = rows.merge(labels[labels.fiscal_year==year],validate="one_to_one",on=["supplier","customer"])
        rows["cohort"] = name
        rows["exposure_group"] = np.where(rows.share>=.25,"at_least_25pct","below_25pct")
        rows["event_minus_correlation"] = rows.event-rows.correlation
        records.append(rows)
        paired.append(within_supplier(rows).assign(cohort=name))
    frame = pd.concat(records,ignore_index=True)
    pairs = pd.concat(paired,ignore_index=True)
    frame.to_csv(OUT/"revenue_exposure_links.csv",index=False)
    pairs.to_csv(OUT/"revenue_exposure_pairs.csv",index=False)
    summary = frame.groupby(["cohort","exposure_group"]).agg(
        links=("screen","size"),suppliers=("supplier","nunique"),
        screen=("screen","mean"),correlation=("correlation","mean"),event=("event","mean"))
    print(summary.round(3))
    print(pairs.groupby("cohort").agg(suppliers=("supplier","size"),pairs=("comparisons","sum"),
                                      screen=("screen","mean"),correlation=("correlation","mean"),
                                      event=("event","mean")).round(3))
    rng = np.random.default_rng(2026)
    for name, group in pairs.groupby("cohort"):
        draws = rng.choice(group.screen.to_numpy(),(10000,len(group))).mean(axis=1)
        print(name,"supplier-bootstrap screen interval",np.quantile(draws,[.025,.975]))


if __name__=="__main__":
    main()
