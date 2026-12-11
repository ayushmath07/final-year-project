import numpy as np
import pandas as pd
import pytest

pytest.importorskip("duckdb")
from experiments.fuel_disruption import exposure_bounds, production_collapses, select_orders


def test_exposure_bounds_allow_substitution_and_report_infeasibility():
    low, high = exposure_bounds(np.array([0., .2, .8]), .5, .15, .05)
    np.testing.assert_allclose(low, [0., .3, 1.5])
    np.testing.assert_allclose(high, [.4, .8, 1.])
    assert low[2] > high[2]


def test_event_spacing_uses_previous_eligible_order_outside_study_window():
    orders = pd.DataFrame({
        "mine": [1, 1, 1, 2], "issued": pd.to_datetime(
            ["2019-10-01", "2020-12-01", "2021-01-01", "2021-01-02"]),
        "days": [30, 14, 35, 14],
    })
    assert select_orders(orders, 2021, 2024).index.tolist() == [3]


def test_production_collapse_needs_a_reported_value_and_positive_reference():
    index = pd.period_range("2019Q1", "2021Q4", freq="Q")
    panel = pd.DataFrame(200_000., index=index, columns=[1, 2, 3])
    panel.loc["2021Q1", :] = [0, np.nan, 0]
    panel.loc["2020Q1", 3] = 0
    selected = production_collapses(panel, 2021, 2021)
    assert selected.mine.tolist() == [1]
    assert selected.issued.tolist() == [pd.Timestamp("2021-01-01")]
