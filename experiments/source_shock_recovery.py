"""Development-locked comparison under source-specific propagation and noisy dates."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.group_var import fit_group_var

ROOT = Path(__file__).resolve().parents[1]


def simulate(cfg, seed, strength):
    rng = np.random.default_rng(seed)
    n, lags = cfg["companies"], cfg["lags"]
    calibration = cfg["calibration_steps"]
    total = calibration + cfg["steps"]
    targets, sources = np.tril_indices(n, -1)
    edges = rng.choice(len(sources), cfg["edges"], replace=False)
    matrices = np.zeros((lags, n, n))
    matrices[rng.integers(lags, size=len(edges)), targets[edges], sources[edges]] = (
        strength * rng.choice([-1, 1], len(edges))
    )
    dates = np.flatnonzero(rng.random(total) < cfg["event_probability"])
    shocked = np.zeros((total, n), dtype=bool)
    shocked[dates, rng.integers(n, size=len(dates))] = True
    states = rng.normal(size=(total, n))
    states[shocked] += rng.choice([-3, 3], len(dates))
    for t in range(lags, total):
        states[t] += 0.2 * states[t-1]
        for delay, matrix in enumerate(matrices, 1):
            states[t] += matrix @ (shocked[t-delay] * states[t-delay])
    factor = rng.normal(size=total)
    for t in range(1, total):
        factor[t] += 0.7 * factor[t-1]
    raw = states + np.outer(factor, rng.uniform(0.6, 1.4, n))
    design = np.column_stack([np.ones(total), factor])
    loadings = np.linalg.lstsq(design[:calibration], raw[:calibration], rcond=None)[0]
    views = {"raw": raw[calibration:],
             "adjusted": raw[calibration:] - design[calibration:] @ loadings}
    dates = dates[dates >= calibration] - calibration
    jitter = rng.integers(-1, 2, len(dates))
    retained = rng.random(len(dates)) >= cfg["missing_probability"]
    records = {"exact": dates, "jitter": dates + jitter, "incomplete": (dates + jitter)[retained]}
    truth = np.any(matrices != 0, axis=0)
    return views, truth, records


def response_window(dates, steps, window):
    dates = dates[(dates >= 0) & (dates < steps)]
    mask = np.zeros(steps, dtype=bool)
    for delay in range(1, window + 1):
        indices = dates + delay
        mask[indices[indices < steps]] = True
    return mask


def score(data, truth, cfg, penalty, mask):
    weights = 1 + cfg["event_bonus"] * mask[cfg["lags"]:]
    _, fitted = fit_group_var(data, cfg["lags"], penalty, weights)
    pairs = ~np.eye(len(truth), dtype=bool)
    return average_precision_score(truth[pairs], np.linalg.norm(fitted, axis=0)[pairs])


def tune(cfg):
    # Select on adjusted observations, pooling both strengths and all date qualities.
    rows = []
    for seed in range(*cfg["development_seeds"]):
        for strength in cfg["strengths"]:
            views, truth, records = simulate(cfg, seed, strength)
            for penalty in cfg["penalties"]:
                for window in [0, *cfg["windows"]]:
                    masks = [response_window(dates, cfg["steps"], window)
                             for dates in records.values()]
                    scores = [score(views["adjusted"], truth, cfg, penalty, m)
                              for m in (masks if window else masks[:1])]
                    rows.append((penalty, window, np.mean(scores)))
    dev = pd.DataFrame(rows, columns=["penalty", "window", "mean_ap"])
    means = dev.groupby(["penalty", "window"], as_index=False).mean()
    uniform = means[means.window == 0]
    weighted = means[means.window > 0]
    return means, uniform.loc[uniform.mean_ap.idxmax()], weighted.loc[weighted.mean_ap.idxmax()]


def evaluate(cfg, uniform, weighted):
    rows = []
    for seed in range(*cfg["evaluation_seeds"]):
        for strength in cfg["strengths"]:
            views, truth, records = simulate(cfg, seed, strength)
            for view, data in views.items():
                base = score(data, truth, cfg, uniform.penalty, np.zeros(len(data)))
                for quality, dates in records.items():
                    mask = response_window(dates, len(data), int(weighted.window))
                    aligned = score(data, truth, cfg, weighted.penalty, mask)
                    # Shift only usable response rows to preserve their exact weight sum.
                    placebo = mask.copy()
                    usable = mask[cfg["lags"]:]
                    placebo[cfg["lags"]:] = np.roll(usable, len(usable)//2)
                    shifted = score(data, truth, cfg, weighted.penalty, placebo)
                    rows.append((seed, strength, view, quality, base, aligned, shifted))
    return pd.DataFrame(rows, columns=["seed", "strength", "view", "dates", "uniform",
                                       "aligned", "shifted"])


def main():
    cfg = json.loads((ROOT / "configs/source_shock_recovery.json").read_text())
    if set(range(*cfg["development_seeds"])) & set(range(*cfg["evaluation_seeds"])):
        raise ValueError("development and evaluation seeds must be disjoint")
    output = ROOT / "reports/research"
    dev, uniform, weighted = tune(cfg)
    print("Selected uniform and weighted settings", uniform.to_dict(), weighted.to_dict())
    dev.to_csv(output / "source_shock_development.csv", index=False)
    results = evaluate(cfg, uniform, weighted)
    results.to_csv(output / "source_shock_evaluation.csv", index=False)
    summary = []
    for keys, group in results.groupby(["strength", "view", "dates"]):
        row = dict(zip(["strength", "view", "dates"], keys))
        row.update(group[["uniform", "aligned", "shifted"]].mean().to_dict())
        for control in ("uniform", "shifted"):
            delta = (group.aligned - group[control]).to_numpy()
            means = np.random.default_rng(2026).choice(delta, (10000, len(delta))).mean(axis=1)
            row[f"gain_vs_{control}"] = delta.mean()
            row[f"low_vs_{control}"], row[f"high_vs_{control}"] = np.quantile(means, [.025, .975])
        summary.append(row)
    table = pd.DataFrame(summary)
    table.to_csv(output / "source_shock_summary.csv", index=False)
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
