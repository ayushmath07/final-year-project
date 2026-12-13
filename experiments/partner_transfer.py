"""Compare open route scores on the collaborator's published coded universes."""
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from experiments.partner_rank import OUT, SEED, shortlist
from experiments.partner_evidence import _cutoff
from experiments.flow_rank import pearson
from experiments.flow_novel import incidence
from src.bridge_pairs import bridge_scores

HALF = OUT.parent/"partner_holdout"
WINDOW = OUT.parent/"partner_windows"
KEY = ["buyer","vendor"]


def vendor_pearson(graph):
    """Same absolute-neighborhood control, with the two endpoint roles reversed.

    Compute similarities in chunks to avoid allocating a full vendor Gram matrix.
    """
    vendors = graph.T.toarray()
    out = np.empty(graph.shape)
    for j in range(0,len(vendors),256):
        out[:,j:j+256] = graph@pearson(vendors[j:j+256],vendors).T
    return out


def evaluate(year):
    """New evaluation of an existing rule. Published outcomes have already been seen."""
    if year in (2020,2022):
        active = history = pd.read_csv(HALF/f"first_{year}.csv.gz")
        targets = HALF/f"second_{year}.csv.gz"
        budgets = (50,100,250,500,1000)
        reported = pd.read_csv(HALF/"budgets.csv").query("year==@year")
        baseline = "binary"
        paths = "paths"
    elif year==2026:
        history = pd.read_csv(WINDOW/"history.csv.gz")
        active = history[history.age==0]
        targets = WINDOW/"quarter.csv.gz"
        budgets = (100,250,500,1000,2000)
        reported = pd.read_csv(WINDOW/"results.csv").rename(
            columns={"lo":"low","hi":"high","pairs":"candidates","tie_mean":"mean"})
        baseline = "nowRobust"
        paths = "nowPaths"
    else:
        raise ValueError("Unknown coded panel")

    rng = np.random.default_rng(SEED)
    buyers,vendors = [rng.permutation(np.sort(active[k].unique())) for k in KEY]
    a = incidence(active,buyers,vendors)
    valid = ~incidence(history,buyers,vendors)&(buyers[:,None]!=vendors)
    assert valid.sum()==reported.candidates.iloc[0]
    graph = csr_matrix(a,dtype=float)
    scores = bridge_scores(a)
    scores["paths"] = ((graph@graph.T)@graph).toarray()
    scores["buyer_pearson"] = (graph.T@pearson(a.astype(float),a.astype(float)).T).T
    scores["vendor_pearson"] = vendor_pearson(graph)
    scores["degree"] = a.sum(1)[:,None]*a.sum(0)
    # No calendar or amount information is available in these coded files.
    frozen = [shortlist(year,m,v,valid,buyers,vendors,max(budgets)) for m,v in scores.items()]
    future = pd.read_csv(targets)
    present = incidence(future,buyers,vendors)&valid
    if present.sum()!=reported.positives.iloc[0]:
        raise ValueError("Mismatch in eligible positives")
    audit,rows = [],[]
    for frame in frozen:
        i,j = pd.Index(buyers).get_indexer(frame.buyer),pd.Index(vendors).get_indexer(frame.vendor)
        frame["hit"] = present[i,j]
        audit.append(frame.iloc[:max(budgets)])
        for k in budgets:
            method = frame.method.iloc[0]
            top = frame.iloc[:k]
            group = reported[reported.k==k].set_index("method")
            diag = _cutoff(frame,k)
            if method=="paths":
                # Coded order need not equal the private pre-coding tie order.
                saved = group.loc[paths]
                if (diag["tie_min"]!=saved.low or diag["tie_max"]!=saved.high or
                        not np.isclose(diag["tie_mean"],saved["mean"],atol=1e-6)):
                    raise ValueError("Mismatch in the path-count control")
            good = top[top.hit]
            rows.append(dict(year=year,method=method,k=k,candidates=valid.sum(),
                             positives=present.sum(),hits=len(good),
                             buyers=good.buyer.nunique(),vendors=good.vendor.nunique(),
                             published_binary=group.loc[baseline,"hits"],
                             published_paths=group.loc[paths,"hits"],**diag))
    return pd.DataFrame(rows),pd.concat(audit)


def overlap():
    """2019 appears in both branches. Cross-check each cited award against our extract."""
    source = OUT.parent/"contract_validation"
    cols = ["buyer","vendor","date","award","sub"]
    records = pd.read_csv(source/"confirmations.csv",dtype=str)
    prior = pd.read_csv(OUT/"flows_2019_12.csv.gz",dtype=str)
    future = pd.read_csv(OUT/"flows_2020_6.csv.gz",dtype=str)
    rankings = pd.read_csv(OUT/"leaders_2019.csv.gz",dtype={"buyer":str,"vendor":str})
    other = rankings[(rankings.method=="bridge")&rankings["rank"].le(250)]
    if (len(records)!=10 or records.duplicated(KEY).any() or
            len(records.merge(prior,on=KEY)) or
            len(records.merge(future[cols].drop_duplicates(),on=cols,validate="1:1"))!=10):
        raise ValueError("Shared cohort or source mismatch")
    return records.merge(other[KEY+["rank"]].rename(columns={"rank":"route_rank_top250"}),
                         how="left",on=KEY,validate="1:1")


def main():
    common = overlap()
    panels = [evaluate(y) for y in (2020,2022,2026)]
    results,checks = (pd.concat(t,ignore_index=True) for t in zip(*panels))
    common.to_csv(OUT/"overlap.csv",index=False,lineterminator="\n")
    results.to_csv(OUT/"transfer.csv",index=False,lineterminator="\n")
    checks.to_csv(OUT/"transfer_checks.csv.gz",index=False,lineterminator="\n",
                  compression={"method":"gzip","mtime":0})
    print("Prior 2019 top 250 intersection",common.route_rank_top250.count())
    print(results[results.k.eq(250)].to_string(index=False))
    print(results[results.year.ne(2026)].pivot_table(index="method",columns="k",
                                                      values="hits",aggfunc="sum"))


if __name__=="__main__":
    main()
