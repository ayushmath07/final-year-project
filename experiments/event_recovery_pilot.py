"""Paired synthetic pilot for the event-conditioning hypothesis."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.group_var import fit_group_var

ROOT = Path(__file__).resolve().parents[1]


def simulate(cfg, seed, localized):
    rng = np.random.default_rng(seed)
    n, t, lags = cfg["companies"], cfg["steps"], cfg["lags"]
    # Acyclic directed graph with two-step maximum delay and signed coefficients.
    target, source = np.tril_indices(n, -1)
    selected = rng.choice(len(source), cfg["edges"], replace=False)
    coeff = np.zeros((lags, n, n))
    coeff[rng.integers(lags, size=len(selected)), target[selected], source[selected]] = (
        rng.choice([-0.45, 0.45], len(selected))
    )
    events = rng.random(t) < cfg["event_probability"]
    innovations = rng.normal(size=(t, n))
    innovations[np.flatnonzero(events), rng.integers(n, size=events.sum())] += (
        rng.choice([-3, 3], events.sum())
    )
    active = np.zeros(t, dtype=bool)
    for delay in range(1, lags + 1):
        active[delay:] |= events[:-delay]
    states = innovations.copy()
    for time in range(lags, t):
        states[time] += 0.2 * states[time-1]
        if active[time] or not localized:
            for delay, matrix in enumerate(coeff, 1):
                states[time] += matrix @ states[time-delay]
    # Rotate target-row weights to preserve the exact distribution as a timing placebo.
    window = active[lags:]
    shifted = np.roll(window, rng.integers(len(window)//4, 3*len(window)//4))
    masks = {"uniform": np.zeros_like(window), "aligned": window, "shifted": shifted}
    pairs = ~np.eye(n, dtype=bool)
    truth = np.any(coeff != 0, axis=0)[pairs]
    return states, masks, pairs, truth


def trial(cfg, seed, localized):
    states, masks, pairs, truth = simulate(cfg, seed, localized)
    lags = cfg["lags"]
    scores = {}
    for method, mask in masks.items():
        _, fitted = fit_group_var(states, lags, cfg["penalty"], 1 + cfg["event_bonus"] * mask)
        scores[method] = average_precision_score(truth, np.linalg.norm(fitted, axis=0)[pairs])
    return scores


def main():
    cfg = json.loads((ROOT / "configs/event_recovery_pilot.json").read_text())
    rows = []
    for regime in ("localized", "constant"):
        for seed in range(cfg["seeds"]):
            scores = trial(cfg, seed, regime == "localized")
            rows.append(dict(regime=regime, seed=seed, **scores))
    frame = pd.DataFrame(rows)
    output = ROOT / "reports/research"
    output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output / "event_recovery_pilot.csv", index=False)
    for regime, group in frame.groupby("regime"):
        print(regime, group[["uniform", "aligned", "shifted"]].mean().round(4).to_dict())
        rng = np.random.default_rng(2026)
        for control in ("uniform", "shifted"):
            delta = (group.aligned - group[control]).to_numpy()
            means = rng.choice(delta, size=(10000, len(delta))).mean(axis=1)
            print("aligned minus", control, delta.mean(), np.quantile(means, [0.025, 0.975]))


if __name__ == "__main__":
    main()
