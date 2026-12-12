"""Exact identification sets for a common hidden shift and equal fanout."""
from collections import Counter, defaultdict
import numpy as np


def exact_orbits(x, y):
    """Return possible shifts and one set of possible source indices per output."""
    x, y = map(np.asarray, (x, y))
    if x.ndim != 2 or y.ndim != 2 or len(x) != len(y) or not len(x):
        raise ValueError("expected aligned nonempty panels")
    if not x.shape[1] or not y.shape[1] or y.shape[1] % x.shape[1]:
        raise ValueError("expected positive integer fanout")
    if any(not np.isin(a, (0, 1, 2)).all() for a in (x, y)):
        raise ValueError("expected ternary states")
    a, b = (np.diff(z.astype(int), axis=0).T % 3 for z in (x, y))
    groups = defaultdict(set)
    for i, row in enumerate(a):
        groups[tuple(row)].add(i)
    d = len(b) // len(a)
    needed = {key: d * len(ids) for key, ids in groups.items()}
    parents = [set() for _ in b]
    shifts = []
    for anchor in groups:
        v = (b[0] - anchor) % 3
        codes = list(map(tuple, (b - v) % 3))
        if Counter(codes) == needed:
            shifts.append(tuple(v))
            for options, key in zip(parents, codes):
                options.update(groups[key])
    return shifts, parents
