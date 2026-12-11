from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("duckdb")
from experiments.subaward_evidence import legal_key, resolve
from experiments.subaward_rankings import pearson, predictive_scale


def test_cross_block_scale_score_rewards_reproducible_scale_changes():
    # Each column is a candidate. Only the first has different group scales.
    count = np.array([[100., 100.]])
    first = [(count, count), (count, np.array([[400., 100.]]))]
    expected_gain = predictive_scale(first, first)
    assert expected_gain[0, 0] > .10
    assert expected_gain[0, 1] == pytest.approx(0)
    assert predictive_scale(first, list(reversed(first)))[0, 0] < 0


def test_pearson_uses_matching_observations_for_each_pair():
    x = np.array([[1, 2], [2, 0], [np.nan, 4], [4, 3], [5, 3]])
    y = np.array([[0, 1], [4, np.nan], [1, 3], [2, 1], [5, 9]])
    expected = pd.DataFrame(np.column_stack([x, y])).corr().abs().iloc[:2, 2:]
    np.testing.assert_allclose(pearson(x, y), expected)


def test_owner_changes_follow_documented_dates():
    name = "Example Industries"
    before = SimpleNamespace(first_date="2024-01-01", last_date="2025-10-05",
                             ticker="FIRST", source="https://example.com/first")
    after = SimpleNamespace(first_date="2025-10-07", last_date="2025-12-31",
                            ticker="SECOND", source="https://example.com/second")
    entries = {legal_key(name): [before, after]}
    assert resolve(entries, "Example Industries, Inc.", "2025-10-05") == (before.ticker, before.source)
    assert resolve(entries, name, "2025-10-06") == ("", "")
    assert resolve(entries, name, "2025-10-07") == (after.ticker, after.source)
