import numpy as np
import pytest

from experiments.run_var_foundation import run
from src.directed_var import fit_var


def test_directed_delay_and_reverse_control():
    result = run()
    np.testing.assert_allclose(result["estimated_forward_lags"], [0, -0.7], atol=0.08)
    np.testing.assert_allclose(result["estimated_reverse_lags"], 0, atol=0.08)
    assert result["estimated_forward_delay"] == 2


def test_nonidentifiable_designs():
    with pytest.raises(ValueError, match="too few"):
        fit_var(np.ones((6, 2)), 2)
    with pytest.raises(ValueError, match="rank"):
        fit_var(np.ones((60, 2)), 2)
