import numpy as np
import pytest
from scipy.optimize import linprog

from src.fund_recovery import fit, floors, project, least_squares, bound


def primal(x,y):
    """Solve with explicit nonnegative residuals as a cross-check."""
    t,n = x.shape
    design = np.column_stack((x,np.eye(t),-np.eye(t)))
    cap = np.r_[np.ones(n),np.zeros(2*t)]
    result = linprog(np.r_[np.zeros(n),np.ones(2*t)/t],A_ub=cap[None,:],
                     b_ub=[1.],A_eq=design,b_eq=y,method="highs")
    assert result.success
    return result.fun


def test_against_primal_and_every_deletion():
    rng = np.random.default_rng(14)
    for n in (4,11):
        x = rng.normal(size=(8,n))
        y = rng.normal(size=8)
        scores,_,zs = floors(x,y)
        d = primal(x,y)
        assert scores["loss"]==pytest.approx(d)
        for j in range(n):
            gap = primal(np.delete(x,j,axis=1),y)-d
            assert scores["gap"][j]==pytest.approx(gap,abs=1e-7)
            assert scores["floor"][j] <= scores["lad"][j]+1e-7
            if j in zs:
                assert bound(x,y,j,zs[j],d+gap+1e-7)[0]==0


def test_duplicates_have_no_individual_certificate():
    x = np.eye(4)[:,[0,0,1,2,3]]
    y = np.array([.3,.4,0.,0.])
    scores,_,_ = floors(x,y)
    assert np.all(scores["floor"][:2]==0.)
    assert scores["floor"][2]>0


def test_positive_position_can_have_exact_zero_covariance():
    a = np.array([1.,1.,-1.,-1.])
    u = np.array([1.,-1.,1.,-1.])
    v = np.array([1.,-1.,-1.,1.])
    alternatives = u[:,None]+v[:,None]*np.linspace(.25,1.,1000)
    x = np.column_stack((a,-2*a+u,alternatives))
    y = .5*x[:,0]+.25*x[:,1]
    assert a@y==0 and (x[:,1:].T@y>0).all()
    scores,_,_ = floors(x,y)
    assert scores["loss"] < 1e-8
    assert scores["lad"][:2]==pytest.approx([.5,.25])
    assert (scores["floor"][:2]>0).all()
    assert (scores["floor"][2:]==0.).all()


def test_projection_and_quadratic_reference():
    v = np.array([2.,1.5,-.1])
    assert project(v)==pytest.approx([.75,.25,0])
    assert least_squares(np.eye(3),v,steps=5)==pytest.approx(project(v))
    with pytest.raises(ValueError):
        fit(np.eye(3),np.array([1.,2.,np.nan]))
    with pytest.raises(ValueError):
        bound(np.eye(3),v,0,np.ones(3)*2,0.)


def test_full_historical_price_proofs_and_review_budgets():
    import pandas as pd
    from experiments.fund_evidence import evaluate, OUT
    from experiments.fund_audit import matched, diagnostic
    from experiments.fund_verify import verify
    _,certificates = verify()
    assert certificates.active.sum()==1864
    primary = evaluate()
    extended = evaluate(pd.read_csv(OUT/"additional.csv"))
    for tables,prefix in [(primary,""),(extended,"extended_")]:
        for name in ("results","coverage","sensitivity"):
            expected = pd.read_csv(OUT/(prefix+name+".csv"))
            pd.testing.assert_frame_equal(expected,tables[name],check_dtype=False)
        assert len(tables["audit"])==16081
        assert tables["results"].slots.eq(10).all()
    assert primary["coverage"].targets.sum()==328
    audit = primary["audit"]
    att = audit[(audit.fund=="XLC") & (audit.ticker=="T")].iloc[0]
    assert (att.filed_rank,att.floor_rank,att.pearson_rank)==(5,6,478)
    actual = matched(audit)
    assert actual.groupby(["bp","fund"]).slots.nunique().eq(1).all()
    checks, examples = diagnostic(audit)
    assert checks.forced.sum()==checks.top_ten.sum()==8
    assert len(examples)==328
    for name,table in (("matched",actual),("end_weights",checks),("cancellation",examples)):
        stored = pd.read_csv(OUT/(name+".csv"),keep_default_na=False)
        pd.testing.assert_frame_equal(stored,table,check_dtype=False)
