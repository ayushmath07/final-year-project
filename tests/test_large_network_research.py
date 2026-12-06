import numpy as np
import pandas as pd
import pytest

pytest.importorskip("duckdb")
from experiments.incremental_shock_response import tail_scores
from experiments.large_network import scores
from experiments.reference_factor_recovery import factor_scores, standard_residual
from experiments.supplier_replication import profiles


def test_signed_shocks_point_from_origin_to_responder():
    frame = pd.DataFrame({"origin":[0,3,0,0,-3,0,0],"target":[0,0,1,0,0,-1,0]})
    lagged = scores(frame,threshold=2,horizon=1,start=1)
    assert np.isclose(lagged.loc["origin","target"],2/7)
    assert lagged.loc["target","origin"] == 0
    assert scores(frame,2,1,0).loc["origin","target"] == 0
    frame.loc[2,"target"] = np.nan
    assert np.isclose(scores(frame,2,1,1).loc["origin","target"],1/6)


def test_bootstrap_samples_actual_lagged_pairs():
    frame = pd.DataFrame({"origin":[0,3,0,0,-3,0,0],"target":[0,0,1,0,0,-1,0]})
    result = profiles(frame,"origin",np.array([2,5,5]))
    assert np.isclose(result.loc["target","lag"],3/8)


def test_incremental_shock_score_recovers_planted_nonlinear_delay():
    rng = np.random.default_rng(2026)
    origin = pd.Series(rng.normal(size=3000))
    excess = np.sign(origin) * (origin.abs() - 2).clip(lower=0)
    noise = rng.normal(0, 0.25, len(origin))
    sample = pd.DataFrame({
        "origin": origin,
        "linear": 0.7 * origin + noise,
        "linear_lag": 0.8 * origin.shift() + 0.2 * origin + noise,
        "instant_tail": 2 * excess + noise,
        "delayed_tail": 2 * excess.shift() + 0.2 * origin + noise,
    })

    instant = tail_scores(sample, "origin", 0)
    delayed = tail_scores(sample, "origin", 1)
    assert instant.idxmax() == "instant_tail"
    assert delayed.idxmax() == "delayed_tail"
    assert instant.linear < 0.05 < instant.instant_tail
    assert delayed.linear_lag < 0.05 < delayed.delayed_tail

    sample["origin"] = origin.clip(-1, 1)
    assert tail_scores(sample, "origin", 0).eq(0).all()


def test_reference_factor_fit_uses_only_calibration_observations():
    rng = np.random.default_rng(72)
    shared = rng.normal(size=270)
    reference = pd.DataFrame(shared[:, None] + rng.normal(0, 0.1, (270, 14)))
    calibration = np.arange(len(reference)) < 240
    factors = factor_scores(reference, calibration, 1)
    outcome = pd.Series(2 * shared + rng.normal(0, 0.2, len(shared)))
    residual = standard_residual(outcome, factors, calibration)
    assert abs(np.corrcoef(shared[240:], residual[240:])[0, 1]) < 0.30

    shifted = reference.copy()
    shifted.iloc[-1, :8] += 10_000
    later_factors = factor_scores(shifted, calibration, 1)
    np.testing.assert_allclose(factors[:-1], later_factors[:-1])
    assert not np.allclose(factors[-1], later_factors[-1])
