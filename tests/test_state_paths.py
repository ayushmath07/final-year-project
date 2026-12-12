from itertools import permutations
import numpy as np
import pandas as pd
import pytest

from experiments.blind_paths import blind
from experiments.orbit_paths import exact_orbits
from experiments.state_paths import scan, OUT
from experiments.state_mixture import mixture


def test_hidden_shift_and_repeated_outputs():
    rng = np.random.default_rng(123)
    x = rng.integers(3, size=(32, 5))
    shift = rng.integers(3, size=(32, 1))
    parent = rng.permutation(10) % 5
    y = (x[:, parent] + shift + rng.integers(3, size=10)) % 3
    shifts, options = exact_orbits(x, y)
    assert shifts == [tuple(np.diff(shift[:, 0]) % 3)]
    assert options == [{i} for i in parent]
    score, active, _ = blind(x, y)
    assert active.all()
    np.testing.assert_array_equal(score.argmax(axis=0), parent)


def test_nontrivial_symmetry_duplicates_and_rejection():
    x = np.array([[0, 0, 0], [0, 1, 2]])
    shifts, options = exact_orbits(x, x)
    assert len(shifts) == 3 and options == [set(range(3))] * 3
    y = np.array([[0, 0, 0], [0, 0, 1]])
    assert exact_orbits(y, y)[1] == [{0, 1}, {0, 1}, {2}]
    assert exact_orbits(x, y) == ([], [set()] * 3)
    with pytest.raises(ValueError):
        exact_orbits(x, y[:, :2])


def test_decoder_against_exhaustive_assignment():
    rng = np.random.default_rng(71)
    for _ in range(30):
        x = rng.integers(3, size=(4, 4))
        y = (x[:, rng.permutation(4)] + rng.integers(3, size=(4, 1))) % 3
        expected = [set() for _ in range(4)]
        for p in permutations(range(4)):
            residual = (y - x[:, p]) % 3
            if np.all((residual - residual[0]) % 3 == (residual - residual[0])[:, :1] % 3):
                for j, i in enumerate(p):
                    expected[j].add(i)
        assert exact_orbits(x, y)[1] == expected


def test_delay_recovery():
    rng = np.random.default_rng(45)
    x, r = rng.integers(3, size=(2, 120))
    y = rng.integers(3, size=(120, 10))
    y[2:, 7] = (-x[:-2] + r[:-2] + 2) % 3
    score, rules = scan(x, y, r)
    assert score.argmax() == mixture(x, y, r).argmax() == 7
    assert tuple(rules[7]) == (2, -1, 1, 2)


@pytest.mark.parametrize("panel, labels", [("frozen","awards"), ("second","later"), ("blind","early")])
def test_frozen_budgets(panel, labels):
    scores = pd.read_csv(OUT / f"{panel}.csv")
    raw = pd.read_csv(OUT / f"{labels}.csv")
    keys = ["origin", "year", "candidate"]
    joined = raw.merge(scores, on=keys, validate="one_to_one")
    assert len(joined) == len(raw)
    assert not (scores.candidate == scores.origin).any()
    for col in scores.filter(regex="_rank$"):
        ranks = scores[col[:-5]].round(12).groupby([scores.origin, scores.year]).rank(
            ascending=False, method="first")
        assert ((scores[col] <= 25) == (ranks <= 25)).all()
        assert ((scores[col] <= 10) == (ranks <= 10)).all()
