"""Summarize the frozen correlation review; no method selection or new scoring."""
import json

import numpy as np
import pandas as pd

from experiments.correlation_review import DEST, fast_correlation, ordinal, split_blocks
from experiments.large_network import DATA, OUT


def main():
    summary = pd.read_csv(DEST/"test_summary.csv")
    summary.to_csv(DEST/"compact_results.csv",index=False,columns=[
        "cohort","method","customers","lists","labels","covered_labels","hits",
        "reviews","audited_hits","delta_hits_vs_B","delta_hits_vs_B_lo","delta_hits_vs_B_hi"])
    stability = pd.read_csv(DEST/"test_stability.csv")
    metrics = ["top10_overlap","jaccard","spearman","median_percentile_move",
               "documented_median_percentile_move"]
    # Customers, rather than overlapping end-date windows, get equal weight.
    means = stability.groupby(["cohort","method","customer"])[metrics].mean()
    means.groupby(["cohort","method"]).mean().to_csv(DEST/"stability_summary.csv")
    timing = pd.read_csv(DEST/"test_timing.csv")
    fields = ["candidates","gate_candidates","correlation_B_seconds","gate50_B_seconds",
              "vectorized_correlation_B_seconds","vectorized_gate50_B_seconds",
              "corr_A_selected","corr_B_selected","corr_A_universe","corr_B_universe",
              "shocks_A","shocks_B"]
    timing.groupby("cohort")[fields].median().to_csv(DEST/"efficiency_summary.csv")
    null = pd.read_csv(DEST/"selection_null.csv")
    null_summary = {key:float(null[key].mean()) for key in null.columns if key != "trial"}
    null_summary["excess_A"] = float((null.selected_A-null.universe_A).mean())
    null_summary["excess_B"] = float((null.selected_B-null.universe_B).mean())
    (DEST/"null_summary.json").write_text(json.dumps(null_summary,indent=2)+"\n")

    # Post-protocol diagnostic: same scores, different roster, no re-estimation.
    scores = pd.read_csv(DEST/"test_ranks.csv.gz")
    edges = pd.read_csv(DATA/"edgar_edges.csv")
    index = set(pd.read_csv(OUT/"universe.csv").ticker)
    narrow = set(edges.supplier)-index
    rows = []
    for (cohort,customer,end), data in scores.groupby(["cohort","customer","end"]):
        if cohort != "2025 H2":
            continue
        values = data.set_index("candidate")
        restricted = values.loc[values.index.intersection(narrow)]
        for name,frame in (("full_panel",values),("supplier_only",restricted)):
            ranks = ordinal(frame.correlation_F)
            top = ranks.index[ranks.le(10)]
            rows.append(dict(cohort=cohort,customer=customer,end=end,roster=name,
                             candidates=len(frame),covered_labels=int(frame.documented.sum()),
                             hits=int(frame.loc[top,"documented"].sum())))
    pd.DataFrame(rows).to_csv(DEST/"roster_effect.csv",index=False)
    panels = {year:pd.read_parquet(DEST/f"prepared_{year}.parquet") for year in (2025,2026)}
    errors, differences, conditional = [], [], []
    for (cohort,customer,end), data in scores.groupby(["cohort","customer","end"]):
        year = 2025 if cohort == "2025 H2" else 2026
        start = "2025-07-01" if year == 2025 else "2026-01-01"
        _, b = split_blocks(panels[year].loc[start:end])
        values = data.set_index("candidate")
        fast = fast_correlation(b[sorted([customer,*values.index])],customer)
        errors.append(float((fast-values.correlation_B).abs().max()))
        top_fast = set(ordinal(fast).index[ordinal(fast).le(10)])
        top_old = set(values.index[values.rank_correlation_B.le(10)])
        differences.append(len(top_fast ^ top_old))
        top_a = set(values.index[values.rank_gate50_corr_A.le(10)])
        top_b = set(values.index[values.rank_gate50_corr_B.le(10)])
        conditional.append(dict(cohort=cohort,customer=customer,end=end,
                                top10_overlap=len(top_a & top_b)/10,
                                interpretation="A shortlist held fixed; smaller comparison universe"))
    check = {"lists":len(errors),"maximum_absolute_error":max(errors),
             "lists_with_different_top10":sum(x>0 for x in differences)}
    assert max(errors) < 1e-12 and not any(differences), check
    (DEST/"vectorization_check.json").write_text(json.dumps(check,indent=2)+"\n")
    pd.DataFrame(conditional).to_csv(DEST/"gate_conditional_stability.csv",index=False)
    print(summary[["cohort","method","hits","audited_hits","reviews"]].to_string(index=False))
    print("\nStability\n",means.groupby(["cohort","method"]).mean().to_string())
    print("\nTiming\n",timing.groupby("cohort")[fields].median().to_string())
    print("\nRoster diagnostic\n",pd.DataFrame(rows).groupby("roster")[["candidates","covered_labels","hits"]].agg({"candidates":["min","max"],"covered_labels":"sum","hits":"sum"}))
    sizes = {str(year):(DEST/f"prepared_{year}.parquet").stat().st_size for year in (2025,2026)}
    sizes["source_price_bytes"] = 236903090
    sizes["prepared_bytes"] = sum(sizes[str(year)] for year in (2025,2026))
    sizes["reduction"] = 1-sizes["prepared_bytes"]/sizes["source_price_bytes"]
    (DEST/"input_size_summary.json").write_text(json.dumps(sizes,indent=2)+"\n")


if __name__ == "__main__":
    main()
