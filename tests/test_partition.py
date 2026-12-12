from itertools import product

import numpy as np
import pandas as pd
import pytest

from src.basket_partition import assignment_bounds, discrepancies, dual, recover, objective
from experiments.partition_evidence import locked, resolve, evaluate
from experiments.partition_rank import replay, lock_digest
from experiments.partition_audit import assignments, sensitivity
from experiments.partition_proofs import verify


def test_exact_growth_cancels_independent_of_units():
    rng = np.random.default_rng(23)
    x = np.exp(rng.normal(0,.02,(25,6)).cumsum(0))
    y = np.column_stack([(x[:,i:i+3]/x[0,i:i+3]).sum(1) for i in [0,3]])
    a = discrepancies(x,y,[(0,24,0)])
    assert objective(a,[0,0,0,1,1,1]) < 1e-12
    np.testing.assert_allclose(a,discrepancies(x*np.arange(1,7),y*10,[(0,24,0)]),atol=1e-12)
    guess,_,_,report = recover(a,draws=2)
    assert guess.tolist()==[0,0,0,1,1,1]
    assert report["lower"]<1e-8


def test_optimization_bracket_by_exhaustion_and_gradient():
    rng = np.random.default_rng(11)
    a = rng.normal(size=(3,6,8))
    _,_,_,report = recover(a,draws=3)
    exact = min(objective(a,v) for v in product(range(3),repeat=6))
    assert report["lower"]<=exact+1e-8<=report["upper"]+1e-8
    assert all(run["final"]<=run["initial"]+1e-8 for run in report["runs"])
    z = rng.uniform(-.7,.7,size=24)
    d = rng.normal(size=24)
    difference = (dual(a,z+d*1e-6,.05)[0]-dual(a,z-d*1e-6,.05)[0])/2e-6
    assert difference==pytest.approx(dual(a,z,.05)[1]@d,abs=1e-7)


def test_identity_fallback_and_conflicts():
    stock = pd.DataFrame(dict(ticker=["A","B"],security_hash=["a","b"],isin_hash=["x","y"]))
    source = pd.DataFrame(dict(id=[1,2,3],security_hash=["a","",""],isin_hash=["x","y","unknown"]))
    assert resolve(source,stock).match.tolist()==["primary","fallback","unmatched"]
    source.loc[0,"isin_hash"]="y"
    with pytest.raises(ValueError):
        resolve(source,stock)


def test_blind_lock():
    _,_,scores = locked()
    assert len(scores)==10802
    assert scores.groupby(["family","ticker"]).joint_member.sum().eq(1).all()
    replay()


def test_original_lock_survives_git_line_endings(tmp_path):
    for suffix in ("csv","json","npy"):
        path = tmp_path/("file."+suffix)
        path.write_bytes(b"a\nb\n")
        saved = lock_digest(path)
        path.write_bytes(b"a\r\nb\r\n")
        assert (lock_digest(path)==saved)==(suffix!="npy")
        path.write_bytes(b"a\nc\n")
        assert lock_digest(path)!=saved


def test_simultaneous_bound_by_enumeration():
    # Each individual choice is possible but only one nonzero label fits.
    a = np.array([[[0.],[0.],[0.]],[[1.],[1.],[1.]]])
    z = np.ones((2,1))
    ref = np.array([0,0,1])
    _,allowed,limit = assignment_bounds(a,z,ref)
    assert allowed.all() and limit==2
    for choice in product(range(2),repeat=3):
        if objective(a,choice)<=objective(a,ref):
            assert allowed[list(choice),np.arange(3)].all()
            assert np.count_nonzero(ref!=choice)<=limit
    _,allowed,limit = assignment_bounds(a,z,np.zeros(3,dtype=int))
    assert limit==0 and not allowed[1].any()
    # Clipping the signed lower bound before computing reduced costs would
    # incorrectly exclude the feasible label in this example.
    signed = np.array([[[-2.]],[[0.]]])
    lower,allowed,limit = assignment_bounds(signed,z,[1])
    assert lower==-2 and allowed[1,0]
    with pytest.raises(ValueError):
        assignment_bounds(a,2*z,ref)


def test_archived_holdings_and_sensitivity():
    _,proofs = verify()
    assert proofs.active.sum()==1259
    tables = evaluate()
    assert tables["coverage"].covered.sum()==977
    assert tables["coverage"].fallback_rows.sum()==27
    totals = tables["results"].groupby("method")[["hits","first","any_held"]].sum()
    assert totals.loc["joint"].tolist()==[159,19,205]
    assert totals.loc["pearson"].tolist()==[48,1,178]
    assert totals.loc["pearson_group"].tolist()==[117,10,176]
    assert tables["primary_results"].query("method=='joint'").first_low.sum()==18
    one = assignments(tables["audit"])
    assert one[one.method=="joint"].hits.sum()==869
    s = sensitivity(tables["audit"])
    assert s.groupby("extra_bp").positive.sum().tolist()==[1259,44,7,3]
