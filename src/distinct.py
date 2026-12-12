"""Find proportional allocations confirmed by mutually dissimilar managers."""
from functools import lru_cache
from itertools import combinations
from typing import NamedTuple

import numpy as np

from src.witness import GRID, CAP, MAX_SHARES


def separation(n, conflicts):
    """Exact independence number of an undirected graph on n manager indices."""
    edges = [0]*n
    for a,b in conflicts:
        if not (0 <= a < n and 0 <= b < n and a != b):
            raise ValueError("Invalid conflict")
        edges[a] |= 1 << b
        edges[b] |= 1 << a

    @lru_cache(None)
    def solve(mask):
        if not mask:
            return 0
        # Split disconnected components, including isolated vertices.
        component = frontier = mask & -mask
        while frontier:
            bit = frontier & -frontier
            add = edges[bit.bit_length()-1] & mask & ~component
            component |= add
            frontier = (frontier ^ bit) | add
        if component != mask:
            return solve(component) + solve(mask ^ component)
        v = max((i for i in range(n) if mask & (1<<i)),
                key=lambda i:(edges[i]&mask).bit_count())
        if (edges[v]&mask).bit_count()+1 == mask.bit_count():
            if all((edges[i] & mask).bit_count()+1 == mask.bit_count()
                   for i in range(n) if mask & (1<<i)):
                return 1
        rest = mask ^ (1<<v)
        return max(1+solve(rest & ~edges[v]), solve(rest))
    return solve((1<<n)-1)


def shared_pattern(a,b,excluded,minimum=25):
    """Test the 0.1% band on positions other than the focal candidate."""
    use = (a>=20)&(b>=20)
    use[excluded] = False
    if use.sum() < minimum:
        return False
    ratios = np.sort(a[use]/b[use])
    return bool(np.any(ratios[minimum-1:] <= ratios[:len(ratios)-minimum+1]*1.001))


class Support(NamedTuple):
    distinct: int
    tick: int
    witnesses: int
    at_scan: int


def robust_scan(x, y, manager_ids, conflict, scan_tick=0, floor=4):
    """Maximize the independent support over all ticks. Scores below floor become zero."""
    if not (len(x)==len(y)==len(manager_ids)) or floor<1:
        raise ValueError("Invalid input lengths or support floor")
    if not len(x):
        return Support(0,0,0,0)
    x,y = np.asarray(x),np.asarray(y)
    if (min(x.min(),y.min()) < 20 or max(x.max(),y.max()) > MAX_SHARES
            or x.dtype.kind != "i" or y.dtype.kind != "i"):
        raise ValueError("Use signed integer coholdings in grid range")
    x,y = x.astype("int64",copy=False),y.astype("int64",copy=False)
    left = ((y-1)*GRID-1)//x+1
    right = np.minimum((y+1)*GRID//x,CAP)
    valid = left <= right
    pivots = np.unique(left[valid])
    sizes = (np.searchsorted(np.sort(left[valid]),pivots,side="right")
             -np.searchsorted(np.sort(right[valid]),pivots,side="left"))
    cache = {}

    def at(tick):
        rows = manager_ids[(left<=tick)&(right>=tick)]
        conflicts = []
        for i,j in combinations(range(len(rows)),2):
            key = int(rows[i]),int(rows[j])
            if key not in cache:
                cache[key] = conflict(*key)
            if cache[key]:
                conflicts.append((i,j))
        return separation(len(rows),conflicts)

    size, chosen, full = 0,0,0
    # A start with fewer raw matches than the incumbent cannot improve it.
    for index in np.argsort(-sizes,kind="stable"):
        available, tick = int(sizes[index]),int(pivots[index])
        if available < max(floor,size):
            break
        if available==size and tick>=chosen:
            continue
        count = at(tick)
        if count>=floor and (count>size or (count==size and tick<chosen)):
            size, chosen, full = count,tick,available
    return Support(size,chosen,full,at(scan_tick) if scan_tick else 0)
