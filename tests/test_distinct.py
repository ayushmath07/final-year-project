from itertools import combinations
import numpy as np
import pandas as pd
from scipy.sparse import csc_matrix

from experiments.distinct_rank import refine
from src.distinct import separation, shared_pattern, robust_scan
from src.witness import GRID


def test_graph_against_enumeration():
    rng = np.random.default_rng(74)
    for n in range(10):
        for p in (0, .2, .6, 1):
            edges = [(i,j) for i,j in combinations(range(n),2) if rng.random()<p]
            expected = max(s.bit_count() for s in range(1<<n)
                           if all(not (s>>i&1 and s>>j&1) for i,j in edges))
            assert separation(n,edges)==expected


def test_controls_exclude_candidate_and_small_amounts():
    a = np.full(26,10000)
    b = a*2
    assert shared_pattern(a,b,0)
    b[1] += 21
    assert not shared_pattern(a,b,0)
    b[1] = 10
    assert not shared_pattern(a,b,0)


def test_different_optimum_after_conflicts():
    x = np.full(11,100)
    y = np.array([100]*6+[200]*5)
    assert robust_scan(x,y,np.arange(11),lambda a,b:b<6,GRID)==(5,1990000,5,1)


def test_scan_matches_all_grid_points():
    rng = np.random.default_rng(8)
    for _ in range(40):
        x = np.full(10,GRID)
        y = GRID+rng.integers(-4,5,10)
        groups = rng.integers(0,7,10)
        score = robust_scan(x,y,np.arange(10),lambda i,j:groups[i]==groups[j])
        counts = [len(set(groups[abs(y-k)<=1])) for k in range(GRID-5,GRID+6)]
        assert score.distinct==(max(counts) if max(counts)>=4 else 0)
        assert score.tick==(GRID-5+counts.index(max(counts)) if score.distinct else 0)


def test_refine_exit_and_arrival():
    ids = pd.Index(["buyer","exit","arrival"])
    after = csc_matrix(np.array([[110,0,220]]*5))
    before = csc_matrix(np.array([[10,200,0]]*5))
    ranks = pd.DataFrame(dict(origin=ids[1:],candidate="buyer",kind=["exit","arrival"],
                             consensus=5,estimated_tick=[GRID//2,2*GRID],supporting=5))
    refine(ranks,ids,ids[:1],before,after)
    assert ranks.distinct.tolist()==[5,5]
    assert ranks.at_scan.tolist()==[5,5]
    assert ranks.distinct_tick.tolist()==[495000,1990910]


def test_clique_audit_checks_an_alternative_rate():
    from experiments.distinct_check import crosscheck
    x = np.full(11,100)
    y = np.array([100]*6+[200]*5)
    controls = np.full((11,26),500)
    controls[6:,1:] = 0
    assert crosscheck(x,y,np.arange(11),controls,0,GRID)==(6,5,1990000,5,1)


def test_zero_pearson_with_1000_higher_ranked_competitors():
    from experiments.conversion_rank import pearson
    from src.witness import scan
    x = np.r_[np.tile(np.arange(100,801,100),25),np.zeros(100,dtype=int)]
    y = np.r_[np.tile([100,200,300,400,500,600,700,-400],25),np.full(100,300)]
    delta = np.zeros((300,1001),dtype=np.int64)
    delta[:,0] = y
    delta[200:,1:] = np.arange(1,1001)
    before = np.zeros_like(delta)
    before[:,0] = 1000
    before[200:,1:] = 50
    after = before+delta
    assert (x>0).sum()==200 and (before>0).sum(axis=0).min()>=100
    assert (after>0).sum(axis=0).min()>=100
    assert len(x)*int(x@y)==int(x.sum())*int(y.sum())
    corr = pearson(x,delta)
    assert corr[0]<1e-12 and (corr[1:]>corr[0]).all()
    use = np.flatnonzero((x>=20)&(y>=20))
    result = robust_scan(x[use],y[use],use,lambda a,b:shared_pattern(after[a],after[b],0))
    assert result.distinct==175
    for change in delta[:,1:].T:
        take = (x>=20)&(change>=20)
        assert scan(x[take],change[take]).consensus==0


def test_sealed_predictions_and_all_slots():
    from experiments.distinct_evidence import OUT, evaluate
    results = evaluate()
    for name, table in results.items():
        expected = pd.read_csv(OUT/(name+".csv"),dtype={"terms":str,"key":str,"choice":str})
        table = table.reset_index(drop=True)
        if "terms" in table:
            table["terms"] = table.terms.replace("",np.nan)
        pd.testing.assert_frame_equal(table,expected,check_dtype=False,rtol=1e-12,atol=1e-12)
    summary = results["results"]
    assert summary.slots.eq(10).all()
    assert summary.groupby("method").first_slots.sum().eq(49).all()
    assert summary.tie_low.le(summary.hits).all() and summary.hits.le(summary.tie_high).all()
    scores = summary.groupby("method").hits.sum()
    assert scores.distinct == 10 and scores.consensus == 9
    assert scores.pearson == 0 and scores.positive_log == 7
    audit = results["audit"]
    actual = audit[audit.hit].sort_values(["period","issuer"])
    terms = pd.read_csv(OUT/"terms.csv").sort_values(["period","issuer"])
    assert len(actual)==len(terms)==10
    assert actual.distinct_tick.tolist()==terms.distinct_tick.tolist()
    assert terms.distinct_error_pct.max() < .1
