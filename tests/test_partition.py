from itertools import product

import numpy as np
import pandas as pd
import pytest

from src.basket_partition import discrepancies, dual, recover, objective
from experiments.partition_evidence import locked, resolve
from experiments.partition_rank import replay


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
