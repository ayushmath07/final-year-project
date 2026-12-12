"""Offline verification at equal local and global budgets using independently coded transfers."""
import numpy as np
import pandas as pd
from experiments.conversion_decode import frozen
from experiments.conversion_inputs import OUT
from experiments.conversion_rank import METHODS


def evaluate():
    meta, frame, cases = frozen()
    names = pd.read_csv(OUT/"identities.csv", dtype={"key":str}).set_index("key")
    reports = pd.read_csv(OUT/"adjudication.csv", dtype=str, keep_default_na=False)
    if (not names.index.is_unique or not names.security.str[:10].eq(names.index).all()
            or not reports.key.is_unique or set(reports.key) != set(cases.origin.str[:10])
            or not reports.status.isin(["transfer", "cash", "replacement", "other",
                                         "outside", "unresolved"]).all()):
        raise ValueError("Incomplete review or duplicate security")
    known = reports.status != "unresolved"
    if not reports.source[known].str.startswith("https://").all():
        raise ValueError("Missing primary reference")
    if not reports.status.eq("transfer").eq(reports.target.ne("")).all():
        raise ValueError("Each verified transfer must have one counterparty")
    labels = reports.set_index("key")
    frame["key"] = frame.origin.str[:10]
    frame["choice"] = frame.candidate.str[:10]
    frame["status"] = frame.key.map(labels.status)
    frame["hit"] = frame.choice.eq(frame.key.map(labels.target))
    if frame.hit.sum() != reports.status.eq("transfer").sum():
        raise ValueError("Verified transfer outside universe")
    frame["filer_name"] = frame.key.map(names.issuer)
    frame["partner_name"] = frame.choice.map(names.issuer)
    if frame[["filer_name","partner_name"]].isna().any().any():
        raise ValueError("Missing identity")
    frame["alert"] = frame.transfer_rank.eq(1) & frame.transfer.ge(meta["threshold"])
    results = []
    for label, group in [("exit", frame[frame.kind == "exit"]),
                         ("arrival", frame[frame.kind == "arrival"]), ("all", frame)]:
        n = group.origin.nunique()
        for method in METHODS:
            for k in (1,3,10):
                top = group[group[method+"_rank"] <= k]
                if len(top) != n*k:
                    raise ValueError("Unequal budgets")
                results.append(dict(cohort=label, method=method, k=k, slots=len(top),
                                    hits=top.hit.sum(), targets=group.hit.sum(),
                                    uniform=k*group.hit.sum()/meta["candidates"],
                                    unresolved=top.status.eq("unresolved").sum()))
    global_lists = []
    for method in METHODS:
        chosen = frame.sort_values([method, "origin", "candidate"],
                                   ascending=[False, True, True]).head(10)
        global_lists.append(chosen.assign(method=method, score=chosen[method]))
        results.append(dict(cohort="global", method=method, k=10, slots=len(chosen),
                            hits=chosen.hit.sum(), targets=frame.hit.sum(),
                            uniform=10*frame.hit.sum()/len(frame),
                            unresolved=chosen.status.eq("unresolved").sum()))
    short = ["kind","key","filer_name","choice","partner_name","status","hit","alert"]
    selected = short+["estimate","transfer","predicted","coholders","consensus"]+[m+"_rank" for m in METHODS]
    subset = frame[frame.hit | frame.transfer_rank.eq(1)][selected]
    return pd.DataFrame(results), subset, pd.concat(global_lists)[short+["method","score"]]


if __name__ == "__main__":
    results, review, global_top = evaluate()
    for filename, data in [("results",results), ("review",review), ("global",global_top)]:
        data.to_csv(OUT/(filename+".csv"), index=False, lineterminator="\n")
    print(results.pivot(index="method", columns=["cohort","k"], values="hits").to_string())
    picks = review[review.transfer_rank == 1]
    print(pd.crosstab(picks.status,[picks.alert, picks.hit]))
    print(review[review.hit].to_string(index=False))
