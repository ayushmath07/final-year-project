"""Confirm a controlled hit-probability bound without sampling irrelevant names."""
import json

import numpy as np
from scipy.special import betaincc, logsumexp
from scipy.stats import binom, norm

from experiments.paired_exposure import OUT, SLOPES, log_odds


def true_evidence(x, y, block=20):
    """Compute columns independently, each column being one true driver and outcome."""
    if x.shape != y.shape or len(x) % block or block % 2:
        raise ValueError("Require matched panels and even, complete blocks")
    groups = np.abs(x.reshape(-1, block, x.shape[1]))
    order = np.argsort(groups, axis=1, kind="stable") + np.arange(len(groups))[:, None, None]*block
    high = order[:, ::-1][:, :block//2].reshape(-1, x.shape[1])
    low = order[:, :block//2].reshape(-1, x.shape[1])
    pairs = [np.take_along_axis(data, index, axis=0) for data in (x, y) for index in (high, low)]
    paths = []
    for folded in [False, True]:
        for slope in SLOPES:
            odds = log_odds(*pairs, slope, folded)
            paths.append((np.log(2.) - np.logaddexp(0., -odds)).sum(axis=0))
    return logsumexp(paths, axis=0) - np.log(len(paths))


def conditional_pearson(x, y, n=489, k=10):
    xc, yc = x-x.mean(axis=0), y-y.mean(axis=0)
    r2 = (xc*yc).sum(axis=0)**2 / ((xc*xc).sum(axis=0)*(yc*yc).sum(axis=0))
    tail = betaincc(.5, (len(x)-2)/2, np.clip(r2, 0, 1))
    return binom.cdf(k-1, n-1, tail)


def asymptotic_upper(b=.3, n=489, k=10, cutoff=3.):
    s = np.sqrt((2+3*b*b)/(2+b*b))
    density_ratio = np.exp(.5*cutoff**2*(1-s**-2))/s
    return density_ratio*k/n + 2*norm.sf(cutoff/s)


def confirm():
    rng = np.random.default_rng(933024)
    outputs = []
    for _ in range(100):
        x = rng.normal(size=(4000, 100))
        y = .3 * rng.choice([-1., 1.], size=x.shape) * x + rng.laplace(size=x.shape)
        outputs.append(np.column_stack([true_evidence(x, y), conditional_pearson(x, y)]))
    values = np.vstack(outputs)
    eps = np.sqrt(np.log(40)/(2*len(values)))
    q = np.mean(values[:, 0] >= np.log(976.))
    pearson = values[:, 1].mean()
    lower, upper = max(0., q-eps-.05), min(1., pearson+eps)
    result = dict(panels=len(values), exceedances=int(round(len(values)*q)),
                  pearson_estimate=pearson, hoeffding=eps, paired_lower=lower, pearson_upper=upper,
                  ratio_lower=lower/upper, asymptotic_pearson_upper=asymptotic_upper(),
                  asymptotic_ratio_lower=1/asymptotic_upper())
    print(result)
    (OUT / "certificate.json").write_text(json.dumps(result, indent=2)+"\n")
    np.savetxt(OUT / "certificate_trials.csv", values, delimiter=",", fmt="%.12g",
               header="true_log_e,conditional_pearson_hit_probability", comments="")


if __name__ == "__main__":
    confirm()
