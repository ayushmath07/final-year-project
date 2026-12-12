"""Recompute documented and fitted ratio support directly from manager reports."""
from fractions import Fraction

import numpy as np
import pandas as pd
from experiments.conversion_inputs import panel
from experiments.conversion_rank import holdings
from experiments.witness_inputs import OUT, PERIODS
from src.witness import GRID, CAP, scan


def support(x,y,r):
    return sum(abs(r.numerator*int(a)-r.denominator*int(b)) <= r.denominator
               for a,b in zip(x,y))


def maximum_interval(x,y):
    # Independent sweep using Python integers and inclusive endpoints.
    intervals = []
    for a,b in zip(map(int,x),map(int,y)):
        lo = ((b-1)*GRID-1)//a+1
        hi = min(CAP,(b+1)*GRID//a)
        if lo<=hi:
            intervals.extend(((lo,-1),(hi,1)))
    best, count, tick = 0,0,0
    for value, sign in sorted(intervals):
        count -= sign
        if count > best:
            best,tick = count,value
    return best,tick


def audit(out=OUT, periods=PERIODS):
    review = pd.read_csv(out/"audit.csv",dtype={"terms":str,"key":str,"choice":str})
    records = []
    for label,dates in periods.items():
        subset = review[(review.period==label) & review.hit]
        book = pd.read_csv(out/label/"identities.csv",dtype=str).set_index("key").security
        managers,_ = panel(dates)
        ids = pd.Index(book.loc[sorted(set(subset.key)|set(subset.choice))].to_list())
        start,end = [pd.DataFrame(holdings(d,managers,ids).toarray(),columns=ids) for d in dates]
        for pair in subset.itertuples():
            a,b = book[pair.key],book[pair.choice]
            if pair.kind=="exit":
                x,y = start[a],end[b]-start[b]
            else:
                x,y = end[b],end[a]
            use = (x>=20)&(y>=20)
            x,y = x[use].to_numpy(),y[use].to_numpy()
            peak,tick = maximum_interval(x,y)
            result = scan(x,y)
            if (peak!=pair.consensus or not np.isclose(result.surprise,pair.surprise)
                    or support(x,y,Fraction(pair.estimated_tick,GRID))!=pair.supporting):
                raise ValueError("Unreproducible support")
            actual = Fraction(pair.terms)
            extra = {}
            if hasattr(pair, "distinct_tick"):
                estimate = Fraction(pair.distinct_tick, GRID)
                if support(x,y,estimate) != pair.witnesses:
                    raise ValueError("Support at selected distinct rate differs")
                extra = dict(distinct_count=pair.distinct, distinct_tick=pair.distinct_tick,
                             distinct_error_pct=100*abs(float(estimate/actual-1)) if estimate else None)
            records.append(dict(period=label,issuer=pair.issuer,partner=pair.partner,
                                actual=str(actual),actual_count=support(x,y,actual),
                                peak_tick=tick,peak_count=peak,scan_count=pair.supporting,
                                peak_error_pct=100*abs(float(Fraction(tick,GRID)/actual-1)),
                                scan_error_pct=pair.scan_error_pct, **extra))
    return pd.DataFrame(records)


if __name__ == "__main__":
    table = audit()
    print(table.to_string(index=False))
    table.to_csv(OUT/"terms.csv",index=False,lineterminator="\n")
