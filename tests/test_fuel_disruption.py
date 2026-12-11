import numpy as np
import pandas as pd
import pytest

pytest.importorskip("duckdb")
from openpyxl import Workbook

from experiments.extract_eia_mine_shipments import parse_receipts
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


def test_original_workbook_preserves_reported_mine_id_and_aggregates_heat():
    book = Workbook()
    sheet = book.active
    sheet.title = "Page 5 Fuel Receipts and Costs"
    sheet.append(["U.S. Energy Information Administration"])
    sheet.append(["Year", "Month", "Plant ID", "Coalmine MSHA ID", "Fuel Group", "Quantity",
                  "Average Heat Content"])
    sheet.append([2024, 2, 66, "0101247", "Coal", 100, 20])
    sheet.append([2024, 2, 66, 101247, "Coal", 1, 15])
    sheet.append([2024, 2, 66, None, "Coal", 1, 15])
    sheet.append([2024, 2, 66, 0, "Coal", 10_000, 15])
    sheet.append([2024, 2, 66, 101247, "Petroleum", 1000, 15])
    result = parse_receipts(book, 2024)
    assert result.to_dict("records") == [
        {"mine": 101247, "plant": 66, "date": pd.Timestamp("2024-02-01"), "heat": 2015}
    ]
