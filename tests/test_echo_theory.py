"""Independent exact checks for reports/research/echo/THEORY.md."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial, prod


def _binomial_cdf(n, cutoff, p):
    """Keep tiny tail probabilities as ratios of integers throughout."""
    a, d = p.numerator, p.denominator
    return F(sum(comb(n, k)*a**k*(d-a)**(n-k) for k in range(cutoff+1)), d**n)


def test_occupied_window_and_pearson_bounds():
    # Choose r occupied windows, then forbid each of them from being empty
    # by inclusion-exclusion. This uses no window independence assumption.
    t, m, q, j = 240, 12, 12, 6
    outside = t-3*m
    counts = [
        comb(m, r)*sum((-1)**h*comb(r, h)*comb(outside+3*(r-h), q)
                       for h in range(r+1))
        for r in range(m+1)
    ]
    assert min(counts) >= 0 and sum(counts) == comb(t, q)
    u = F(sum(counts[j:]), comb(t, q))
    assert F("0.00140149007339") < u < F("0.00140149007340")
    lower = _binomial_cdf(1999, 9, u)
    assert F("0.99934481016") < lower < F("0.99934481018")

    v = F(m*comb(t-m, q-1), comb(t, q))
    assert F("0.35325327") < v < F("0.35325328")
    # Bound e by truncating its series and bounding the remaining ratios
    # by 1/12. Direct floating-point evaluation of the exact tail underflows.
    lo = sum(F(1, factorial(i)) for i in range(11))
    hi = lo + F(12, 11*factorial(11))
    upper = hi**9*(1-v+v/lo)**1999
    assert 0 < _binomial_cdf(1999, 9, v) < upper < F(1, 10**215)


def test_balanced_response_cancels_even_conditionally_on_the_dates():
    source = {3*i: 1 if i < 6 else -1 for i in range(12)}
    echoes = tuple(source)[::2]
    extras = (40, 60, 80, 100, 120, 140)
    assert sum(source.values()) == 0 and set(source).isdisjoint(extras)
    # Average over all equally likely sign assignments with these dates.
    totals = dict.fromkeys(echoes+extras, 0)
    for copies in combinations(echoes, 3):
        for noise in product((-1, 1), repeat=6):
            y = {t: source[t] if t in copies else -source[t] for t in echoes}
            y.update(zip(extras, noise))
            assert len(y) == 12
            # The sample covariance numerator is this dot product since
            # the source mean is zero. Both series also have inactive days.
            assert sum(source.get(t, 0)*sign for t, sign in y.items()) == 0
            for t, sign in y.items():
                totals[t] += sign
    assert set(totals.values()) == {0}


def test_likelihood_matches_every_generated_marked_calendar():
    # Two disjoint three-session windows, one outside day, three target events.
    t, q = 7, 3
    source = ((0, 1), (3, -1))
    w = (F(7, 10), F(2, 10), F(1, 10))
    null = F(1, comb(t, q)*2**q)
    for j, p in product((1, 2), (F(0), F(1, 2), F(3, 4), F(1))):
        # Generate all outcomes by the sampling law, adding probabilities
        # across different histories that result in the same calendar.
        mass = defaultdict(F)
        for selected in combinations(source, j):
            for delays in product(range(3), repeat=j):
                days = [start+h for (start, _), h in zip(selected, delays)]
                remainder = sorted(set(range(t))-set(days))
                for signs in product((-1, 1), repeat=j):
                    prob = prod(w[h] for h in delays)/comb(len(source), j)
                    prob *= prod(p if s == v else 1-p
                                 for (_, s), v in zip(selected, signs))
                    prob /= comb(t-j, q-j)*2**(q-j)
                    for extra in combinations(remainder, q-j):
                        for noise in product((-1, 1), repeat=q-j):
                            obs = dict(zip(days, signs))
                            obs.update(zip(extra, noise))
                            mass[tuple(sorted(obs.items()))] += prob
        assert sum(mass.values()) == 1

        # Independently evaluate the symmetric-polynomial likelihood ratio
        # on the entire null space, including impossible response calendars.
        expectation = F(0)
        for dates in combinations(range(t), q):
            for marks in product((-1, 1), repeat=q):
                y = dict(zip(dates, marks))
                a = [sum(2*w[h]*(p if y[start+h] == sign else 1-p)
                         for h in range(3) if start+h in y)
                     for start, sign in source]
                e = sum(prod(term) for term in combinations(a, j))
                ratio = F(comb(t, j), comb(q, j)*comb(len(source), j))*e
                assert null*ratio == mass[tuple(y.items())]
                expectation += null*ratio
        assert expectation == 1
