"""Finite-list information cost for the observed mix of plan profiles, in bits."""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import rel_entr

from experiments.plan_evidence import OUT, matrix, read_freeze


def rewards(truth, k):
    actions = np.array(list(combinations(range(truth.shape[1]), k)))
    profiles, frequency = np.unique(truth, axis=0, return_counts=True)
    return frequency / len(truth), profiles[:, actions].sum(axis=2)


def cost_interval(p, utility, goal):
    """Bound min I(profile; list) over all channels achieving mean utility >= goal."""
    best_fixed = (p @ utility).max()
    ceiling = p @ utility.max(axis=1)
    if goal <= best_fixed + 1e-13:
        return 0., 0.
    if goal > ceiling + 1e-12:
        raise ValueError("Impossible expected hit count")
    # Explicit fallback channel that always reaches the ceiling.
    oracle = np.eye(utility.shape[1])[utility.argmax(axis=1)]
    best_low, best_high = 0., np.log2(utility.shape[1])
    lower, upper = 0., 24.
    for _ in range(32):
        beta = (lower + upper) / 2
        kernel = np.exp(beta * utility)

        def objective(q):
            z = kernel @ q
            return -p @ np.log(z), -(p / z) @ kernel

        q0 = np.full(utility.shape[1], 1/utility.shape[1])
        opt = minimize(objective, q0, method="SLSQP", jac=True,
                       bounds=[(0., 1.)] * len(q0), options={"ftol": 1e-13, "maxiter": 500},
                       constraints={"type": "eq", "fun": lambda v: v.sum()-1,
                                    "jac": lambda v: np.ones_like(v)})
        # No convergence assumption. Concavity bounds the possible optimization gap.
        q = np.maximum(opt.x, 0.)
        q /= q.sum()
        loss, gradient = objective(q)
        gap = gradient @ q - gradient.min()
        low = (beta * goal + loss - gap) / np.log(2.)
        best_low = max(best_low, low)
        channel = kernel * q[None, :] / (kernel @ q)[:, None]
        gain = p @ (channel * utility).sum(axis=1)
        if gain < goal:
            lower = beta
            alpha = min(1., (goal-gain) / (ceiling-gain))
            channel = (1-alpha)*channel + alpha*oracle
        else:
            upper = beta
        if p @ (channel * utility).sum(1) < goal - 1e-11:
            raise ValueError("Infeasible upper witness")
        # Remove unused actions to avoid 0 / 0 warnings.
        marginal = p @ channel
        used = marginal > 0
        high = p @ rel_entr(channel[:, used], marginal[used]).sum(axis=1) / np.log(2.)
        best_high = min(best_high, high)
    if best_low > best_high + 1e-8 or best_high - best_low > 1e-5:
        raise ValueError(f"Information cost unresolved: {best_low}, {best_high}")
    return best_low, best_high


def main():
    _, sponsors, _ = read_freeze()
    truth = matrix(2024, sponsors)
    results = pd.read_csv(OUT / "results.csv")
    n = len(sponsors)
    rows = []
    for k in (1, 3):
        p, utility = rewards(truth, k)
        for row in results[(results.pool == "carrier") & (results.k == k)].itertuples():
            lo, hi = cost_interval(p, utility, row.hits/n)
            rows.append(dict(k=k, method=row.method, hits=row.hits, profiles=len(p),
                             best_constant=round(n*(p @ utility).max()), min_bits_lower=lo,
                             min_bits_upper=hi))
    report = pd.DataFrame(rows)
    print(report.to_string(index=False))
    report.to_csv(OUT / "information.csv", index=False, lineterminator="\n", float_format="%.10g")


if __name__ == "__main__":
    main()
