"""Small-system multivariate OLS baseline for Track B."""

import numpy as np


def fit_var(states: np.ndarray, lags: int) -> tuple[np.ndarray, np.ndarray]:
    """Return intercept and coefficients indexed by [lag - 1, target, source]."""
    states = np.asarray(states, dtype=float)
    if states.ndim != 2 or not states.shape[1] or not np.isfinite(states).all():
        raise ValueError("states must be a finite time-by-company matrix")
    if isinstance(lags, bool) or not isinstance(lags, (int, np.integer)) or lags < 1:
        raise ValueError("lags must be a positive integer")
    steps, companies = states.shape
    rows = steps - lags
    if rows <= 1 + companies * lags:
        raise ValueError("too few observations for the requested VAR")
    history = [states[lags - lag:steps - lag] for lag in range(1, lags + 1)]
    design = np.column_stack([np.ones(rows), *history])
    estimates, _, rank, _ = np.linalg.lstsq(design, states[lags:], rcond=None)
    if rank < design.shape[1]:
        raise ValueError("lagged predictors and intercept must have full column rank")
    coefficients = estimates[1:].reshape(lags, companies, companies).transpose(0, 2, 1)
    return estimates[0], coefficients
