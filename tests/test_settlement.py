import numpy as np
import pytest

from src.settlement import exposure
from experiments.settlement_rank import absolute


def test_constant_cash_and_fixed_units():
    rng = np.random.default_rng(2718)
    x = np.r_[1.,rng.uniform(.92,1.08,60)]
    y = .37+.63*x
    out = exposure(np.column_stack([x,np.ones(61)]),y)
    assert out["balanced"][0] == pytest.approx(1.)
    assert out["slope"][0] == .63
    assert out["balanced"][1] == out["pooled"][1] == 0.


def test_missing_direction_is_rejected():
    x = np.linspace(1,2,61)
    out = exposure(x[:,None],x)
    assert out["balanced"][0] == 0.
    assert out["pooled"][0] == pytest.approx(1.)
    assert absolute(np.ones((60,1)),x[1:])[0]==0.


def test_loss_against_scalar_definition():
    rng = np.random.default_rng(11)
    x,y = rng.uniform(.85,1.15,(2,61))
    losses = []
    for start in (1,31):
        for lag in (1,5):
            for sign in (-1,1):
                values = [(x[i]-x[i-lag],y[i]-y[i-lag])
                          for i in range(start+lag,start+30) if sign*(x[i]-x[i-lag])>0]
                losses.append(sum(abs(b-.8*a) for a,b in values) /
                              sum(abs(b)+.8*abs(a) for a,b in values) if len(values)>=3 else 1.)
    assert exposure(x[:,None],y,grid=[.8])["balanced"][0] == pytest.approx(1-max(losses))


def test_frozen_exit_review_and_timing():
    import pandas as pd
    from experiments.settlement_evidence import evaluate, join, OUT
    tables = evaluate()
    for name, actual in tables.items():
        expected = pd.read_csv(OUT/(name+".csv"),dtype={"shares":str})
        pd.testing.assert_frame_equal(actual.reset_index(drop=True),expected,check_dtype=False)
    summary = tables["results"]
    for mode,k in [("one",38),("global",20)]:
        totals = summary[summary.budget==mode].groupby("method").sum(numeric_only=True)
        assert totals.slots.eq(k).all()
        assert totals.hits.balanced==totals.hits.pearson==7
    dates = pd.read_csv(OUT/"dates.csv")
    f = join()
    links = f[f.hit].merge(dates,on="ticker",validate="1:1")
    assert len(links)==7 and links.transaction_record_date.lt(links.start).all()
    for name,offsets,n in [("before_close", [5,0],38),("timing",[504,252,0],33)]:
        history = pd.read_csv(OUT/(name+".csv"))
        assert set(history.sessions_earlier)==set(offsets)
        assert history.groupby(["sessions_earlier","method"]).size().eq(n).all()
        assert history.groupby("ticker").candidates.nunique().eq(1).all()
        assert history.hit.eq(history["rank"]==1).all()
        early = history[history.sessions_earlier.gt(0)&history.eligible].merge(links,on="ticker")
        assert early.last_x.lt(early.closed).all()
        if name=="timing":
            assert early.last_x.lt(early.transaction_record_date).all()
