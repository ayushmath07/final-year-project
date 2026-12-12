"""Post-evaluation audit of exact conversion terms and false competition for review slots."""
from fractions import Fraction

import pandas as pd

from experiments.conversion_inputs import OUT, DATES, panel
from experiments.conversion_rank import holdings
from experiments.conversion_evidence import evaluate


def audit():
    _, reviews, _ = evaluate()
    cases = pd.read_csv(OUT/"adjudication.csv").set_index("key")
    book = pd.read_csv(OUT/"identities.csv").set_index("key").security
    scores = pd.read_csv(OUT/"ranks.csv.gz")
    concentration = pd.read_csv(OUT/"concentration.csv").set_index("origin")
    matches = reviews[reviews.hit]
    ids = pd.Index(book.loc[sorted(set(matches.key) | set(matches.choice))].values)
    managers, _ = panel()
    before, after = [pd.DataFrame(holdings(day, managers, ids).toarray(), columns=ids)
                     for day in DATES]
    results = []
    for row in matches.itertuples():
        source, dest = book[row.key], book[row.choice]
        terms = cases.loc[row.key, "terms"].split()
        if row.kind == "exit":
            ratio = Fraction(terms[terms.index("shares")-1])
            x, y = before[source], (after[dest]-before[dest]).clip(lower=0)
        else:
            ratio = Fraction(1, int(terms[terms.index("per")+1]))
            x, y = after[dest], after[source]
        fitted = Fraction(row.estimate)
        def support(rate):
            residual = abs(y * rate.denominator - x * rate.numerator)
            return ((x >= 20) & (y >= 20) & (residual <= rate.denominator)).sum()
        if support(fitted) != row.consensus:
            raise ValueError("Could not reproduce witness count")
        rivals = scores[(scores.origin == source) & (scores.candidate != dest)]
        results.append(dict(origin=row.filer_name, partner=row.partner_name,
                            documented=str(ratio), estimated=row.estimate,
                            error_pct=100*abs(float(fitted/ratio-1)),
                            documented_support=support(ratio), fitted_support=support(fitted),
                            best_rival=rivals.consensus.max(),
                            dominant=concentration.at[source, "dominant"]))
    return pd.DataFrame(results)


if __name__ == "__main__":
    table = audit()
    print(table.to_string(index=False))
    table.to_csv(OUT/"audit.csv", index=False, lineterminator="\n")
