import numpy as np
import pandas as pd
import pytest

pytest.importorskip("duckdb")
from experiments.large_network import scores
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
