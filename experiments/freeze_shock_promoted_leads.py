"""Freeze an equal-budget public-record audit where two ranking methods disagree."""
import json

import pandas as pd

from experiments.incremental_shock_response import SELECTION, archive_2026, method_scores
from experiments.large_network import DATA, OUT


def previous_pairs():
    pairs = set()
    for path, columns in (
        (DATA / "edgar_edges.csv", ("customer", "supplier")),
        (DATA / "nvidia_h100_network.csv", ("source", "target")),
        (OUT / "discovery_shortlist.csv", ("customer", "supplier")),
        (OUT / "chronological_stability_shortlist.csv", ("customer", "supplier")),
    ):
        frame = pd.read_csv(path, usecols=list(columns))
        pairs.update(frozenset(pair) for pair in frame[list(columns)].itertuples(index=False, name=None))
    return pairs


def main():
    weight = json.loads(SELECTION.read_text(encoding="utf-8"))["weight"]
    panel, evidence, eligible = archive_2026()
    excluded = previous_pairs()
    matches = []
    coverage = []
    for origin, end in evidence[["customer", "end"]].drop_duplicates().itertuples(index=False, name=None):
        sample = panel.loc[:end]
        names = eligible(sample)
        scores = method_scores(sample.loc[:, names], origin, [weight])
        ranks = scores[["correlation", f"tail_blend_{weight:.2f}"]].rank(ascending=False)
        ranks.columns = ["correlation_rank", "tail_blend_rank"]
        ranks = ranks.rename_axis("candidate").reset_index()
        available = ranks[~ranks.candidate.map(lambda candidate: frozenset((origin, candidate)) in excluded)]
        promoted = available[available.correlation_rank.gt(25) & available.tail_blend_rank.le(25)]
        correlation = available[available.correlation_rank.le(25) & available.tail_blend_rank.gt(25)]
        coverage.append(dict(origin=origin, end=end, candidates=len(ranks),
                             promoted=len(promoted), correlation_only=len(correlation)))
        for row in promoted.itertuples(index=False):
            possible = correlation.assign(distance=(correlation.correlation_rank - row.tail_blend_rank).abs())
            nearest = possible.sort_values(["distance", "correlation_rank", "candidate"]).head(1)
            for control in nearest.itertuples(index=False):
                matches.append(dict(origin=origin, start=sample.index[0].date(), end=end,
                                    candidates=len(ranks), promoted=row.candidate, correlation_only=control.candidate,
                                    promoted_rank=row.tail_blend_rank, promoted_corr_rank=row.correlation_rank,
                                    correlation_rank=control.correlation_rank, correlation_blend_rank=control.tail_blend_rank,
                                    gain=row.correlation_rank - row.tail_blend_rank))

    rows = pd.DataFrame(matches)
    if rows.empty:
        raise ValueError("the two models had no eligible ranking disagreements")
    frozen = rows.sort_values(["gain", "promoted_rank", "origin", "promoted", "end"],
                              ascending=[False, True, True, True, True]).drop_duplicates("origin").head(4)
    if len(frozen) < 4:
        raise ValueError("fewer than four distinct customers have eligible matched candidates")
    frozen.to_csv(OUT / "shock_promoted_shortlist.csv", index=False)
    pd.DataFrame(coverage).sort_values(["origin", "end"]).to_csv(OUT / "shock_promoted_coverage.csv", index=False)
    print(frozen.to_string(index=False))


if __name__ == "__main__":
    main()
