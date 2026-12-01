"""Reproduce a two-company directed VAR(2) recovery check."""

import json

import numpy as np

from src.directed_var import fit_var


def run(seed: int = 13) -> dict:
    steps = 2000
    rng = np.random.default_rng(seed)
    states = rng.normal(size=(steps, 2))
    # Company 0 is white noise. Its signed effect on company 1 arrives two steps later.
    states[2:, 1] -= 0.7 * states[:-2, 0]
    _, coefficients = fit_var(states, lags=2)
    forward = coefficients[:, 1, 0]
    return {
        "experiment_id": f"foundation_var2_seed{seed}",
        "steps": steps,
        "seed": seed,
        "true_forward_lags": [0.0, -0.7],
        "estimated_forward_lags": forward.tolist(),
        "estimated_reverse_lags": coefficients[:, 0, 1].tolist(),
        "estimated_forward_delay": int(np.argmax(np.abs(forward))) + 1,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
