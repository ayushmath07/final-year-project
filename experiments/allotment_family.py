"""Post-ranking audit of high scores on issuers other than the distributing parent."""
from fractions import Fraction
import numpy as np
import pandas as pd

from experiments.allotment_rank import CACHE, OUT, complete_key, holdings
from experiments.allotment_evidence import evaluate


def signals():
    positives, _ = evaluate()
    frame = pd.read_csv(OUT/"ranks.csv")
    tagged = frame.merge(positives[["origin", "candidate"]].assign(parent=True),
                         how="left", on=["origin", "candidate"], validate="one_to_one")
    threshold = np.log(len(tagged)/.05)
    return tagged[tagged.transfer >= threshold].sort_values(["origin", "transfer_rank"])


def consistent(x, y, ratio):
    return (x*ratio.numerator - y*ratio.denominator).abs() <= ratio.denominator


def audit():
    positives, _ = evaluate()
    extra = signals().query("parent.isna()", engine="python")
    links = {"GEV": ("GEHC", Fraction(1, 3)), "Q": ("CTVA", Fraction(1))}
    assert set(zip(extra.origin, extra.candidate)) == {(o, v[0]) for o, v in links.items()}
    rows = []
    for pair in extra.itertuples():
        event = positives.set_index("origin").loc[pair.origin]
        relative = links[pair.origin][1]
        ratio = Fraction(event.effective)
        expected = ratio / relative
        roster = pd.read_csv(CACHE/(str(event.snapshot)+".csv"), dtype=str)
        ids = [pair.origin, event.candidate, pair.candidate]
        roster = roster[roster.symbol.isin(ids)][["symbol", "identifier"]].copy()
        roster.identifier = roster.identifier.map(complete_key)
        amounts = holdings(str(event.period), roster)
        counts = amounts[(amounts >= 20).all(axis=1)]
        y, x, z = [counts[k] for k in ids]
        direct = consistent(x, y, ratio)
        sibling = consistent(z, y, expected)
        older = consistent(x, z, relative)
        rows.append(dict(origin=pair.origin, parent=event.candidate, other=pair.candidate,
                         estimated=pair.estimate, implied=str(expected), all_three=len(x),
                         child_parent=int(direct.sum()), child_other=int(sibling.sum()),
                         parent_other=int(older.sum()), joint=int((direct & sibling & older).sum()),
                         child_other_only=int((sibling & ~direct).sum()),
                         child_parent_only=int((direct & ~sibling).sum())))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    report = audit()
    print(report.to_string(index=False))
    report.to_csv(OUT/"family.csv", index=False, lineterminator="\n")
