"""Exact finite ranking benchmark for a hidden subset of unchanged share allocations."""
from decimal import Decimal, localcontext
from math import comb, factorial

import pandas as pd
from scipy.stats import binom

from experiments.conversion_inputs import OUT


def fixed_points(n):
    """Number of permutations of n elements with each possible fixed-point count."""
    if n < 0:
        raise ValueError("Number of rows must be nonnegative")
    derangements = [1, 0]
    for i in range(2, n+1):
        derangements.append((i-1)*(derangements[-1]+derangements[-2]))
    return [comb(n,j)*derangements[n-j] for j in range(n+1)]


def rank_power(n, m, h, k):
    """Optimal uniform-tie top-k probability and bound under the planted assignment law."""
    if not 0 <= h <= n or not 1 <= k <= m:
        raise ValueError("Invalid number of witnesses or slots")
    if m == k:
        return 1., 1.
    # A null count j has mass p_j. Under the planted alternative mass is
    # (j)_h p_j. The expected top-k likelihood sum under all-null / m is power.
    with localcontext() as ctx:
        ctx.prec = 72
        hist = fixed_points(n)
        total = factorial(n)
        tail = 0
        prev = Decimal(0)
        power = Decimal(0)
        for j in range(n, h-1, -1):
            tail += hist[j]
            p = Decimal(tail) / total
            # E min(Bin(m,p),k) by subtracting shortfalls
            taken = Decimal(k)
            if p < 1:
                taken -= sum((k-a)*comb(m,a)*p**a*(1-p)**(m-a) for a in range(k))
            power += (taken-prev)*(factorial(j)//factorial(j-h))
            prev = taken
        bound = max(0., 1.-(m-1)/(k*factorial(h)))
        return float(power/m), bound


def pearson_ceiling(n, m, h, k):
    if not (n >= 4 and 0 <= h < n and 1 <= k <= m):
        raise ValueError("Invalid size for dominant-holder bound")
    p = (h+1)/n
    return p + (1-p)*binom.cdf(k-1, m-1, 1/n)


if __name__ == "__main__":
    records = []
    for h in range(13):
        for k in (1, 3, 10):
            power, lower = rank_power(200, 4216, h, k)
            upper = pearson_ceiling(200, 4216, h, k)
            records.append(dict(rows=200, candidates=4216, planted=h, k=k, optimal_hit=power,
                                union_lower=lower, pearson_upper=upper, ratio_lower=power/upper))
    frame = pd.DataFrame(records)
    print(frame.pivot(index="planted", columns="k", values="optimal_hit").round(7))
    frame.to_csv(OUT/"ideal.csv", index=False, lineterminator="\n")
