"""Verify scheduled budgets and alerts against separately collected documents."""
import argparse
from fractions import Fraction
import json
import numpy as np
import pandas as pd

from experiments.conversion_decode import decode, frozen
from experiments.witness_rank import OUT, METHODS, PERIODS
from src.witness import GRID


def tie_range(data, method, k):
    cutoff = data[method].nlargest(k).iloc[-1]
    certain, tied = data[data[method] > cutoff], data[data[method] == cutoff]
    left = k-len(certain)
    good, base = int(tied.hit.sum()), int(certain.hit.sum())
    return (base+max(0,left+good-len(tied)), base+min(good,left),
            base+good*left/len(tied))


def labels(label, cases, frame, out=OUT):
    root = out/label
    book = pd.read_csv(root/"identities.csv",dtype=str)
    names = book.set_index("key").issuer
    docs = pd.read_csv(root/"adjudication.csv",dtype=str,keep_default_na=False).set_index("key")
    if (not docs.index.is_unique or set(docs.index)!=set(cases.origin.str[:10])
            or not book.security.str[:10].eq(book.key).all() or not names.index.is_unique
            or not docs.status.isin(["transfer","cash","replacement","outside","other","unresolved"]).all()
            or not docs.loc[docs.status!="unresolved","source"].str.startswith("https://").all()
            or not docs.status.eq("transfer").eq(docs.target.ne("")).all()):
        raise ValueError("Incomplete evidence")
    frame["key"] = frame.origin.str[:10]
    frame["choice"] = frame.candidate.str[:10]
    frame["hit"] = frame.choice.eq(frame.key.map(docs.target))
    frame["issuer"] = frame.key.map(names)
    frame["partner"] = frame.choice.map(names)
    frame["status"] = frame.key.map(docs.status)
    if (frame.hit.sum()!=docs.status.eq("transfer").sum()
            or frame[["issuer","partner"]].isna().any().any()):
        raise ValueError("Missing identity or eligible partner")
    return docs


def evaluate():
    total = sum(json.loads((OUT/l/"freeze.json").read_text())["pairs"] for l in PERIODS)
    threshold = np.log(total/.05)
    summaries, selections, reviews = [], [], []
    for label in PERIODS:
        meta, frame, cases = frozen(OUT/label, METHODS)
        docs = labels(label,cases,frame)
        frame["period"] = label
        frame["alert"] = frame.surprise >= threshold
        cols = ["period","kind","key","issuer","status","choice","partner","hit","alert",
                "surprise","consensus","supporting","estimated_tick","tested"]
        for method in METHODS:
            chosen = frame.sort_values([method,"origin","candidate"],
                                       ascending=[False,True,True]).head(10)
            selections.append(chosen[cols].assign(method=method, score=chosen[method]))
            lo,hi,avg = tie_range(frame,method,10)
            first = frame[frame[method+"_rank"]==1]
            summaries.append(dict(period=label, method=method, targets=frame.hit.sum(),
                                  global_slots=len(chosen), global_hits=chosen.hit.sum(),
                                  tie_min=lo,tie_max=hi,tie_mean=avg,
                                  first_slots=len(first),first_hits=first.hit.sum(),
                                  unresolved_slots=chosen.status.eq("unresolved").sum()))
        keep = frame.hit | frame.alert | frame.surprise_rank.eq(1)
        review = frame.loc[keep,cols+[m+"_rank" for m in METHODS]].copy()
        review["terms"] = review.key.map(docs.ratio).where(review.hit,"")
        review["scan_error_pct"] = [
            abs(t/GRID/float(Fraction(r))-1)*100 if r else np.nan
            for t,r in zip(review.estimated_tick,review.terms)]
        reviews.append(review)
    return pd.DataFrame(summaries),pd.concat(selections),pd.concat(reviews)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--decode", action="store_true")
    args = cli.parse_args()
    if args.decode:
        for label, dates in PERIODS.items():
            print(label)
            decode(OUT/label,dates,METHODS)
    else:
        summary, leaders, audit = evaluate()
        for name,table in (("results",summary),("leaders",leaders),("audit",audit)):
            table.to_csv(OUT/(name+".csv"),index=False,lineterminator="\n")
        print(summary.to_string(index=False))
        print(audit[audit.hit | audit.alert].to_string(index=False))
