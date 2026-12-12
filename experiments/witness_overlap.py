"""Check whether a few managers repeatedly account for the flagged ratios."""
from collections import Counter
from itertools import combinations
import numpy as np
import pandas as pd

from experiments.conversion_inputs import panel
from experiments.conversion_rank import holdings
from experiments.conversion_rank import cohort
from experiments.witness_inputs import OUT, PERIODS
from src.witness import GRID


def witnesses(x,y,tick):
    return {i for i,(a,b) in enumerate(zip(x,y))
            if a >= 20 and b >= 20 and abs(int(a)*int(tick)-int(b)*GRID)<=GRID}


def common_scale(a,b):
    """Maximum number of other securities in a 0.1 percent ratio band."""
    use = (a>=20)&(b>=20)
    ratios = np.sort(a[use]/b[use])
    if not len(ratios):
        return 0
    return int(np.max(np.searchsorted(ratios,ratios*1.001,side="right")-np.arange(len(ratios))))


def independent_size(n, edges):
    """Exact maximum cardinality after forbidding each flagged manager pair."""
    if not edges:
        return n
    neighbors = [0]*n
    for i,j in edges:
        neighbors[i] |= 1<<j
        neighbors[j] |= 1<<i
    def solve(mask):
        if not mask:
            return 0
        vertex = max((i for i in range(n) if (mask>>i)&1),
                     key=lambda i:(neighbors[i]&mask).bit_count())
        if not neighbors[vertex]&mask:
            return mask.bit_count()
        rest = mask ^ (1<<vertex)
        return max(1+solve(rest & ~neighbors[vertex]),solve(rest))
    return solve((1<<n)-1)


def audit():
    review = pd.read_csv(OUT/"audit.csv", dtype={"key":str,"choice":str})
    output, profiles = [], []
    for label, dates in PERIODS.items():
        subset = review[(review.period==label)&(review.alert | review.hit)]
        book = pd.read_csv(OUT/label/"identities.csv",dtype=str).set_index("key").security
        managers,counts = panel(dates)
        ids = pd.Index(book.loc[sorted(set(subset.key)|set(subset.choice))].values)
        start,end = [pd.DataFrame(holdings(d,managers,ids).toarray(),columns=ids) for d in dates]
        # The continuing comparison set excludes every candidate in this audit.
        controls = cohort(counts)[1].difference(ids)
        control_counts = holdings(dates[1],managers,controls).tocsr()
        for issuer, group in subset.groupby("issuer"):
            sets = []
            for pair in group.itertuples():
                i,j = book[pair.key],book[pair.choice]
                x,y = (start[i],end[j]-start[j]) if pair.kind=="exit" else (end[j],end[i])
                matches = witnesses(x,y,pair.estimated_tick)
                if len(matches)!=pair.supporting:
                    raise ValueError("Witness mismatch")
                sets.append(matches)
                holdings_elsewhere = control_counts[sorted(matches)].toarray()
                scales = {(i,j):common_scale(holdings_elsewhere[i],holdings_elsewhere[j])
                          for i,j in combinations(range(len(matches)),2)}
                profile = dict(period=label,issuer=issuer,partner=pair.partner,hit=pair.hit,
                               alert=pair.alert,witnesses=len(matches),other_keys=len(controls),
                               strongest=max(scales.values(),default=0))
                for threshold in (10,25,50):
                    conflicts = [ij for ij,size in scales.items() if size>=threshold]
                    profile[f"distinct_{threshold}"] = independent_size(len(matches),conflicts)
                profiles.append(profile)
            repeated = Counter(i for matches in sets for i in matches)
            shares = [len(a&b) for i,a in enumerate(sets) for b in sets[:i]]
            output.append(dict(period=label, issuer=issuer, pairs=len(group),
                               matches=sum(repeated.values()), managers=len(repeated),
                               max_repeats=max(repeated.values(),default=0),
                               ten_most_frequent=sum(v for _,v in repeated.most_common(10)),
                               all_pairs=len(set.intersection(*sets)),
                               median_shared=np.median(shares) if shares else None))
    return pd.DataFrame(output),pd.DataFrame(profiles)


if __name__=="__main__":
    results, profiles = audit()
    print(results.to_string(index=False))
    results.to_csv(OUT/"overlap.csv",index=False,lineterminator="\n")
    profiles.to_csv(OUT/"profiles.csv",index=False,lineterminator="\n")
