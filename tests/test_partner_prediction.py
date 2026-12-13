from itertools import combinations, product

import numpy as np
import pytest

from src.bridge_pairs import bridge_counts, bridge_scores
from experiments.partner_rank import YEARS, METHODS, locked, shortlist


def test_bridge_counts_on_all_three_by_three_graphs():
    for graph in product((False,True),repeat=9):
        a = np.array(graph).reshape(3,3)
        paths,pairs = bridge_counts(a)
        for i,j in zip(*np.where(~a)):
            witnesses = [(u,b) for u in range(3) for b in range(3)
                         if a[i,u] and a[b,u] and a[b,j]]
            assert paths[i,j]==len(witnesses)
            assert pairs[i,j]==sum(u!=v and b!=c for (u,b),(v,c) in combinations(witnesses,2))


def test_equal_counts_different_resilience_and_zero_pearson():
    x,y = np.array([1,1,0,0]),np.array([0,1,1,0])
    assert (x-x.mean())@(y-y.mean())==0.
    a = np.array([[1,1,0],[1,0,1],[0,1,1]])
    b = np.array([[1,1,0],[1,1,1],[0,0,1]])
    assert [m[0,2] for m in bridge_counts(a)]==[2,1]
    assert [m[0,2] for m in bridge_counts(b)]==[2,0]
    assert bridge_scores(a)["bridge"][0,2]>bridge_scores(b)["bridge"][0,2]
    with pytest.raises(ValueError):
        bridge_counts(a*2)


def test_equal_score_boundary_keeps_all_ties_and_respects_exclusions():
    valid = np.array([[False,True,True],[True,True,False]])
    data = np.array([[8,1.,2],[1.,.5,1.]])
    out = shortlist(2021,"test",data,valid,np.array(["a","b"]),np.array(["u","v","w"]),2)
    assert out.score.tolist()==[2,1,1]
    assert out.vendor.tolist()==["w","v","u"]


def test_published_partner_predictions():
    total = 0
    for year in YEARS:
        base,frame,buyers,vendors = locked(year)
        assert set(frame.method)==set(METHODS)
        assert frame.groupby("method").size().min()>=500
        assert not set(zip(frame.buyer,frame.vendor))&set(zip(base.buyer,base.vendor))
        total += frame.candidates.iloc[0]
    assert total==3369788
