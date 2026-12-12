from itertools import permutations

import numpy as np
import pandas as pd

from experiments.subaward_limits import DEST, audit, joint_capacity, requirements


def test_union_cost_matches_all_orders_with_shared_and_distinct_competitors():
    x = np.array([[4, 4], [3, 2], [2, 3], [3, 1], [1, 3], [3, 1]])
    labels = {3, 4, 5}
    feasible = []
    for order in permutations(range(len(x))):
        if all(not (np.all(x[b] >= x[a]) and np.any(x[b] > x[a]))
               for i, a in enumerate(order) for b in order[i+1:]):
            feasible.append(order)
    sets = [requirements(x, i) for i in labels]
    for k in range(1, len(x) + 1):
        expected = max(len(set(p[:k]) & labels) for p in feasible)
        assert joint_capacity(sets, k) == expected


def test_offline_bounds_reconcile_with_original_freeze():
    for year, expected in [(2024, (27, 1, 11)), (2025, (32, 5, 10))]:
        pairs, totals = audit(year)
        assert tuple(totals[["covered", "monotone_limit", "pearson_hits"]].sum()) == expected
        assert (pairs.loc[~pairs.possible, "clearly_better_both"] >= 10).all()
        for name, rows in [("pair_limits", pairs), ("origin_limits", totals)]:
            archive = pd.read_csv(DEST / f"{name}.csv")
            pd.testing.assert_frame_equal(rows, archive[archive.year == year].reset_index(drop=True))
