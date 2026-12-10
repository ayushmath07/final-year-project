import numpy as np
import pandas as pd

from src.link_screen import price_residuals, rank_candidates


def test_prices_after_end_cannot_change_ranks():
    dates = pd.bdate_range("2024-01-01","2025-08-01")
    rng = np.random.default_rng(321)
    prices = pd.DataFrame(100*np.exp(rng.normal(0,.01,(len(dates),4)).cumsum(axis=0)),
                          index=dates,columns=["SPY","ORIGIN","A","B"])
    def screen():
        return rank_candidates(price_residuals(prices,"SPY","2025-01-01","2025-06-30"),"ORIGIN")
    expected = screen()
    prices.loc["2025-07":,"A"] *= 100
    pd.testing.assert_frame_equal(expected,screen())
    assert set(expected.index) == {"A","B"}


def test_missing_price_removes_both_adjacent_returns():
    dates = pd.bdate_range("2024-01-01","2025-01-15")
    rng = np.random.default_rng(5)
    prices = pd.DataFrame(np.exp(rng.normal(0,.01,(len(dates),2)).cumsum(axis=0)),
                          index=dates,columns=["SPY","A"])
    prices.loc["2025-01-06","A"] = np.nan
    sample = price_residuals(prices,"SPY","2025-01-01","2025-01-15")
    assert sample.loc["2025-01-06":"2025-01-07","A"].isna().all()


def test_cli_correlation_methods_match_frozen_scores_with_ties_and_gaps():
    rng = np.random.default_rng(17)
    sample = pd.DataFrame(rng.normal(size=(120, 4)), columns=["Z", "X", "O", "B"])
    sample.loc[5:9, "X"] = np.nan
    sample.loc[7, "O"] = 12
    sample["A"] = sample["Z"]
    clipped = sample.clip(-8, 8)
    for method in ("pearson", "spearman"):
        result = rank_candidates(sample, "O", method)
        expected = clipped.corr(method=method)["O"].drop("O").abs().sort_index()
        np.testing.assert_allclose(result.score, expected[result.index])
        assert result.index.tolist() == expected.sort_values(ascending=False, kind="stable").index.tolist()
