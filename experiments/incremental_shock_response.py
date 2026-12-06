"""Compare nonlinear tail response with ordinary co-movement on filing-labeled links."""
import argparse
import json

import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT
from experiments.overnight_links import inputs as overnight_inputs
from experiments.supplier_replication import chart_panel
from src.link_screen import profiles


WEIGHTS = (0.0, .10, .25, .50)
SELECTION = OUT / "incremental_shock_selection.json"


def tail_scores(sample, origin, lag):
    """Compute shrunk partial correlations after removing the linear origin terms."""
    earlier = sample[origin].shift(lag)
    current = sample[origin]
    excess = np.sign(earlier) * (earlier.abs() - 2).clip(lower=0)
    controls = [np.ones(len(sample)), earlier]
    if lag:
        controls.append(current)
    design = np.column_stack(controls)
    available = np.isfinite(design).all(axis=1)
    scores = {}
    for ticker, response in sample.drop(columns=origin).items():
        valid = available & response.notna().to_numpy()
        h = excess.to_numpy()[valid]
        events = np.count_nonzero(h)
        scores[ticker] = 0.0
        if events < 3:
            continue
        x = design[valid]
        values = np.column_stack([h, response.to_numpy()[valid]])
        residuals = values - x @ np.linalg.lstsq(x, values, rcond=None)[0]
        norms = np.linalg.norm(residuals, axis=0)
        if min(norms) > 1e-10:
            corr = abs(residuals[:, 0] @ residuals[:, 1]) / norms.prod()
            scores[ticker] = corr * events / (events + 5)
    return pd.Series(scores)


def method_scores(sample, origin, weights):
    sample = sample.clip(-8, 8)
    component = profiles(sample, origin).drop(index=origin, columns="placebo")
    component = component.dropna()
    ordered = component.rank(pct=True)
    inputs = sample.loc[:, [origin, *ordered.index]]
    tail_rank = pd.concat([tail_scores(inputs, origin, lag).rank(pct=True) for lag in (0, 1)], axis=1)
    scores = pd.DataFrame({
        "correlation": component["corr"],
        "linear_lag": inputs.drop(columns=origin).corrwith(inputs[origin].shift(1)).abs(),
        "existing_blend": .90 * ordered["corr"] + .05 * (ordered["instant"] + ordered["lag"]),
        "incremental_tail": tail_rank.mean(axis=1),
    })
    for weight in weights:
        scores[f"tail_blend_{weight:.2f}"] = (1 - weight) * ordered["corr"] + weight * scores.incremental_tail
    return scores


def link_results(panel, evidence, cohort, weights, eligible):
    results = []
    for (origin, end), group in evidence.groupby(["customer", "end"]):
        sample = panel.loc[:end]
        names = eligible(sample)
        scores = method_scores(sample.loc[:, sorted(set(names) | {origin})], origin, weights)
        ranks = scores.rank(ascending=False)
        for edge in group.itertuples(index=False):
            comparisons = edge.controls.split("|")
            compared = scores.loc[comparisons]
            supplier = scores.loc[edge.supplier]
            if supplier.isna().any() or compared.isna().any().any():
                raise ValueError(f"missing scores for {origin}, {edge.supplier}, {end}")
            wins = compared.lt(supplier).mean() + 0.5 * compared.eq(supplier).mean()
            for method, win in wins.items():
                results.append(dict(cohort=cohort, customer=origin, supplier=edge.supplier, end=end,
                                    method=method, win=win, rank=ranks.at[edge.supplier, method],
                                    candidates=len(scores), shocks=int(sample[origin].abs().ge(2).sum()),
                                    controls=edge.controls))
    return pd.DataFrame(results)


def archive_2025(development):
    chart, _, index = chart_panel()
    edges = pd.read_csv(DATA / "edgar_edges.csv")
    suppliers = set(edges.supplier) - index
    archive = pd.read_csv(OUT / "supplier_replication.csv")
    phase = "development" if development else "test"
    start, end = ("2025-01-01", "2025-06-30") if development else ("2025-07-01", "2025-12-31")
    evidence = archive.loc[archive.phase.eq(phase) & archive.method.eq("correlation")].copy()
    evidence["end"] = end

    def eligible(sample):
        return set(sample.columns[sample.count() >= len(sample) * .90]) & suppliers

    return chart.loc[start:end], evidence, eligible


def archive_2026():
    _, daily, gap, session = overnight_inputs()
    archive = pd.read_csv(OUT / "overnight_fy2026.csv")
    evidence = archive.loc[archive.method.eq("correlation")]

    def eligible(sample):
        return daily.columns[(sample.count() >= .90 * len(sample))
                             & (gap.reindex(sample.index).count() >= .90 * len(sample))
                             & (session.reindex(sample.index).count() >= .90 * len(sample))]

    return daily, evidence, eligible


def paired_summary(records):
    report = []
    for cohort, group in records.groupby("cohort"):
        means = group.groupby(["customer", "method"]).win.mean().unstack()
        draws = np.random.default_rng(726).integers(len(means), size=(10000, len(means)))
        correlation = means["correlation"].to_numpy()
        for method in means:
            values = means[method].to_numpy()
            differences = values - correlation
            low, high = np.quantile(differences[draws].mean(axis=1), [.025, .975])
            method_rows = group.loc[group.method.eq(method)]
            report.append(dict(cohort=cohort, method=method, customers=len(means), links=len(method_rows),
                               mean_win=values.mean(), gain=differences.mean(), gain_lower=low, gain_upper=high,
                               top_10=int(method_rows["rank"].le(10).sum())))
    return pd.DataFrame(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true", help="select and write weight using H1 2025")
    args = parser.parse_args()
    if args.development:
        panel, evidence, eligible = archive_2025(True)
        records = link_results(panel, evidence, "2025 H1", WEIGHTS, eligible)
        stats = paired_summary(records)
        trial = stats.loc[stats.method.str.startswith("tail_blend_")]
        chosen = trial.sort_values(["mean_win", "method"], ascending=[False, True]).iloc[0].method
        SELECTION.write_text(json.dumps({"weight": float(chosen.rsplit("_", 1)[1])}) + "\n", encoding="utf-8")
        stats.to_csv(OUT / "incremental_shock_development.csv", index=False)
        print(stats.to_string(index=False))
        print("Selected:", chosen)
        return

    weight = json.loads(SELECTION.read_text(encoding="utf-8"))["weight"]
    if weight not in WEIGHTS:
        raise ValueError("invalid frozen weight")
    blocks = []
    for cohort, archive in (("2025 H2", archive_2025(False)), ("FY2026", archive_2026())):
        panel, evidence, eligible = archive
        blocks.append(link_results(panel, evidence, cohort, sorted({weight, .10}), eligible))
    records = pd.concat(blocks, ignore_index=True)
    stats = paired_summary(records)
    records.to_csv(OUT / "incremental_shock_test_links.csv", index=False)
    stats.to_csv(OUT / "incremental_shock_test_summary.csv", index=False)
    print(stats.to_string(index=False))


if __name__ == "__main__":
    main()
