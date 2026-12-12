"""Evaluate frozen stock and disclosure rankings against June 2025 filings."""
import argparse

import numpy as np
import pandas as pd

from experiments import mandate_evidence as old
from experiments.plan_evidence import assignment_moments
from experiments.sector_split import CACHE, OUT, METHODS


def classify(labels, roster, ranks):
    prior_ids = set(old.roster().CIK)
    managers = pd.read_csv(old.OUT/"managers.csv")
    covered = set(managers.loc[managers.covered_rows > 0, "CIK"])
    cik = roster.drop_duplicates("ticker").set_index("ticker").CIK
    view = labels.merge(ranks[["origin", "candidate", "prior", *[m+"_rank" for m in METHODS]]],
                        on=["origin", "candidate"], how="left", validate="many_to_one")
    if view.isna().any().any():
        raise ValueError("Missing label rank")
    comparable = view.origin.map(cik).isin(covered) & view.candidate.map(cik).isin(prior_ids)
    view["status"] = np.select(
        [view.kind.ne("overweight"), ~comparable, view.prior.gt(100)],
        ["secondary", "unmatched", "recurring"], default="new_rank")
    return view.drop(columns="prior")


def matrix(rows, origins, names):
    return pd.crosstab(rows.origin, rows.candidate).reindex(
        index=origins, columns=names, fill_value=0).to_numpy(dtype=int)


def turnover(labels, roster, panel, origins):
    """Post-outcome audit. A top-ten entry can still be an old holding."""
    new = labels[labels.status == "new_rank"].copy()
    past = pd.read_csv(old.OUT/"evidence.csv.gz")

    def keys(data, ids):
        cik = ids.drop_duplicates("ticker").set_index("ticker").CIK
        return pd.MultiIndex.from_arrays([data[col].map(cik) for col in ("origin", "candidate")])

    new["previously_covered"] = keys(new, roster).isin(keys(past, old.roster()))
    new.to_csv(OUT/"turnover.csv", index=False, float_format="%.12g", lineterminator="\n")
    rows = []
    for origin in origins:
        available = panel[panel.origin == origin]
        entrants = new[new.origin == origin]
        old_count = int((available.prior > 100).sum())
        rows.append(dict(origin=origin, carry=old_count, entrants=len(entrants),
                         absent=int((~entrants.previously_covered).sum()),
                         ceiling=min(len(entrants), 10-old_count)))
    audit = pd.DataFrame(rows)
    audit.to_csv(OUT/"capacity.csv", index=False, lineterminator="\n")
    print("Maximum new ranks under full carry", audit.ceiling.sum())
    print("Missing in previous covered positions", audit.absent.sum())
    for method in METHODS:
        print(method, "hits on previously absent",
              ((new[method+"_rank"] <= 10) & ~new.previously_covered).sum())


def evaluate():
    roster = old.roster(OUT)
    weights = roster.groupby("ticker").weight_pct.sum().sort_index()
    names = weights.index
    sectors = roster.drop_duplicates("ticker").set_index("ticker").sector
    managers = pd.read_csv(OUT/"managers.csv")
    origins = managers.origin.tolist()
    data = pd.read_csv(OUT/"evidence.csv.gz")
    lookup = roster.set_index("security_hash").ticker
    accession = managers.set_index("ACCESSION_NUMBER").origin
    if (not data.security_hash.map(lookup).eq(data.candidate).all()
            or not data.ACCESSION_NUMBER.map(accession).eq(data.origin).all()
            or data.duplicated(["ACCESSION_NUMBER", "INFOTABLE_SK"]).any()
            or data.origin.eq(data.candidate).any() or len(data) != managers.covered_rows.sum()):
        raise ValueError("Invalid holding evidence")
    ranks = old.frozen(OUT)
    panel = ranks[ranks.origin.isin(origins)]
    labels = classify(old.targets(data, origins, weights), roster, panel)
    turnover(labels, roster, panel, origins)
    labels.to_csv(OUT/"labels.csv", index=False, float_format="%.12g", lineterminator="\n")
    same = np.equal.outer(sectors.loc[origins].to_numpy(), sectors.loc[names].to_numpy())
    n = len(origins)
    draws = np.random.default_rng(6521).integers(n, size=(10000, n))
    rows = []
    print("Managers, covered, distinct pairs", n, data.origin.nunique(),
          len(data.drop_duplicates(["origin", "candidate"])))
    for kind, links in labels.groupby("kind"):
        truth = matrix(links, origins, names)
        leaders = np.argsort(-truth.sum(axis=0), kind="stable")[:10]
        print(kind, len(links), links.candidate.nunique(), (truth*same).sum(),
              links.status.value_counts().to_dict())
        for k in (1, 3, 10):
            by_manager = {}
            for method in ("pearson", "split_pearson", *[m for m in METHODS if "pearson" not in m]):
                selected = matrix(panel[panel[method+"_rank"] <= k], origins, names)
                if not np.all(selected.sum(axis=1) == k):
                    raise ValueError("Unequal budget")
                success = selected * truth
                hits = by_manager[method] = success.sum(axis=1)
                expected, var = assignment_moments(selected, truth)
                row = dict(kind=kind, k=k, method=method, slots=n*k, targets=len(links),
                           hits=int(hits.sum()), other_hits=hits.sum()-success[:, leaders].sum(),
                           same_picks=(selected*same).sum(), same_hits=(success*same).sum(),
                           uniform=k*len(links)/(len(names)-1), oracle=np.minimum(k, truth.sum(1)).sum(),
                           perm_mean=expected, perm_sd=np.sqrt(max(0, var)))
                for status in ("recurring", "new_rank", "unmatched"):
                    row[status] = ((links.status == status) & (links[method+"_rank"] <= k)).sum()
                for base in ("pearson", "split_pearson"):
                    if base not in by_manager:
                        continue
                    for multiple in [1, 10]:
                        diff = hits - multiple * by_manager[base]
                        lo, hi = np.quantile(diff[draws].mean(axis=1), [.025, .975])
                        for label, val in zip(["mean", "lo", "hi"], [diff.mean(), lo, hi]):
                            row[f"{base}_{multiple}_{label}"] = val
                rows.append(row)
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT/"results.csv", index=False, float_format="%.10g", lineterminator="\n")
    print(frame[frame.k == 10].round(3).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true")
    if parser.parse_args().extract:
        old.extract(cache=CACHE, out=OUT, period="30-JUN-2025")
    evaluate()
