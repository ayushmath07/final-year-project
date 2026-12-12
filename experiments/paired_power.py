"""One true driver among 489 candidates, using the same paired paths as the filings."""
import numpy as np
import pandas as pd
from scipy.special import logsumexp

from experiments.paired_exposure import OUT, SLOPES, log_odds


def paired_matrix(x, y, length=20):
    """Consecutive equal blocks with every candidate getting its own calendar."""
    if length % 2 or len(x) % length:
        raise ValueError("Use complete even-sized blocks")
    blocks = x.reshape(-1, length, x.shape[1])
    order = np.argsort(np.abs(blocks), axis=1, kind="stable")
    idx = order + np.arange(len(blocks))[:, None, None]*length
    hi = idx[:, ::-1][:, :length//2].reshape(-1, x.shape[1])
    lo = idx[:, :length//2].reshape(-1, x.shape[1])
    a = np.take_along_axis(x, hi, axis=0)
    b = np.take_along_axis(x, lo, axis=0)
    return a, b, y[hi], y[lo]


def trial(x, y, truth, lengths):
    a, b, u, v = paired_matrix(x, y)
    logs = []
    for folded in (False, True):
        for slope in SLOPES:
            odds = log_odds(a, b, u, v, slope, folded)
            log_e = np.log(2.) - np.logaddexp(0., -odds)
            logs.append([log_e[:t//2].sum(axis=0) for t in lengths])
    scores = logsumexp(np.array(logs), axis=0) - np.log(len(logs))
    records = []
    for t, paired in zip(lengths, scores):
        xx = x[:t] - x[:t].mean(axis=0)
        yy = y[:t] - y[:t].mean()
        pearson = np.abs(yy @ xx) / np.sqrt(np.sum(yy**2)*np.sum(xx**2, axis=0))
        ranks = [1+np.flatnonzero(np.argsort(-s, kind="stable") == truth).item()
                 for s in (paired, pearson)]
        records.append([t, *ranks, paired[truth], int((paired >= np.log(489/.05)).sum())])
    return records


def main():
    rows = []
    for seed in range(80):
        rng = np.random.default_rng(72410+seed)
        x = rng.normal(size=(2000, 489))
        j = rng.integers(489)
        noise = rng.laplace(size=len(x))
        signs = rng.choice([-1., 1.], size=len(x))
        for name, shift in [("long", .3), ("folded", .3*signs), ("strong_folded", .9*signs)]:
            y = x[:, j]*shift + noise
            for record in trial(x, y, j, [240, 1000, 2000]):
                rows.append([seed, name, *record])
        if seed % 10 == 9:
            print("Completed", seed+1, flush=True)
    data = pd.DataFrame(rows, columns="seed channel sessions paired_rank pearson_rank log_e threshold_count".split())
    data.to_csv(OUT / "power.csv", index=False, lineterminator="\n", float_format="%.12g")
    print(data.assign(paired=data.paired_rank <= 10, pearson=data.pearson_rank <= 10)
          .groupby(["channel", "sessions"])[["paired", "pearson"]].sum())


if __name__ == "__main__":
    main()
