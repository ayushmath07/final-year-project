"""Join the locked 2022 rankings to independent transaction terms."""
import argparse
from fractions import Fraction
import json

import numpy as np
import pandas as pd

from experiments.distinct_rank import OUT, PERIODS, METHODS
from experiments.conversion_decode import decode, frozen
from experiments.witness_evidence import labels, tie_range
from src.witness import GRID


def evaluate():
    total = sum(json.loads((OUT/l/"freeze.json").read_text())["pairs"] for l in PERIODS)
    threshold = np.log(total/.05)
    records, selections, reviews, alerts = [], [], [], []
    for label in PERIODS:
        meta, frame, cases = frozen(OUT/label, METHODS)
        docs = labels(label, cases, frame, out=OUT)
        frame["period"] = label
        frame["bhp"] = frame.key.eq("a1c75612ee") & frame.choice.eq("222f7978e1")
        frame["alert"] = frame.surprise >= threshold
        if not (frame.distinct.le(frame.consensus).all() and
                frame.distinct.le(frame.witnesses).all() and
                frame.at_scan.le(frame.supporting).all() and
                frame.distinct.eq(0).eq(frame.distinct_tick.eq(0)).all()):
            raise ValueError("Inconsistent manager support")
        cols = ["period","kind","key","issuer","status","choice","partner","hit","bhp",
                "alert","distinct","distinct_tick","witnesses","consensus","surprise",
                "supporting","estimated_tick","at_scan","tested"]
        for method in METHODS:
            chosen = frame.sort_values([method,"origin","candidate"],
                                       ascending=[False,True,True]).head(10)
            selections.append(chosen[cols].assign(method=method,score=chosen[method]))
            low, high, mean = tie_range(frame,method,10)
            first = frame[frame[method+"_rank"]==1]
            capped = first.sort_values([method,"origin","candidate"],
                                       ascending=[False,True,True]).head(10)
            records.append(dict(period=label,method=method,targets=frame.hit.sum(),
                                slots=len(chosen),hits=chosen.hit.sum(),tie_low=low,
                                tie_high=high,tie_mean=mean,including_bhp=(chosen.hit|chosen.bhp).sum(),
                                first_slots=len(first),first_hits=first.hit.sum(),
                                zero_first=first[method].eq(0).sum(),
                                capped_hits=capped.hit.sum(),
                                first_including_bhp=(first.hit|first.bhp).sum()))
        for name, yes in {"raw_six":frame.consensus.ge(6),"distinct_six":frame.distinct.ge(6),
                          "surprise":frame.alert,"surprise_six":frame.alert & frame.at_scan.ge(6)}.items():
            selected = frame[yes]
            alerts.append(dict(period=label,rule=name,slots=len(selected),hits=selected.hit.sum(),
                               unsupported=(~selected.hit).sum(),bhp=selected.bhp.sum()))
        keep = frame.hit | frame.bhp | frame.alert | frame.consensus.ge(6) | frame.distinct_rank.eq(1)
        review = frame.loc[keep,cols+[m+"_rank" for m in METHODS]].copy()
        review["terms"] = review.key.map(docs.ratio).where(review.hit,"")
        review["scan_error_pct"] = [100*abs(float(Fraction(t,GRID)/Fraction(r)-1)) if r else np.nan
                                    for t,r in zip(review.estimated_tick,review.terms)]
        reviews.append(review)
    return dict(results=pd.DataFrame(records),leaders=pd.concat(selections),
                audit=pd.concat(reviews),alerts=pd.DataFrame(alerts))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--decode",action="store_true")
    cli.add_argument("--terms",action="store_true")
    args = cli.parse_args()
    if args.decode:
        for label, dates in PERIODS.items():
            decode(OUT/label,dates,METHODS)
    elif args.terms:
        from experiments.witness_audit import audit
        terms = audit(OUT,PERIODS)
        terms.to_csv(OUT/"terms.csv",index=False,lineterminator="\n")
        print(terms.to_string(index=False))
    else:
        for name, table in evaluate().items():
            table.to_csv(OUT/(name+".csv"),index=False,lineterminator="\n")
            if name in ("results","alerts"):
                print(table.to_string(index=False))
