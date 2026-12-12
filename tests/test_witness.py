from itertools import permutations, product
from fractions import Fraction
from math import comb

import numpy as np
import pytest
from src.witness import scan, bin_bound, tail_bound, GRID
from experiments.witness_audit import maximum_interval
from experiments.witness_rank import compare
from scipy.stats import spearmanr


def test_coefficient_dominates_all_small_assignment_moments():
    examples = [
        ([20,20,21,22,25], [20,20,21,23,25], GRID),
        ([200,250,300,310], [20,25,30,31], GRID//10),
        ([20,21,22,28], [20,20,22,29], GRID),
    ]
    for x,y,tick in examples:
        coeff, den = bin_bound(x,y,tick,len(x))
        data = [sum(abs(tick*a-b*GRID)<=GRID for a,b in zip(x, perm)) for perm in permutations(y)]
        for k in range(len(x)+1):
            actual = Fraction(sum(comb(h,k) for h in data), len(data))
            upper = Fraction(coeff[k],den) if k<len(coeff) else 0
            assert actual <= upper


def test_pivot_bound_and_complete_scan_after_selection():
    x = [20,21,25,28,41,45,50]
    y = [20,21,25,29,41,45,50]
    outcomes = [a+b for a,b in product(permutations(y[:4]),permutations(y[4:]))]
    scores = [scan(x,p,floor=2) for p in outcomes]
    probabilities = np.exp(-np.array([s.surprise for s in scores]))
    for t in np.unique(probabilities):
        assert (probabilities <= t).mean() <= t + 1e-12
    anchor = 3
    tick = GRID
    conditional = [p for p in outcomes if p[anchor] == y[anchor]]
    for k in range(1,len(y)):
        observed = sum(sum(abs(a-b) <= 1 for a,b in zip(x,p))-1 >= k for p in conditional)
        assert Fraction(observed,len(conditional)) <= tail_bound(x,y,anchor,tick,k)


def test_integer_endpoint_and_overflow_guards():
    # All bins are singletons. A perfect proportional match is guaranteed.
    singleton = [20,40,80,160,320]
    assert scan(singleton,singleton).surprise == 0
    assert scan([100,100,100],[24,26,45]).consensus == 2
    assert scan([10**10],[30]).consensus == 0
    assert scan([],[]).tested == 0
    with pytest.raises(ValueError):
        scan([20],[10**14])
    with pytest.raises(ValueError):
        scan([1],[1])
    x = np.arange(1000,2400,11)
    good = scan(x,x//4)
    assert good.consensus == len(x)
    assert good.supporting == np.sum(abs(good.estimated_tick*x-(x//4)*GRID) <= GRID)
    assert good.surprise > 100 and abs(good.estimated_tick/GRID-.25)<.001
    assert scan(x,x[::-1]//4).surprise == 0


def test_sweep_and_controls_against_independent_implementations():
    rng = np.random.default_rng(99541)
    for _ in range(30):
        x = rng.integers(20,10**7,60)
        y = rng.integers(20,10**7,60)
        y[:12] = x[:12]//2
        result = scan(x,y)
        assert maximum_interval(x,y)[0] == result.consensus
    x = rng.integers(0,8,100)
    y = rng.integers(-10,10,(100,4))
    controls = compare(x,y)
    for i,v in enumerate(y.T):
        assert np.isclose(controls["spearman"][i],abs(spearmanr(x,v).statistic))
        assert np.isclose(controls["pearson"][i],abs(np.corrcoef(x,v)[0,1]))
        assert np.isclose(controls["positive_log"][i],
                          abs(np.corrcoef(np.log1p(x),np.log1p(v.clip(min=0)))[0,1]))
