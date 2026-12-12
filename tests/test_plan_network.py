from itertools import permutations

import numpy as np
import pandas as pd
import pytest

from experiments.plan_evidence import OUT, TICKERS, assignment_moments, matrix, read_freeze
from experiments.plan_information import cost_interval, rewards
from experiments.plan_network import counts, encode, evidence, transfer


def test_counts_respect_missing_sessions_and_disjoint_calibration():
    history = np.arange(200.).reshape(100, 2)
    test = np.array([[0., 1.], [np.nan, 110.], [199., 200.], [70., 70.]])
    code = encode(history, test)
    assert code[1, 0] == -1 and code[1, 1] == 2
    table = counts(code)
    assert table[0, 1].sum() == 3 and table[1, 1].sum() == 4
    assert np.array_equal(table[0, 1], table[1, 0].T)
    test[-1, :] = 1e6
    np.testing.assert_array_equal(encode(history, test)[:-1], code[:-1])


def test_even_magnitude_dependence_can_be_invisible_to_pearson():
    # Every pair of signs occurs equally at each of two shared magnitudes.
    x = np.tile([[s*m, t*m] for m in [1., 3.] for s in [-1, 1] for t in [-1, 1]], (40, 1))
    assert abs(np.corrcoef(x.T)[0, 1]) < 1e-12
    states = np.searchsorted([-2., 0., 2.], x)
    assert evidence(states)[0, 1] > .5
    flipped = states.copy()
    flipped[len(x)//2:, 1] = [1, 0, 3, 2] * (len(x)//8)
    assert evidence(flipped)[0, 1] < evidence(states)[0, 1]


def test_peers_never_use_own_fold():
    labels = np.array([[1, 1], [1, 1], [1, 0], [0, 1]])
    folds = np.array([0, 0, 1, 1])
    scores = np.eye(4)
    before = transfer(scores, folds, labels, neighbors=1)
    labels[:2] = 0
    after = transfer(scores, folds, labels, neighbors=1)
    for a, b in zip(before, after):
        np.testing.assert_array_equal(a[:2], b[:2])


def test_permutation_moments_match_enumeration():
    choices = np.array([[1, 0], [1, 1], [0, 0], [0, 1]])
    actual = np.array([[1, 1], [1, 0], [1, 0], [0, 0]])
    totals = [(choices*actual[list(p)]).sum() for p in permutations(range(4))]
    np.testing.assert_allclose(assignment_moments(choices, actual), [np.mean(totals), np.var(totals)])


def test_information_bounds_against_binary_channel():
    p, r = rewards(np.eye(2, dtype=int), 1)
    assert cost_interval(p, r, .5) == (0., 0.)
    lo, hi = cost_interval(p, r, .8)
    exact = 1 + .2*np.log2(.2) + .8*np.log2(.8)
    assert lo-1e-8 <= exact <= hi+1e-8 and hi-lo < 1e-6
    with pytest.raises(ValueError):
        cost_interval(p, r, 1.1)


def test_frozen_selections_reconcile_with_schedule_a():
    ranks, employers, width = read_freeze()
    assert len(employers) == 462 and width == 468
    old, now = (matrix(year, employers) for year in [2022, 2024])
    assert (old.sum(), now.sum(), (old*now).sum()) == (533, 554, 455)
    for item in pd.read_csv(OUT / "results.csv").itertuples():
        group = ranks[(ranks.pool == item.pool) & (ranks.method == item.method)
                      & (ranks["rank"] <= item.k)]
        assert len(group) == item.reviews
        chosen = pd.crosstab(group.ticker, group.provider).reindex(
            index=employers, columns=TICKERS, fill_value=0).to_numpy()
        assert (chosen*now).sum() == item.hits
        assert (chosen*now*(1-old)).sum() == item.new_hits
        assert np.isclose((chosen.sum(0) @ now.sum(0)) / len(employers), item.perm_mean)


def test_all_matched_schedules_reconcile_to_main_filings():
    for year, expected in [(2022, 1414), (2024, 1473)]:
        master = pd.read_csv(OUT / f"main_{year}.csv")
        schedule = pd.read_csv(OUT / f"records_{year}.csv.gz")
        joined = schedule.merge(master, on=["ticker", "ACK_ID"], validate="many_to_one")
        assert len(joined) == len(schedule) == expected and joined.verified.all()
        dates = pd.to_datetime(joined.DATE_RECEIVED)
        assert dates.dt.year.eq(year + 1).all()


def test_empirical_information_certificates():
    _, sponsors, _ = read_freeze()
    truth = matrix(2024, sponsors)
    for row in pd.read_csv(OUT / "information.csv").itertuples():
        p, r = rewards(truth, row.k)
        assert round(len(sponsors)*(p @ r).max()) == row.best_constant
        low, high = cost_interval(p, r, row.hits/len(sponsors))
        assert abs(low - row.min_bits_lower) < 1e-5
        assert abs(high - row.min_bits_upper) < 1e-5
