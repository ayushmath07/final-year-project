import numpy as np
import pandas as pd

from experiments.fuel_signature_evidence import frozen, labels
from experiments.fuel_signatures import (
    DEST, METHODS, assay_scores, eligible, marginal_loss, pearson, tables,
)


def test_loss_competition_and_exchangeable_ceiling():
    scores = marginal_loss(np.array([[1., 0., 0.], [1., 1., 1.], [0., 0., 0.]]))
    assert scores[0, 0] > scores[1, 0]
    assert np.allclose(scores[1], np.log(3.05/2.05))
    assert np.all(scores[1] < np.log(3/2))
    assert np.all(scores[2] == 0)


def test_independent_source_fold_and_common_panel():
    boilers, assays, demand, supply, _ = tables(2025)
    assert boilers.year.max() == assays.year.max() == demand.index[-1].year == supply.index[-1].year == 2024
    ranks = frozen(2025)
    for fold in range(5):
        b, d = eligible(boilers[boilers.plant % 5 == fold], "plant", demand, 2025)
        a, s = eligible(assays[assays.plant % 5 != fold], "mine", supply, 2025)
        assert set(a.plant).isdisjoint(set(d.columns))
        count = d.notna().astype(int).T @ s.notna().astype(int)
        valid = np.isfinite(pearson(d.to_numpy(), s.to_numpy())) & (count.to_numpy() >= 8)
        i, j = np.where(valid & (valid.sum(1)[:, None] >= 10))
        expected = set(zip(d.columns[i], s.columns[j]))
        selected = ranks[ranks.plant % 5 == fold]
        assert set(zip(selected.plant, selected.mine)) == expected
        # Replay one buyer per fold without its own or any neighboring fold member's receipts.
        buyer = d.columns[i[0]]
        scores = assay_scores(b[b.plant == buyer], a, [buyer], s.columns, valid[i[:1]])
        actual = selected[selected.plant == buyer].sort_values("mine")
        for name, matrix in scores.items():
            np.testing.assert_allclose(actual[name], matrix[0, valid[i[0]]], atol=1e-11)


def test_frozen_lists_and_reported_coverage():
    for year, size, inside, first in [(2022, 885, 532, 43), (2025, 626, 407, 18)]:
        panel = frozen(year)
        edges = labels(year)
        assert len(edges) == size
        found = panel.merge(edges, on=["plant", "mine"], validate="one_to_one")
        assert (len(found), found.first_seen.sum()) == (inside, first)
        report = pd.read_csv(DEST / f"results_{year}.csv")
        for k in [1, 10]:
            block = report[report.k == k].set_index("method")
            assert set(block.index) == set(METHODS)
            for m in METHODS:
                recovered = found[found[m+"_rank"] <= k]
                assert block.loc[m, "hits"] == len(recovered)
                assert block.loc[m, "first_seen"] == recovered.first_seen.sum()
                assert block.loc[m, "slots"] == k * panel.plant.nunique()
