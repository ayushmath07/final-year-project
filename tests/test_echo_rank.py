"""Direct, deliberately slow cross-checks of the vectorized A-share ranking."""
from itertools import combinations
from math import comb, prod

import numpy as np

from experiments import echo_rank as er
from experiments.echo_audit import tie_bounds


def direct(source, target, p, weights):
    terms = []
    for day in np.flatnonzero(source):
        a = 0
        for h, w in enumerate(weights):
            if target[day+h]:
                a += w * 2 * (p if target[day+h] == source[day] else 1-p)
        terms.append(a)
    q, m = np.count_nonzero(target), len(terms)
    return sum(comb(len(target), j) * sum(prod(items) for items in combinations(terms, j))
               / (comb(m, j)*comb(q, j)) for j in range(4)) / 4


def test_echo_rank_matches_direct_enumeration_with_missing_days():
    z = np.random.default_rng(834).normal(size=(161, 6))
    z[17:21, 3] = np.nan
    halves = [er.events(x) for x in np.array_split(z, 2)]
    for source, target in halves:
        assert (np.abs(source).sum(0) == er.M).all()
        assert (np.abs(target).sum(0) == er.Q).all()
        for dates in source.T:
            assert (np.diff(np.flatnonzero(dates)) >= 3).all()
    for method in ("echo", "timing", "delayed", "shifted"):
        weights = (0, .7, .3) if method == "delayed" else (.7, .2, .1)
        signs = (.5,) if method == "timing" else (.5, 0, 1)
        result = er.calendar_scores(halves, method, slice(1, 4))
        for i, j in np.ndindex(result.shape):
            scores = [prod(direct(s[:, i+1], np.roll(t[:, j], 37 if method == "shifted" else 0),
                                  p, weights) for s, t in halves) for p in signs]
            np.testing.assert_allclose(result[i, j], np.mean(scores), rtol=1e-13)


def test_pearson_intersection_and_top_k_tie_sets():
    x = np.random.default_rng(120).normal(size=(80, 61))
    x[1::3, 5] = np.nan
    x[3:21, 2] = np.nan
    ok = np.isfinite(x[:, [2, 5]]).all(1)
    expected = abs(np.corrcoef(x[ok, 2], x[ok, 5])[0, 1])
    np.testing.assert_allclose(er.pearson(x, slice(2, 3))[0, 5], expected)
    scores = np.zeros((2, 61))
    scores[0, :6] = 1
    ranks, values, masks = er.shortlist(scores, np.array([0, 60]))
    assert list(ranks[0]) == list(range(1, 51))
    assert list(ranks[1]) == list(range(50))
    assert tie_bounds(values[0], ranks[0], masks[0], {1, 3, 4, 5}, 3) == (2, 2.4, 3)
    # Candidate 60 falls outside the stored list but ties with its last member.
    bounds = tie_bounds(values[0], ranks[0], masks[0], {2, 60}, 10)
    np.testing.assert_allclose(bounds, (1, 1+5/55, 2))
