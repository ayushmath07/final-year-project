"""Controlled diagnostics for the six hypotheses using known network support."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.group_var import fit_group_var
from src.baselines import granger_scores, max_lagged_correlation_scores
from src.response_score import build_srcs_matrix

OUT = Path(__file__).resolve().parents[1] / "reports/research/large_network"


def event_scores(x, tags, horizon=2):
    signed = np.sign(x) * tags
    response = np.stack([signed[:-lag].T @ x[lag:] for lag in range(1, horizon+1)])
    return response / (tags.sum(axis=0)[None,:,None] + 5)


def trial(seed, regime):
    rng = np.random.default_rng(seed)
    n, t = 12, 450
    if regime == "short_history":
        t = 150
    if regime == "larger_graph":
        n = 30
    edges = 24 if regime == "dense" else 12
    pairs = np.stack(np.triu_indices(n,1), axis=1)
    source, target = pairs[rng.choice(len(pairs),edges,replace=False)].T
    delays = rng.integers(1,3,edges)
    if regime == "long_delay":
        delays[:] = 4
    effect = rng.choice([-1,1],edges) * (0.22 if regime == "weak" else 0.65)
    event = rng.random((t,n)) < (0.012 if regime == "few_events" else 0.08)
    if regime == "overlap":
        event = np.broadcast_to(event[:, :1], (t,n)).copy()
    if regime == "unshocked":
        event[:,::2] = False
    x = rng.normal(size=(t,n))
    if regime == "heavy_noise":
        x = rng.standard_t(3, size=(t,n)) / np.sqrt(3)
    x += event * rng.choice([-3.,3.],size=(t,n))
    for time in range(4,t):
        x[time] += 0.15*x[time-1]
        past = time-delays
        np.add.at(x[time], target, effect*event[past,source]*x[past,source])
        if regime == "reciprocal":
            np.add.at(x[time], source, 0.9*effect*event[past,target]*x[past,target])
    if regime == "omitted_factor":
        x += np.outer(rng.normal(size=t),rng.uniform(.5,1.5,n))
    tags = event.copy()
    if regime == "corrupt_dates":
        tags = np.roll(tags,1,axis=0) & (rng.random(tags.shape) > .3)
    truth = np.zeros((n,n), bool)
    truth[source,target] = True
    if regime == "reciprocal":
        truth[target,source] = True
    mask = ~np.eye(n,dtype=bool)
    def ap(s):
        return average_precision_score(truth[mask],s[mask])
    lag_scores = event_scores(x,tags)
    source_score = np.linalg.norm(lag_scores, axis=0)
    direction = source_score[source,target] - source_score[target,source]
    global_tags = np.broadcast_to(tags.any(axis=1)[:,None],tags.shape)
    _, var = fit_group_var(x,2,0.06)
    # Resample valid within-block lag products only; no artificial block-boundary lags.
    chunks = np.array_split(np.arange(t),15)
    counts = np.array([tags[idx].sum(axis=0) for idx in chunks])
    products = np.array([event_scores(x[idx],tags[idx])*(counts[i][None,:,None]+5)
                         for i,idx in enumerate(chunks)])
    votes = np.zeros((n,n))
    for _ in range(60):
        draw = rng.integers(len(chunks),size=len(chunks))
        norm = np.linalg.norm(products[draw].sum(axis=0)/(counts[draw].sum(axis=0)[None,:,None]+5),axis=0)
        np.fill_diagonal(norm,-np.inf)
        # Fixed selection budget across densities.
        votes.flat[np.argsort(norm,axis=None)[-n:]] += 1
    extra = {}
    if regime in ("base","weak"):
        observations = [(int(i),int(j),x[i,j]) for i,j in zip(*np.nonzero(tags))]
        for name, baseline in [("phase_a",build_srcs_matrix(x,observations,2)),
                               ("lag_correlation",max_lagged_correlation_scores(x,2)),
                               ("pair_granger",granger_scores(x,2))]:
            # The prototype scores unordered pairs. Compare all methods on skeleton recovery.
            upper = np.triu_indices(n,1)
            extra[name+"_skeleton_ap"] = average_precision_score((truth|truth.T)[upper],baseline[upper])
        extra["source_skeleton_ap"] = average_precision_score((truth|truth.T)[upper],
                                                 np.maximum(source_score,source_score.T)[upper])
    return dict(**extra,seed=seed,regime=regime,events_per_firm=tags.sum()/n,source_ap=ap(source_score),
                inferred_event_ap=ap(np.linalg.norm(event_scores(x,abs(x)>2),axis=0)),
                shuffled_identity_ap=ap(np.linalg.norm(event_scores(x,np.roll(tags,1,axis=1)),axis=0)),
                global_ap=ap(np.linalg.norm(event_scores(x,global_tags),axis=0)),
                correlation_ap=ap(abs(np.corrcoef(x.T))),var_ap=ap(np.linalg.norm(var,axis=0).T),
                direction_accuracy=np.mean((direction>0)+.5*(direction==0)),
                true_edge_delay_accuracy=np.mean(np.argmax(abs(lag_scores[:,source,target]),axis=0)+1==delays),
                stability_ap=ap(votes),mean_true_stability=votes[truth].mean()/60,
                mean_absent_stability=votes[mask & ~truth].mean()/60)


if __name__ == "__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    results = [trial(seed,regime) for regime in ("base","dense","weak","few_events","unshocked",
               "heavy_noise","omitted_factor","long_delay","corrupt_dates","overlap","reciprocal",
               "short_history","larger_graph")
               for seed in range(2000,2020)]
    df = pd.DataFrame(results)
    df.to_csv(OUT/"recovery_diagnostics.csv",index=False)
    print(df.groupby("regime").mean().round(3).to_string())
