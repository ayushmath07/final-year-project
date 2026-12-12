import numpy as np
import pandas as pd
from experiments.flow_rank import panels, score, pearson, read


def test_singletons_and_repeated_support():
    x = np.array([[1.,0,0,0],[0,1.,2.,0]])
    y = x.copy()
    s = score(x,y)
    np.testing.assert_allclose(s["pearson"].diagonal(),1)
    assert s["repeat"][0,0] == 0
    assert s["repeat"][1,1] > 0
    assert s["repeat"][1,0] == 0
    assert s["two_days"][0,0] < 0
    np.testing.assert_allclose(score(7*x,7*y)["repeat"],s["repeat"])
    np.testing.assert_allclose(pearson(x,y), abs(np.corrcoef(x,y)[:2,2:]))


def test_ledger_rewiring_cannot_change_equal_margins():
    df = pd.DataFrame(dict(date=["2021-02-03"]*2, buyer=["x","y"],
                           vendor=["a","b"],amount=[100,100]))
    new = df.assign(vendor=["b","a"])
    for (a,b),(c,d) in zip(panels(df,2021),panels(new,2021)):
        np.testing.assert_array_equal(a,c)
        np.testing.assert_array_equal(b,d)


def test_primary_budget_and_evidence():
    for year in (2021,2023,2025):
        keys = ["buyer","vendor"]
        activity = read(f"flows_{year}_12")
        future = read(f"flows_{year+1}_6")
        assert activity.date.max() < future.date.min()
        f = read(f"leaders_{year}")
        assert not f.duplicated(["method"]+keys).any()
        assert (f.buyer!=f.vendor).all()
        assert (f[f["rank"]<=100].groupby("method").size()==100).all()
        pairs = set(zip(future.buyer,future.vendor))
        check = read(f"evaluation_{year}")
        pd.testing.assert_frame_equal(f,check[f.columns])
        assert check.hit.tolist() == [p in pairs for p in zip(f.buyer,f.vendor)]
