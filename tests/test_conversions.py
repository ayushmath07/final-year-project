from itertools import permutations, product

import numpy as np
import pandas as pd

from experiments.conversion_limit import fixed_points, rank_power, pearson_ceiling
from experiments.conversion_concentration import dominance
from experiments.conversion_rank import cohort, score_block


def test_exact_small_panel_power_by_exhaustion():
    for n in range(1,6):
        counts = [sum(i == val for i,val in enumerate(p)) for p in permutations(range(n))]
        assert fixed_points(n) == np.bincount(counts, minlength=n+1).tolist()
    # True candidate has two forced matches among four. Remaining two
    # coordinates either swap or agree. Enumerate the other two independently.
    null = [sum(i == val for i,val in enumerate(p)) for p in permutations(range(4))]
    for k in (1,2,3):
        hit = []
        for true, a, b in product([2,4],null,null):
            better = int(a>true)+int(b>true)
            ties = 1+int(a==true)+int(b==true)
            hit.append(max(0,min(1,(k-better)/ties)))
        power, bound = rank_power(4,3,2,k)
        assert np.isclose(power, np.mean(hit)) and power >= bound
    assert np.isclose(rank_power(200,4216,0,1)[0], 1/4216)


def test_counts_and_roles():
    data = pd.DataFrame(dict(n0=[200,200,100,2,0,150], n1=[10,11,100,200,199,150]),
                        index=list("ABCDEF"))
    cases, universe = cohort(data)
    assert cases.origin.tolist() == ["A","D"]
    assert universe.tolist() == ["C","F"]


def test_largest_holder_bound_by_explicit_permutation():
    for x in ([1,2,3,4,125], [1,1,2,3,5], [2,8,9,10,11]):
        stats = dominance(x)
        values = [(abs(np.corrcoef(x,p)[0,1]), p[-1]==x[-1]) for p in permutations(x)]
        low = min(r for r,hit in values if hit)
        high = max(r for r,hit in values if not hit)
        assert np.isclose(high,stats["unmatched_upper"])
        assert stats["dominant"] == (low > high)
    power, _ = rank_power(200,4216,8,1)
    assert power/pearson_ceiling(200,4216,8,1) > 22


def test_reconstruct_changes_instead_of_total_holdings():
    rng = np.random.default_rng(867)
    n = 350
    fold = np.arange(n) % 2
    prior = rng.integers(500,10000,size=(n,3))
    old = rng.integers(500,10000,size=n)
    current = prior + rng.integers(-200,500,size=(n,3))
    current[:,1] = prior[:,1] + old//4
    result = score_block("exit", old, prior, current, fold)
    assert result.transfer.idxmax() == result.consensus.idxmax() == 1
    assert result.at[1,"estimate"] == "1/4" and result.at[1,"predicted"] == n
    np.testing.assert_allclose(result.pearson,
        [abs(np.corrcoef(old, col)[0,1]) for col in (current-prior).T])
    entry = score_block("arrival", current[:,0]//3, prior, current, fold)
    assert entry.transfer.idxmax() == 0 and entry.at[0,"estimate"] == "1/3"
    np.testing.assert_allclose(entry.pearson, entry.levels)
