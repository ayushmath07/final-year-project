"""Finite-sample bound for a proportional transfer, scanning all ratio intervals."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction
from math import factorial, log
from typing import NamedTuple

import numpy as np

GRID = 1_000_000
CAP = 1_000 * GRID
MAX_SHARES = np.iinfo("int64").max // GRID - 2


class Witness(NamedTuple):
    surprise: float
    consensus: int
    estimated_tick: int
    supporting: int
    tested: int


def polynomial(degrees, order):
    """Elementary symmetric functions up to order, retaining integer arithmetic."""
    coeff = [1]
    for degree in degrees:
        if not degree:
            continue
        if len(coeff) <= order:
            coeff.append(0)
        for j in range(len(coeff)-1, 0, -1):
            coeff[j] += degree*coeff[j-1]
    return coeff


def multiply(a, b, order):
    result = [0] * min(order+1, len(a)+len(b)-1)
    for i, left in enumerate(a):
        for j, right in enumerate(b[:len(result)-i]):
            result[i+j] += left*right
    return result


def bin_bound(xs, ys, tick, order):
    """Integer numerator polynomial, with common denominator n! for a bin."""
    n = len(xs)
    counts = sorted(ys)
    diffs = [0]*(n+1)
    degrees = []
    for x in xs:
        low = (x*tick-1)//GRID
        high = (x*tick)//GRID+1
        i, j = bisect_left(counts, low), bisect_right(counts, high)
        if i < j:
            degrees.append(j-i)
            diffs[i] += 1
            diffs[j] -= 1
    if not degrees:
        return [1], 1
    cols = []
    running = 0
    for change in diffs[:-1]:
        running += change
        if running:
            cols.append(running)
    capped = min(order, len(degrees), len(cols))
    row, col = polynomial(degrees, capped), polynomial(cols, capped)
    den = factorial(n)
    value = den
    coeff = [den]
    for j in range(1, capped+1):
        value //= n-j+1
        coeff.append(min(row[j],col[j])*value)
    return coeff, den


def tail_bound(x, y, anchor, tick, hits):
    """Condition on one pivot's observed y. Count the other hits without replacement."""
    groups = defaultdict(lambda: ([], []))
    for i, (a,b) in enumerate(zip(x,y)):
        if i == anchor:
            continue
        xs, ys = groups[b.bit_length()]
        xs.append(a)
        ys.append(b)
    num, den = [1], 1
    for xs, ys in groups.values():
        factor, base = bin_bound(xs, ys, tick, hits)
        # A singleton bin has denominator 1 but can contribute a certain hit.
        if len(factor) > 1:
            num = multiply(num, factor, hits)
            den *= base
    if len(num) <= hits:
        raise ArithmeticError("Incompatible witness count")
    return min(Fraction(1), Fraction(num[hits], den))


def scan(x, y, *, floor=4):
    """Scan the left boundary of every nonempty integer-tick interval.

    Arrays contain the coholders whose nonnegative integer counts both meet
    the share floor. The caller supplies the fixed filtered rows in filer order.
    """
    n = len(x)
    if n != len(y) or floor < 2:
        raise ValueError("Use paired counts and at least two matches")
    if not n:
        return Witness(0., 0, 0, 0, 0)
    x, y = np.asarray(x), np.asarray(y)
    if (x.ndim != 1 or y.ndim != 1 or x.dtype.kind != "i" or y.dtype.kind != "i"
            or min(x.min(),y.min()) < 20 or max(x.max(), y.max()) > MAX_SHARES):
        raise ValueError("Use signed integer coholdings within the fixed grid bounds")
    x, y = x.astype("int64",copy=False), y.astype("int64",copy=False)
    # Integer ceil and floor, avoiding floating point comparisons at touching endpoints.
    lo = ((y-1)*GRID-1)//x+1
    hi = np.minimum((y+1)*GRID//x, CAP)
    valid = lo <= hi
    starts = lo[valid]
    if not starts.size:
        return Witness(0., 0, 0, 0, n)
    depths = (np.searchsorted(np.sort(starts), starts, side="right")
              - np.searchsorted(np.sort(hi[valid]), starts, side="left"))
    peak = int(depths.max())
    tick = int(starts[depths==peak].min())
    best, chosen, support = Fraction(1), tick, peak
    if peak >= floor:
        a, b = x.tolist(), y.tolist()
        indices = np.flatnonzero(valid)
        for j in np.flatnonzero(depths >= floor):
            anchor = int(indices[j])
            count, ratio = int(depths[j]), int(starts[j])
            probability = tail_bound(a, b, anchor, ratio, count-1)
            if probability < best:
                best, chosen, support = probability, ratio, count
    adjusted = min(Fraction(1), n*best)
    score = max(0., log(adjusted.denominator)-log(adjusted.numerator))
    return Witness(score, peak, chosen, support, n)
