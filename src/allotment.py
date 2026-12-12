"""Recover a proportional transfer by interval consensus and sequential prediction."""
from bisect import bisect_left, bisect_right, insort
from collections import defaultdict
from fractions import Fraction
from math import log, log1p

import numpy as np
from scipy.special import logsumexp

RATES = (.01, .1, .5)


def simplest(lo, hi):
    """Return a fraction in the closed interval with minimum denominator."""
    mid = (lo + hi) / 2
    left, right = 1, min(lo.denominator, hi.denominator)
    while left < right:
        bound = (left + right) // 2
        if lo <= mid.limit_denominator(bound) <= hi:
            right = bound
        else:
            left = bound + 1
    return mid.limit_denominator(left)


def fit(pairs):
    """Closed intervals. Compare rational endpoints exactly, including ties."""
    if not pairs:
        return None, 0
    starts = sorted(Fraction(y-1, x) for x, y in pairs)
    ends = sorted(Fraction(y+1, x) for x, y in pairs)
    removed = best = 0
    for i, start in enumerate(starts, 1):
        while ends[removed] < start:
            removed += 1
        if i - removed > best:
            best = i - removed
            lo, hi = start, ends[removed]
    return simplest(lo, hi), best


def validate(pairs, ratio):
    """Log wealth for each fixed rate under within-bin random reassignment."""
    if ratio is None:
        return np.zeros(len(RATES)), 0
    a, b = ratio.numerator, ratio.denominator
    bins = defaultdict(list)
    for x, y in pairs:
        insort(bins[y.bit_length()], y)
    total = [0.] * len(RATES)
    hits = 0
    for x, y in pairs:
        remaining = bins[y.bit_length()]
        low, high = (a*x-1)//b, (a*x)//b+1  # ceil(a*x/b - 1), floor(a*x/b + 1)
        matches = bisect_right(remaining, high) - bisect_left(remaining, low)
        if matches:
            hit = low <= y <= high
            hits += int(hit)
            excess = (len(remaining)/matches if hit else 0.) - 1.
            for i, rate in enumerate(RATES):
                total[i] += log1p(rate*excess)
        remaining.pop(bisect_left(remaining, y))
    return np.array(total), hits


def transfer(x, y, fold):
    """Inputs are nonnegative integer counts in a fixed filer order."""
    x, y, fold = map(np.asarray, (x, y, fold))
    if (x.ndim != 1 or x.shape != y.shape or x.shape != fold.shape
            or x.dtype.kind not in "iu" or y.dtype.kind not in "iu"
            or (x < 0).any() or (y < 0).any() or not np.isin(fold, [0, 1]).all()):
        raise ValueError("Expected aligned nonnegative share counts and binary groups")
    rows = [[], []]
    for i in np.flatnonzero((x >= 20) & (y >= 20)):
        rows[int(fold[i])].append((int(x[i]), int(y[i])))
    scores, hits, estimates = [], [], []
    for train, test in (rows, rows[::-1]):
        ratio = fit(train)[0] if len(train) >= 3 else None
        values, correct = validate(test, ratio)
        scores.extend(values)
        hits.append(correct)
        estimates.append(str(ratio) if ratio else "")
    pooled, consensus = fit(rows[0]+rows[1])
    return dict(transfer=logsumexp(scores)-log(len(scores)), consensus=consensus,
                estimate=str(pooled) if pooled else "", coholders=sum(map(len, rows)),
                first=estimates[0], second=estimates[1], predicted=sum(hits))
