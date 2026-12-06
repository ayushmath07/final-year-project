import numpy as np
import pandas as pd
import pytest

pytest.importorskip("duckdb")

from experiments.correlation_review import (
    direct_scores, event_only, fast_correlation, ordinal, residual_panels,
    shortlist_ranks, split_blocks,
)


def test_vectorized_correlations_preserve_pairwise_missing_observations():
    rng = np.random.default_rng(15)
    sample = pd.DataFrame(rng.normal(size=(120,5)), columns=["O","A","B","C","D"])
    sample.loc[3:12,"O"] = np.nan
    sample.loc[20:35,"B"] = np.nan
    expected = sample.corrwith(sample.O).abs().drop("O")
    np.testing.assert_allclose(fast_correlation(sample,"O"), expected, atol=1e-14)
    np.testing.assert_allclose(event_only(sample,"O"), direct_scores(sample,"O").event)


def test_gate_membership_cannot_be_changed_by_ranking_returns():
    selection = pd.Series({"A":3.,"B":2.,"C":1.})
    ranking = pd.Series({"A":1.,"B":2.,"C":100.})
    result = shortlist_ranks(selection,ranking,2)
    assert result.to_dict() == {"A":2,"B":1,"C":4}
    reverse = shortlist_ranks(selection,-ranking,2)
    assert set(result.index[result.le(2)]) == set(reverse.index[reverse.le(2)])
    assert ordinal(pd.Series({"B":1.,"A":1.})).to_dict() == {"B":2,"A":1}


def test_gap_and_calibration_do_not_reuse_future_observations():
    dates = pd.bdate_range("2024-01-01","2026-12-31")
    rng = np.random.default_rng(24)
    prices = pd.DataFrame(100*np.exp(rng.normal(0,.01,(len(dates),3)).cumsum(axis=0)),
                          index=dates,columns=["SPY","O","A"])
    expected = residual_panels(pd.concat({"adj_close":prices},axis=1))[2025]
    prices.loc["2025-07":,"A"] *= 10
    changed = residual_panels(pd.concat({"adj_close":prices},axis=1))[2025]
    pd.testing.assert_frame_equal(expected.loc[:"2025-06"],changed.loc[:"2025-06"])
    a,b = split_blocks(expected.loc["2025"])
    assert a.index.intersection(b.index).empty
    assert len(expected.loc["2025"]) - len(a)-len(b) == 5
