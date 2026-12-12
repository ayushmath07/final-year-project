from itertools import product
import json

import numpy as np
import pandas as pd
from scipy.special import logsumexp

from experiments.mandate_evidence import OUT, METHODS, frozen, roster, targets
from experiments.paired_certificate import asymptotic_upper, conditional_pearson, true_evidence
from experiments.paired_exposure import log_odds, pair_days, paths
from experiments.paired_power import trial


def test_pairs_share_month_and_use_each_session_at_most_once():
    x = np.array([-1., 5., 4., -2., 3., 7., 6., -8., 9.])
    months = np.array([0]*5 + [1]*4)
    a, b = pair_days(x, months)
    assert set(zip(a, b)) == {(1, 0), (2, 3), (8, 6), (7, 5)}
    assert len(set(a) | set(b)) == len(a)*2


def test_evidence_averages_one_under_all_fair_swaps():
    x = np.array([4., 3., 2., 1., 9., -4.])
    values = np.array([1., -2., .1, 1.2, 3., .4])
    months = np.array([0, 0, 0, 0, 1, 1])
    first, second = pair_days(x, months)
    data = []
    for swaps in product([False, True], repeat=3):
        y = values.copy()
        for a, b, switch in zip(first, second, swaps):
            if switch:
                y[a], y[b] = y[b], y[a]
        data.append(np.exp(paths(x, y[:, None], months)[:, 0]))
    np.testing.assert_allclose(np.mean(data, axis=0), np.ones(4), atol=1e-13)
    assert np.isclose(log_odds(3., 0., 2., 0., .3, True),
                      log_odds(-3., 0., -2., 0., .3, True))


def test_price_and_two_simulation_implementations_agree():
    rng = np.random.default_rng(143)
    x = rng.normal(size=(100, 8))
    y = rng.laplace(size=(100, 8))
    cert = true_evidence(x, y)
    for j in range(x.shape[1]):
        scores = paths(x[:, j], y, np.arange(100)//20)
        assert np.isclose(cert[j], logsumexp(scores[:, j])-np.log(4))
        rank = trial(x, y[:, j], j, [100])[0]
        assert np.isclose(rank[3], cert[j])


def test_exact_null_tail_and_confidence_summary():
    # For four sessions, the absolute projection on a uniform 3D sphere is uniform.
    x = np.array([1., -1., 0., 0.])[:, None]
    y = x*.6 + np.array([0., 0., 1., -1.])[:, None]*.8
    assert np.isclose(conditional_pearson(x, y, n=2, k=1)[0], .6)
    values = pd.read_csv(OUT/"certificate_trials.csv")
    cert = json.loads((OUT/"certificate.json").read_text())
    assert len(values) == 10000
    eps = np.sqrt(np.log(40)/(2*len(values)))
    q = (values.true_log_e >= np.log(976.)).mean()
    lower = q - eps - 488/9760
    upper = values.conditional_pearson_hit_probability.mean()+eps
    assert np.isclose(lower/upper, cert["ratio_lower"])
    assert 1/asymptotic_upper() > 30


def test_issuer_exclusion_and_active_weights():
    weights = pd.Series([20., 50., 20., 10.], index=list("ABCD"))
    positions = pd.DataFrame([("A", "A", 999), ("A", "B", 60), ("A", "C", 40)],
                             columns=["origin", "candidate", "reported_value"])
    result = targets(positions, ["A", "D"], weights)
    assert set(result.origin) == {"A"}
    assert result.loc[result.kind == "largest", "candidate"].tolist() == ["B", "C"]
    assert result.loc[result.kind == "overweight", "candidate"].tolist() == ["C"]


def test_filing_evidence_and_full_budget():
    frame = frozen()
    managers = pd.read_csv(OUT/"managers.csv")
    reports = pd.read_csv(OUT/"evidence.csv.gz")
    assert len(managers) == 46 and len(reports) == 75206
    assert not reports.duplicated(["ACCESSION_NUMBER", "INFOTABLE_SK"]).any()
    assert reports.origin.eq(reports.ACCESSION_NUMBER.map(managers.set_index("ACCESSION_NUMBER").origin)).all()
    assert reports.candidate.eq(reports.security_hash.map(roster().set_index("security_hash").ticker)).all()
    assert reports.origin.ne(reports.candidate).all()
    weights = roster().groupby("ticker").weight_pct.sum()
    checked = targets(reports, managers.origin, weights)
    matched = checked.merge(frame, on=["origin", "candidate"], validate="many_to_one")
    assert len(matched) == len(checked)
    for m in METHODS:
        implied = frame.groupby("origin")[m].rank(method="first", ascending=False)
        assert (implied == frame[m+"_rank"]).all()
    for row in pd.read_csv(OUT/"results.csv").itertuples():
        assert row.slots == row.k * len(managers)
        keep = matched[matched.kind == row.kind]
        assert (keep[row.method+"_rank"] <= row.k).sum() == row.hits
