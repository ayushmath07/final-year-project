"""Summarize held-out comparisons and pair primary filing URLs with full ranks."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"reports/research/large_network"


def summarize():
    first = pd.read_csv(OUT/"pair_results.csv")
    lock = json.loads((OUT/"selection.json").read_text())
    first = first[first.adjustment==lock["adjustment"]]
    second = pd.read_csv(OUT/"supplier_replication.csv")
    chosen = json.loads((OUT/"replication_selection.json").read_text())["method"]
    table = []
    for cohort, frame in [("index",first),("other_suppliers",second)]:
        test = frame[frame.phase=="test"]
        means = test.groupby(["customer","method"]).win.mean().unstack()
        means["selected_minus_correlation"] = means[lock["method"] if cohort=="index" else chosen]-means.correlation
        draws = np.random.default_rng(38).integers(len(means),size=(10000,len(means)))
        for method in means:
            ci = np.quantile(means[method].to_numpy()[draws].mean(axis=1),[.025,.975])
            table.append(dict(cohort=cohort,method=method,customers=len(means),
                              links=len(test[["customer","supplier"]].drop_duplicates()),
                              mean=means[method].mean(),low=ci[0],high=ci[1]))
    summary = pd.DataFrame(table)
    summary.to_csv(OUT/"heldout_summary.csv",index=False)
    print(summary.round(3).to_string(index=False))
    test = second[(second.phase=="test") & (second.method==chosen)]
    rankings = pd.read_csv(OUT/"replication_rankings.csv")
    evidence = test.merge(rankings,on=["customer","supplier"],validate="one_to_one").merge(
        pd.read_csv(ROOT/"data/real/edgar_edges.csv"),on=["customer","supplier"],validate="one_to_one")
    pairs = rankings.set_index(["customer","supplier"]).top_decile_frequency
    evidence["matched_mean_stability"] = [pairs.loc[[(r.customer,c) for c in r.controls.split("|")]].mean()
                                          for r in evidence.itertuples()]
    evidence["candidate_count"] = evidence.customer.map(rankings.groupby("customer").size())
    evidence.sort_values("rank").to_csv(OUT/"heldout_evidence.csv",index=False)
    print(evidence.sort_values("rank")[["supplier","customer","rank","candidate_count"]].head().to_string(index=False))
    print("stability means",evidence.groupby("customer")[["top_decile_frequency","matched_mean_stability"]].mean().mean().to_dict())


if __name__=="__main__":
    summarize()
