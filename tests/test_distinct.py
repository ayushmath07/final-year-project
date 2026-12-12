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
