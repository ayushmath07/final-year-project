"""Hold the graph and returns fixed while adding irrelevant event sources."""
import json

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from experiments.event_recovery_pilot import ROOT, simulate
from experiments.award_var import DEST, windows, accelerated


def run():
    cfg = json.loads((ROOT / 'configs/event_recovery_pilot.json').read_text())
    assert cfg["lags"] == 2
    rows = []
    for seed in range(1000, 1050):
        z, masks, pairs, truth = simulate(cfg, seed, True)
        rng = np.random.default_rng(seed+9999)
        # Nested independent calendars. No change to the price panel.
        noise = rng.random((len(z), 500)) < .02
        for sources in (-1, 0, 5, 20, 50, 100, 200, 500):
            active = masks["uniform"] if sources == -1 else (
                masks["aligned"] | windows(noise[:, :sources].any(axis=1)))
            weights = 1. + cfg["event_bonus"]*active
            norm, err, _ = accelerated(z, weights, cfg["penalty"], tol=1e-8)
            ap = average_precision_score(truth, norm.T[pairs])
            rows.append(dict(seed=seed, extra=sources, active=active.mean(),
                             constant=active.all() or not active.any(), ap=ap))
    f = pd.DataFrame(rows)
    DEST.mkdir(exist_ok=True)
    f.to_csv(DEST / 'sweep.csv', index=False)
    table = f.pivot(index='seed', columns='extra', values='ap')
    delta = table.sub(table[-1], axis=0)
    ix = np.random.default_rng(2493).integers(0, len(table), size=(10000, len(table)))
    lo, hi = np.quantile(delta.values[ix].mean(axis=1), [.025, .975], axis=0)
    summary = f.groupby("extra").agg(active=("active", "mean"), constant=("constant", "sum"),
                                    ap=("ap", "mean")).assign(gain=delta.mean(), low=lo, high=hi)
    summary.to_csv(DEST / "summary.csv", float_format="%.6f")
    print(summary.round(4))


if __name__ == "__main__":
    run()
