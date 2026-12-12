"""Check the frozen proportional-transfer predictions against issuer notices."""
from fractions import Fraction
import hashlib
import json

import pandas as pd

from experiments.allotment_rank import OUT, METHODS


def evaluate():
    raw = (OUT/"ranks.csv").read_bytes().replace(b"\r\n", b"\n")
    meta = json.loads((OUT/"freeze.json").read_text())
    if hashlib.sha256(raw).hexdigest() != meta["ranks"]:
        raise ValueError("Unrecognized prediction file")
    ranks = pd.read_csv(OUT/"ranks.csv", float_precision="round_trip")
    coverage = pd.read_csv(OUT/"coverage.csv")
    evidence = pd.read_csv(OUT/"distributions.csv", dtype=str)
    assert set(evidence.origin) == set(coverage.origin) == set(ranks.origin)
    assert not ranks.duplicated(["origin", "candidate"]).any()
    assert ranks.groupby("origin").size().eq(coverage.set_index("origin").candidates.sort_index()).all()
    for key in METHODS:
        expected = ranks.groupby("origin")[key].rank(ascending=False, method="first")
        assert ranks[key+"_rank"].eq(expected).all()
    labels = evidence.merge(coverage, on="origin", validate="one_to_one")
    results = labels.merge(ranks, on=["origin", "candidate"], validate="one_to_one", how="left")
    results["effective"] = [
        str(Fraction(x)/Fraction(y)) for x, y in zip(results.shares_per_old_parent,
                                                   results.remaining_parent_factor)]
    results["exact_original"] = results.estimate.eq(results.shares_per_old_parent)
    results["exact_effective"] = results.estimate.eq(results.effective)
    results["relative_error"] = [float(abs(Fraction(x)/Fraction(y)-1)) if pd.notna(x) else None
                                 for x, y in zip(results.estimate, results.effective)]
    summary = []
    for k in [1, 3, 10]:
        for method in METHODS:
            success = results[method+"_rank"].le(k)
            summary.append(dict(k=k, method=method, slots=k*len(labels), hits=success.sum(),
                                uniform=(k/results.candidates).sum()))
    return results, pd.DataFrame(summary)


if __name__ == "__main__":
    matched, summary = evaluate()
    print(matched[["origin", "candidate", "effective", "estimate", "relative_error",
                   "transfer", "predicted", "coholders"]].to_string(index=False))
    print(summary.pivot(index="method", columns="k", values="hits"))
    matched.to_csv(OUT/"verification.csv", index=False, lineterminator="\n")
    summary.to_csv(OUT/"results.csv", index=False, lineterminator="\n")
