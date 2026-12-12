from fractions import Fraction
from itertools import permutations

import numpy as np
import pytest

from src.allotment import fit, simplest, transfer, validate
from experiments.allotment_rank import complete_key
from experiments.allotment_evidence import evaluate
from experiments.allotment_family import signals


def test_closed_intervals_and_denominator_minimality():
    assert fit([(100, 24), (100, 26), (100, 90)]) == (Fraction(1, 4), 2)
    assert fit([]) == (None, 0)
    rng = np.random.default_rng(144)
    for _ in range(30):
        pairs = [tuple(map(int, row)) for row in rng.integers(20, 300, size=(40, 2))]
        estimate, count = fit(pairs)
        def hits(ratio):
            return sum(abs(ratio*x-y) <= 1 for x, y in pairs)
        assert count == hits(estimate) == max(hits(Fraction(y-1, x)) for x, y in pairs)
        lo = min(Fraction(y, x) for x, y in pairs)
        hi = lo + Fraction(1, 7000)
        q = simplest(lo, hi)
        assert lo <= q <= hi
        assert all(np.ceil(float(lo*d)) > float(hi*d) for d in range(1, q.denominator))


def test_validation_is_fair_under_conditional_permutations():
    x = [100, 92, 88, 108, 160, 176]
    wealth = []
    for a in permutations([25, 25, 22, 28]):
        for b in permutations([40, 43]):
            values, hits = validate(list(zip(x, a+b)), Fraction(1, 4))
            assert hits == sum(abs(u-4*v) <= 4 for u, v in zip(x, a+b))
            wealth.append(np.exp(values))
    np.testing.assert_allclose(np.mean(wealth, axis=0), 1., atol=1e-12)
    for a in [Fraction(1, 3), Fraction(7, 4), Fraction(1, 2000)]:
        for n in range(20, 45):
            pairs = [(n, y) for y in range(20, 90)]
            assert validate(pairs, a)[1] == sum(abs(a*x-y) <= 1 for x, y in pairs)


def test_planted_distribution_with_separate_validation():
    x = np.arange(1000, 3000, 13)
    fold = np.arange(len(x)) % 2
    y = x // 5
    result = transfer(x, y, fold)
    assert result["first"] == result["second"] == result["estimate"] == "1/5"
    assert result["predicted"] == len(x)
    assert result["transfer"] > 40
    assert transfer(x, np.zeros_like(x), fold)["transfer"] == pytest.approx(0.)
    with pytest.raises(ValueError):
        transfer(x, -y, fold)
    assert complete_key("03783310") == "037833100"
    assert complete_key("037833100") == "037833100"


def test_all_frozen_targets_and_competing_signals():
    matched, summary = evaluate()
    assert len(matched) == 10 and matched.candidates.sum() == 4948
    assert matched.issuer_report.str.startswith("https://").all()
    assert matched.exact_original.sum() == 7
    assert matched.exact_effective.sum() == 8
    assert matched.relative_error.max() < .005
    assert matched.price_rank.min() == 80
    assert matched.excess_rank.min() == 131
    assert summary.query("k == 1").set_index("method").hits.to_dict() == {
        "price": 0, "excess": 0, "shares": 6, "logshares": 7,
        "jaccard": 6, "consensus": 10, "transfer": 10}
    strong = signals()
    others = strong[strong.parent.isna()]
    assert len(strong) == 12 and set(zip(others.origin, others.candidate)) == {
        ("GEV", "GEHC"), ("Q", "CTVA")}
