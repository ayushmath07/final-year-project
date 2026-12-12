"""Check whether a single largest holding controls every permutation comparison."""
import pandas as pd
from experiments.conversion_inputs import OUT, DATES, panel
from experiments.conversion_rank import cohort, holdings


def dominance(counts):
    x = sorted(map(int, counts))
    n = len(x)
    if n < 3 or x[0] < 0 or x[-1] == x[0]:
        raise ValueError("Need at least three varying nonnegative reported positions")
    total = sum(x)
    squares = sum(i*i for i in x)
    # Exact centered numerators, all multiplied by n to avoid division.
    minimum = n * sum(i*j for i,j in zip(x, reversed(x))) - total**2
    max_miss = n * (squares - (x[-1]-x[-2])**2) - total**2
    min_hit = n * (x[-1]**2 + sum(i*j for i,j in zip(x[:-1], reversed(x[:-1])))) - total**2
    denominator = n*squares - total**2
    return dict(rows=n, distinct=len(set(x)), largest_share=x[-1]/total,
                matched_lower=min_hit/denominator,
                unmatched_upper=max(abs(minimum), abs(max_miss))/denominator,
                dominant=min_hit>max(abs(minimum),abs(max_miss)))


def run():
    managers, counts = panel()
    cases, _ = cohort(counts)
    ids = pd.Index(cases.origin)
    panels = [holdings(day, managers, ids) for day in DATES]
    rows = []
    for i, event in enumerate(cases.itertuples()):
        x = panels[int(event.kind == "arrival")][:,i].data
        rows.append(dict(origin=event.origin, kind=event.kind, **dominance(x)))
    table = pd.DataFrame(rows)
    print(table.groupby("kind").dominant.agg(["sum","count"]))
    print(table.largest_share.describe())
    table.to_csv(OUT/"concentration.csv", index=False, lineterminator="\n")


if __name__ == "__main__":
    run()
