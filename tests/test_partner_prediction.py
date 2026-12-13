from itertools import combinations, product

import numpy as np
import pandas as pd
import pytest

from src.bridge_pairs import bridge_counts, bridge_scores, projected_counts
from experiments.partner_rank import OUT, YEARS, METHODS, locked, shortlist
from experiments.partner_evidence import evaluate, pooled
from experiments.partner_stress import aliases, linked_id_exclusions, name_groups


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


def test_cloning_one_route_invents_redundancy():
    for m,n in ((1,1),(3,2),(8,7)):
        a = np.ones((m+1,n+1))
        a[0,0] = 0
        p,d = bridge_counts(a)
        assert p[0,0]==m*n
        assert d[0,0]==m*(m-1)*n*(n-1)//2


def test_merged_routes_can_require_a_switch_or_duplicate_a_witness():
    valid = np.array([[False,True],[False,False]])
    left = dict(i=0,b=1,c=1)
    right = dict(u=0,j=1)
    edges = [("i","u"),("b","u"),("c","j")]
    assert projected_counts(edges,left,right,valid)[0].sum()==0
    assert bridge_counts(~valid)[0][0,1]==1
    edges += [("b","j"),("c","u")]
    p,d = projected_counts(edges,left,right,valid)
    assert p.sum()==1 and d.sum()==0


def test_grouping_uses_only_historical_names_and_separates_blanks():
    frame = pd.DataFrame(dict(buyer=["a","b","b","c","d","e"],
                              vendor=["i","j","k","l","m","n"],
                              pname=["ABC","a.b.c.","XYZ","xyz",None,""],
                              sname=["i","j","k","l","m","n"]))
    buyers,vendors = frame.buyer.unique(),frame.vendor.unique()
    labels = name_groups(frame,buyers,vendors)
    assert labels.a==labels.b==labels.c
    assert labels.d!=labels.e
    assert not aliases(frame,buyers,vendors)[0,3]
    assert linked_id_exclusions(frame,buyers,vendors)[0,3]


def test_partner_records_reproduce_pooled_counts_and_alias_flags():
    rows = [evaluate(y) for y in YEARS]
    results,checks = [pd.concat(f,ignore_index=True) for f in zip(*rows)]
    table = pooled(results,checks)
    main = table[table.k==100].set_index("method")
    assert main.loc["bridge","hits"]==5
    assert main.loc["pearson","tie_max"]==0
    assert main.loc["award_paths","hits"]==9
    assert main.loc["buyer_pearson","hits"]==2
    assert pd.isna(main.loc["bridge","ratio"])
    lead = checks[checks.method.eq("bridge")&checks["rank"].le(100)]
    assert len(lead)==200 and lead.alias.sum()==114 and lead[lead.hit].alias.sum()==4


def test_group_checks_exclude_past_edges_and_match_original_ids():
    checks = pd.read_csv(OUT/"group_checks.csv.gz",dtype={"buyer_id":str,"vendor_id":str})
    summary = pd.read_csv(OUT/"group_results.csv")
    assert len(checks)==20000 and checks.hit.equals(checks.date.notna())
    for year in YEARS:
        base,_,b,v = locked(year)
        groups = name_groups(base,b,v)
        rows = checks[checks.year.eq(year)]
        previous = set(zip(base.buyer.map(groups),base.vendor.map(groups)))
        assert not previous.intersection(zip(rows.buyer,rows.vendor))
        hits = rows[rows.hit]
        assert hits.buyer_id.map(groups).eq(hits.buyer).all()
        assert hits.vendor_id.map(groups).eq(hits.vendor).all()
        future = pd.read_csv(OUT/f"flows_{year+1}_6.csv.gz",dtype={"buyer":str,"vendor":str})
        observed = set(zip(future.buyer,future.vendor,future.date,future.award))
        assert set(zip(hits.buyer_id,hits.vendor_id,hits.date,hits.award))<=observed
        for method,g in rows.groupby("method"):
            assert len(g)==500 and not g.duplicated(["buyer","vendor"]).any()
            table = summary[summary.year.eq(year)&summary.method.eq(method)]
            for row in table.itertuples():
                assert g.loc[g["rank"]<=row.k,"hit"].sum()==row.hits


def test_three_coded_networks_and_shared_2019_evidence():
    from experiments.partner_transfer import evaluate as transfer, overlap
    assert overlap().route_rank_top250.count()==5
    for year,hits in [(2020,[18,3,10]),(2022,[47,3,6]),(2026,[6,3,1])]:
        rows,checks = transfer(year)
        assert not checks.duplicated(["method","buyer","vendor"]).any()
        main = rows[rows.k.eq(250)].set_index("method")
        assert main.loc[["bridge","buyer_pearson","vendor_pearson"],"hits"].tolist()==hits


def test_vendor_correlation_control_uses_the_right_axis():
    from experiments.partner_transfer import vendor_pearson
    from scipy.sparse import csr_matrix
    graph = np.array([[1.,1.,0.,0.],[0.,0.,1.,1.],[1.,0.,1.,0.]])
    expected = graph@np.abs(np.corrcoef(graph.T))
    np.testing.assert_allclose(vendor_pearson(csr_matrix(graph)),expected,atol=1e-12)
