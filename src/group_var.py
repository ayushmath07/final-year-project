"""Weighted group-lasso VAR with an intercept and unpenalized own lags."""

import numpy as np


def fit_group_var(states, lags, penalty, weights=None):
    """Minimize weighted mean half-squared loss plus penalty per cross-firm lag group.

    Weights align with target rows states[lags:]. Return intercept and coefficients
    indexed by [lag - 1, target, source].
    """
    states = np.asarray(states, dtype=float)
    if states.ndim != 2 or not states.shape[1] or not np.isfinite(states).all():
        raise ValueError("expected finite time-by-company observations")
    if type(lags) is not int or not 0 < lags < len(states) - 1:
        raise ValueError("invalid lag count")
    if not np.isfinite(penalty) or penalty < 0:
        raise ValueError("expected a nonnegative finite penalty")
    y = states[lags:]
    x = np.column_stack([states[lags-i:-i] for i in range(1, lags+1)])
    w = np.ones(len(y)) if weights is None else np.asarray(weights, dtype=float)
    if w.shape != (len(y),) or not np.isfinite(w).all() or np.any(w < 0) or not w.any():
        raise ValueError("invalid target weights")
    w = w / w.sum()
    x_mean, y_mean = w @ x, w @ y
    x = x - x_mean
    gram = x.T @ (w[:, None] * x)
    cross = x.T @ (w[:, None] * (y - y_mean))
    lipschitz = np.linalg.eigvalsh(gram)[-1]
    beta = np.zeros_like(cross)
    if lipschitz > 0:
        for _ in range(10000):
            step = beta - (gram @ beta - cross) / lipschitz
            groups = step.reshape(lags, states.shape[1], states.shape[1])
            norms = np.linalg.norm(groups, axis=0)
            shrink = np.maximum(0, 1 - penalty / lipschitz / np.maximum(norms, 1e-300))
            np.fill_diagonal(shrink, 1)
            groups *= shrink
            change = np.linalg.norm(step - beta)
            beta = step
            if change * lipschitz <= 1e-8 * (1 + np.linalg.norm(cross)):
                break
        else:
            raise RuntimeError("group VAR failed to converge")
    return y_mean - x_mean @ beta, beta.reshape(lags, states.shape[1], -1).transpose(0, 2, 1)
