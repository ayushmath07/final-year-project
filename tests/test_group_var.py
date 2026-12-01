import numpy as np

from src.group_var import fit_group_var


def test_weighted_solver_against_least_squares_and_group_optimality():
    rng = np.random.default_rng(42)
    states = rng.normal(size=(220, 4))
    states[2:, 1] += 0.8 * states[:-2, 0]
    x = np.column_stack([states[1:-1], states[:-2]])
    y = states[2:]
    w = rng.uniform(0.1, 3, len(y))
    design = np.column_stack([np.ones(len(y)), x])
    root_w = np.sqrt(w[:, None])
    expected = np.linalg.lstsq(root_w * design, root_w * y, rcond=None)[0]
    for penalty in (0, 0.15):
        intercept, coef = fit_group_var(states, 2, penalty, w)
        beta = coef.transpose(0, 2, 1).reshape(8, 4)
        if penalty == 0:
            np.testing.assert_allclose(np.vstack([intercept, beta]), expected, atol=1e-6)
        residual = intercept + x @ beta - y
        gradient = (x.T @ (w[:, None] * residual) / w.sum()).reshape(2, 4, 4)
        for source, target in np.ndindex(4, 4):
            group = coef[:, target, source]
            grad = gradient[:, source, target]
            if source == target:
                np.testing.assert_allclose(grad, 0, atol=1e-6)
            elif np.linalg.norm(group) > 0:
                np.testing.assert_allclose(grad, -penalty * group / np.linalg.norm(group), atol=1e-6)
            else:
                assert np.linalg.norm(grad) <= penalty + 1e-6
