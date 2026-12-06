"""Evaluate rankings that persist across adjacent, disjoint observation blocks."""
import pandas as pd

from experiments.large_network import DATA, OUT
from experiments.overnight_links import inputs as overnight_inputs
from experiments.supplier_replication import chart_panel
from src.link_screen import rank_candidates


def ranks_across_blocks(sample, customer, candidates):
    midpoint = len(sample) // 2
    first, second = sample.iloc[:midpoint], sample.iloc[midpoint:]
    names = sample.columns[(first.count() >= .90 * len(first)) & (second.count() >= .90 * len(second))]
    if customer not in names:
        raise ValueError(f"missing origin coverage for {customer}")
    pool = names.intersection(candidates).union([customer]).sort_values()
    columns = {}
    for name, block in (("full", sample), ("first", first), ("second", second)):
        scored = rank_candidates(block[pool], customer)
        columns[f"blend_{name}"] = scored["rank"]
        columns[f"corr_{name}"] = scored["corr"].rank(ascending=False)
    ranks = pd.DataFrame(columns).dropna().sort_index()
    if len(ranks) != len(pool) - 1:
        raise ValueError(f"incomplete comparable scores for {customer}")
    for method in ("blend", "corr"):
        ranks[f"{method}_worst"] = ranks[[f"{method}_first", f"{method}_second"]].max(axis=1)
    return ranks


def evaluate(cohort, panel, roster, edges):
    rows = []
    discoveries = []
    for (customer, end), group in edges.groupby(["customer", "end"]):
        sample = panel.loc[:end]
        if cohort == "FY2026":
            daily, gap, session = sample, roster[0].loc[:end], roster[1].loc[:end]
            candidates = daily.columns[(daily.count() >= .90 * len(daily))
                                       & (gap.count() >= .90 * len(gap))
                                       & (session.count() >= .90 * len(session))]
        else:
            candidates = roster
        ranks = ranks_across_blocks(sample, customer, candidates)
        labels = pd.Index(group.supplier.unique())
        ranks["documented"] = ranks.index.isin(labels)
        for method in ("blend", "corr"):
            full = ranks[f"{method}_full"]
            worst = ranks[f"{method}_worst"]
            agreement = worst[worst.le(10)].index
            matched = full.nsmallest(len(agreement)).index
            for rule, choices in (
                ("full_top_10", full.nsmallest(10).index),
                ("stable_top_10", worst.nsmallest(10).index),
                ("both_top_10", agreement),
                ("full_matched_to_agreement", matched),
            ):
                selected = ranks.loc[choices]
                rows.append(dict(cohort=cohort, customer=customer, end=end, days=len(sample),
                                 method=method, rule=rule, candidates=len(ranks), labels=len(labels),
                                 covered_labels=int(ranks.documented.sum()), leads=len(selected),
                                 documented_hits=int(selected.documented.sum())))
        if cohort == "FY2026":
            leads = ranks.loc[ranks.blend_worst.le(10)].rename_axis("supplier").reset_index()
            discoveries.append(leads.assign(customer=customer, start=sample.index[0].date(), end=end,
                                            candidates=len(ranks)))
    all_leads = pd.concat(discoveries, ignore_index=True) if discoveries else pd.DataFrame()
    return pd.DataFrame(rows), all_leads


def main():
    edge_file = pd.read_csv(DATA / "edgar_edges.csv")
    chart, _, index = chart_panel()
    non_index = sorted((set(edge_file.supplier) & set(chart.columns)) - index)
    archive_25 = pd.read_csv(OUT / "supplier_replication.csv")
    edges_25 = archive_25.loc[archive_25.phase.eq("test"), ["customer", "supplier"]].drop_duplicates()
    metrics_25, _ = evaluate("2025 H2", chart.loc["2025-07":], non_index, edges_25.assign(end="2025-12-31"))
    _, daily, gap, session = overnight_inputs()
    edges_26 = pd.read_csv(OUT / "overnight_fy2026.csv", usecols=["customer", "supplier", "end"]).drop_duplicates()
    metrics_26, leads = evaluate("FY2026", daily, (gap, session), edges_26)

    exclusion = {frozenset(pair) for pair in edge_file[["customer", "supplier"]].itertuples(index=False, name=None)}
    nvidia = pd.read_csv(DATA / "nvidia_h100_network.csv")
    exclusion.update(frozenset(pair) for pair in nvidia[["source", "target"]].itertuples(index=False, name=None))
    prior = pd.read_csv(OUT / "discovery_shortlist.csv")
    exclusion.update(frozenset(pair) for pair in prior[["customer", "supplier"]].itertuples(index=False, name=None))
    unknown = [frozenset((row.customer, row.supplier)) not in exclusion for row in leads.itertuples(index=False)]
    preferred = leads.loc[unknown].sort_values(["blend_worst", "blend_full", "customer", "supplier", "end"])
    shortlist = preferred.drop_duplicates("customer").head(4)
    protocol_columns = ["customer", "supplier", "start", "end", "blend_full", "blend_first", "blend_second"]
    shortlist[protocol_columns].to_csv(OUT / "chronological_stability_shortlist.csv", index=False)

    metrics = pd.concat([metrics_25, metrics_26], ignore_index=True)
    totals = metrics.groupby(["cohort", "method", "rule"])[
        ["labels", "covered_labels", "leads", "documented_hits"]
    ].sum()
    totals["recall"] = totals.documented_hits / totals.labels
    totals["observed_yield"] = totals.documented_hits / totals.leads
    totals.to_csv(OUT / "chronological_stability_summary.csv")
    metrics.to_csv(OUT / "chronological_stability_windows.csv", index=False)
    print(totals.to_string())
    comparison = ["candidates", "corr_full", "corr_first", "corr_second"]
    print(shortlist[[*protocol_columns, *comparison]].to_string(index=False))


if __name__ == "__main__":
    main()
