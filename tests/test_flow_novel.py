import numpy as np
import pandas as pd

from experiments.flow_novel import DEST, KEY, incidence, paths, read, select


def test_missing_endpoints_and_repeats():
    edges = pd.DataFrame({"buyer":["a","a","b","b","a","c","b"],
                          "vendor":["x","x","x","y","a","y","z"]})
    base = incidence(edges, ["a","b"], ["x","y","a"])
    assert base.tolist() == [[True,False,False], [True,True,False]]
    assert paths(base)[0,1] == 1


def test_rerank_with_ties_and_insufficient_support():
    valid = np.array([[False,True],[True,True]])
    values = np.array([[10.,1.],[2.,1.]])
    chosen, fixed, tied = select(values,valid,2)
    assert values[chosen].tolist() == [2.,1.]
    assert values[fixed].tolist() == [2.]
    assert len(tied[0]) == 2
    assert select(-values,valid,2) is None


def test_all_recorded_slots_against_source():
    checks = pd.read_csv(DEST/"checks.csv.gz")
    results = pd.read_csv(DEST/"results.csv")
    assert results.filled.all()
    assert not results.duplicated(["year","method","k"]).any()
    for year, rows in checks.groupby("year"):
        old = pd.MultiIndex.from_frame(read(f"flows_{year}_12")[KEY])
        future = read(f"flows_{year+1}_6")
        new = pd.MultiIndex.from_frame(future[KEY])
        pairs = pd.MultiIndex.from_frame(rows[KEY])
        assert not pairs.isin(old).any() and not rows.buyer.eq(rows.vendor).any()
        assert (pairs.isin(new) == rows.hit).all()
        assert len(rows) == results.loc[results.year == year,"k"].sum()
        for r in results[results.year == year].itertuples():
            block = rows[(rows.method == r.method) & (rows.k == r.k)]
            assert not block.duplicated(KEY).any()
            assert block["rank"].tolist() == list(range(1,r.k+1))
            assert r.tie_min <= r.hits == block.hit.sum() <= r.tie_max
