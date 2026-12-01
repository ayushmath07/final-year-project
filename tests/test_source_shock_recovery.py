import json

import numpy as np

from experiments.source_shock_recovery import ROOT, response_window, simulate


def test_observed_dates_only_mark_later_in_range_rows():
    dates = np.array([-1, 0, 0, 4, 6])
    assert response_window(dates, 6, 2).tolist() == [False, True, True, False, False, True]


def test_paired_strengths_share_graph_and_event_records():
    cfg = json.loads((ROOT / "configs/source_shock_recovery.json").read_text())
    weak, truth, records = simulate(cfg, 102, 0.25)
    strong, other_truth, other_records = simulate(cfg, 102, 0.45)
    assert truth.sum() == cfg["edges"]
    np.testing.assert_array_equal(other_truth, truth)
    for key in records:
        np.testing.assert_array_equal(records[key], other_records[key])
    assert np.isin(records["incomplete"], records["jitter"]).all()
    assert weak["adjusted"].shape == (cfg["steps"], cfg["companies"])
    assert not np.allclose(weak["raw"], strong["raw"])
