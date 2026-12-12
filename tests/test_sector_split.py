import numpy as np
import pandas as pd
from scipy.special import logsumexp

from experiments.mandate_evidence import frozen, roster, targets
from experiments.paired_exposure import paths
from experiments.sector_evidence import classify
from experiments.sector_split import (
    METHODS, OUT, alternatives, differences, folds, prior_scores, separate,
)


def test_sector_shock_cancels_and_references_never_overlap():
    rng = np.random.default_rng(314)
    raw = pd.DataFrame(rng.normal(size=(40, 12)), columns=list("ABCDEFGHIJKL"))
    sector = pd.Series(["x"]*8 + ["y"]*4, index=raw.columns)
    groups = folds(sector)
    scale = pd.Series(np.linspace(.5, 1.5, 12), index=raw.columns)
    shocks = pd.DataFrame(rng.normal(size=(40, 2)), columns=["x", "y"])
    panels = differences(raw, sector, groups, scale)
    shifted = differences(raw + shocks[sector].values, sector, groups, scale)
    for g in panels:
        np.testing.assert_allclose(panels[g], shifted[g], atol=1e-12)
    months = np.arange(len(raw)) // 20
    pair, pearson = separate(panels, groups, months)
    for i, g in enumerate(groups):
        for j, h in enumerate(groups):
            if i == j:
                continue
            expected, controls = [], []
            for a, b in alternatives(g, h):
                assert a != b and {a, b}.isdisjoint({g, h})
                x, y = panels[b][:, j], panels[a][:, i]
                expected.extend(paths(x, y[:, None], months)[:, 0])
                controls.append(abs(np.corrcoef(x, y)[0, 1]))
            assert np.isclose(pair[i, j], logsumexp(expected)-np.log(8))
            assert np.isclose(pearson[i, j], np.mean(controls))


def test_frozen_sector_budget_and_labels():
    ids = roster(OUT)
    ranks = frozen(OUT)
    weights = ids.groupby("ticker").weight_pct.sum().sort_index()
    managers = pd.read_csv(OUT/"managers.csv")
    records = pd.read_csv(OUT/"evidence.csv.gz")
    assert len(managers) == 53 and len(records) == 79427
    assert managers.PERIODOFREPORT.eq("30-JUN-2025").all()
    assert records.security_hash.map(ids.set_index("security_hash").ticker).eq(records.candidate).all()
    assert records.ACCESSION_NUMBER.map(
        managers.set_index("ACCESSION_NUMBER").origin).eq(records.origin).all()
    assert not records.duplicated(["ACCESSION_NUMBER", "INFOTABLE_SK"]).any()
    assert records.origin.ne(records.candidate).all()
    for method in METHODS:
        rank = ranks.groupby("origin")[method].rank(ascending=False, method="first")
        assert rank.eq(ranks[method+"_rank"]).all()
    prior = prior_scores(ids, weights.index)
    i, j = np.where(~np.eye(len(weights), dtype=bool))
    np.testing.assert_allclose(ranks.prior, np.where(np.isfinite(prior[i, j]),
                                                    111 - prior[i, j], ranks.weight))
    labels = classify(targets(records, managers.origin, weights), ids, ranks)
    for row in pd.read_csv(OUT/"results.csv").itertuples():
        assert row.slots == len(managers) * row.k
        hits = labels[(labels.kind == row.kind) & (labels[row.method+"_rank"] <= row.k)]
        assert len(hits) == row.hits
        for status in ["new_rank", "recurring", "unmatched"]:
            assert (hits.status == status).sum() == getattr(row, status)
    new = labels[labels.status == "new_rank"]
    capacity = pd.read_csv(OUT/"capacity.csv").set_index("origin")
    old = ranks[ranks.prior > 100].groupby("origin").size()
    assert old.reindex(capacity.index, fill_value=0).eq(capacity.carry).all()
    assert new.groupby("origin").size().reindex(capacity.index, fill_value=0).eq(capacity.entrants).all()
    assert np.minimum(10-capacity.carry, capacity.entrants).sum() == 5
    assert len(new) == 95 and capacity.absent.sum() == 16
    turnover = pd.read_csv(OUT/"turnover.csv")
    assert (~turnover.previously_covered).sum() == 16
    assert (turnover.loc[~turnover.previously_covered, [m+"_rank" for m in METHODS]] > 10).all().all()
