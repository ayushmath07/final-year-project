"""Exact mixed second moment and a finite upper bound for the one-response model."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, sqrt

DESIGNS = ((2017, 244, 1818), (2019, 244, 3013), (2021, 243, 3732), (2023, 242, 4536))
SIGNS = (F(0), F(1, 2), F(1))


@lru_cache(None)
def cross(t, p, r, m=10, q=12, coincidence=F(54, 100)):
    """One-half cross moment for independent uniform counts from 0 through 3."""
    prob = [F(comb(q, j), comb(t, j)*2**j) for j in range(7)]
    match = p*r+(1-p)*(1-r)
    value = F(0)
    for j, k in product(range(4), repeat=2):
        for d in range(min(j, k)+1):
            overlap = F(comb(j, d)*comb(m-j, k-d), comb(m, k))
            for h in range(d+1):
                common = comb(d, h)*coincidence**h*(1-coincidence)**(d-h)
                value += (overlap*common*match**h*prob[j+k-h] / (prob[j]*prob[k]))
    return value/16


def ceiling(sessions, n, k=10):
    half = sessions//2
    variance = sum(cross(half, p, r)*cross(sessions-half, p, r)
                   for p, r in product(SIGNS, repeat=2))/9-1
    a = F(k, n)
    bound = float(a) + sqrt(a*(1-a)*variance*F(n-1, n))
    return variance, min(1., bound)


if __name__ == "__main__":
    for year, t, n in DESIGNS:
        variance, cap = ceiling(t, n)
        print(year, "null variance", float(variance), "optimal success at most", cap)
