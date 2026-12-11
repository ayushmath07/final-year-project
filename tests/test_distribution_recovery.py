import numpy as np
import pytest

pytest.importorskip("duckdb")
from experiments.distribution_recovery import cdf_contrasts, replicated_score


def test_cdf_compares_next_session_and_ignores_missing_responses():
    origins = np.r_[np.tile([0, -3, 0, 3], 5), 0][:, None]
    next_return = np.r_[0.0, np.tile([0, -2, 0, 2], 5)][:, None]
    next_return[[1, 2]] = np.nan
    contrasts = cdf_contrasts(origins, next_return, np.array([[.5], [2.]]),
                              np.array([[-1.], [1.]]))
    np.testing.assert_allclose(contrasts, [[[4/9, -5/9]]])
    np.testing.assert_allclose(replicated_score(contrasts, contrasts), [[41/162]])
