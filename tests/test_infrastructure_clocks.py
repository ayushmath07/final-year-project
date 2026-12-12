from itertools import permutations
from types import SimpleNamespace

import numpy as np
import pandas as pd

from experiments.infrastructure_clocks import OUT, dates, evidence, rank_frame, rank_limits, residuals


def test_tail_ties_missing_and_conditional_null():
    reference = np.tile(np.arange(50.)[:, None], (1, 3))
    reference[0, 1] = np.nan
    scores = evidence(reference, np.array([49., 100., np.nan]))
    assert np.isclose(scores[0], .5 * np.sqrt(51 / 2))
    assert np.isnan(scores[1:]).all()
    # Enumerate each assignment of the test position in a tied exchangeable sample.
    pool = np.arange(66) // 3
    e = [evidence(np.delete(pool, i), x) for i, x in enumerate(pool)]
    assert np.mean(e) <= 1


def test_news_gaps_and_placebo_cutoff():
    idx = pd.bdate_range("2022-01-03", periods=25)
    event = SimpleNamespace(first=idx[12], update=idx[18], physical=idx[10])
    real, *placebos = dates(idx, event)
    assert real == (12, 18)
    assert placebos == [(0, 6), (1, 7), (2, 8)]


def test_fitting_uses_only_first_half_and_retains_missing():
    idx = pd.bdate_range("2021-01-01", "2022-03-01")
    rng = np.random.default_rng(100)
    x = pd.DataFrame({"market": rng.normal(size=len(idx))}, index=idx)
    y = 1 + 2*x
    y.iloc[2] = np.nan
    y.loc["2021-07":] += 500
    err = residuals(y, x)
    assert np.isnan(err.iloc[2, 0])
    assert np.allclose(err.loc["2021-07":], 500)


def test_tie_order_and_complete_cases():
    raw = pd.DataFrame({"x": [2, 2, 3], "y": [0, 1, np.nan]}, index=["Z", "A", "B"])
    assert rank_frame(raw).x_rank.to_dict() == {"A": 1, "Z": 2}


def test_limits_against_all_admissible_orders_and_perturbations():
    x = np.array([[0, 0], [1, 1], [3, 2], [-1, 3], [0, 1], [0, 0]], dtype=float)
    must_precede = [(i, j) for i, a in enumerate(x) for j, b in enumerate(x)
                    if (a >= b).all() and (a > b).any()]
    orders = [p for p in permutations(range(len(x)))
              if all(p.index(i) < p.index(j) for i, j in must_precede)]
    for target in range(len(x)):
        assert rank_limits(x, target, 2)[0] == 1 + min(p.index(target) for p in orders)
    assert rank_limits(x, 0, 2) == (4, .5)
    for epsilon, expected in [(.49, 3), (.51, 2)]:
        shifted = x - epsilon
        shifted[0] += 2*epsilon
        assert rank_limits(shifted, 0, 2)[0] == expected


def test_archived_public_dates_and_ranks():
    ranks = pd.read_csv(OUT / "ranks.csv")
    results = pd.read_csv(OUT / "covered.csv")
    assert len(results) == 8
    for (case, spec), group in ranks.groupby(["case", "spec"]):
        group = group.sort_values("ticker")
        assert np.allclose(group.clock, (group.first_e + group.update_e) / 2)
        assert np.allclose(group["mean"], (group["first"] + group["update"]) / 2)
        for method in ["clock", "first", "mean", "proxy"]:
            ordered = group[method].rank(method="first", ascending=False)
            assert ordered.equals(group[method + "_rank"].astype(float))
        for row in results[(results.case == case) & (results.spec == spec)].itertuples():
            pos = np.flatnonzero(group.ticker == row.ticker).item()
            best, bound = rank_limits(group[["first", "update"]].to_numpy(), pos, 10)
            assert best == row.loss_best_rank > 10
            assert np.isclose(bound, row.loss_radius)
            assert row.clock_rank == group.clock_rank.iloc[pos] > 10
