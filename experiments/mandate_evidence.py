"""Map report identifiers to frozen issuer keys, then compare the sealed predictions."""
import argparse
import json

import duckdb
import numpy as np
import pandas as pd

from experiments.correlation_review import digest
from experiments.mandate_inputs import CACHE, OUT
from experiments.paired_exposure import METHODS, digest_key
from experiments.plan_evidence import assignment_moments


def sector_audit(panel, links):
    """Post-outcome diagnostic only. Never used by the ranker."""
    sectors = pd.read_csv(OUT / "sectors.csv").set_index("ticker").sector
    groups = {"all": panel, "paired_top10": panel[panel.paired_rank <= 10],
              "pearson_top10": panel[panel.pearson_rank <= 10],
              "log_threshold": panel[panel.paired >= np.log(489/.05)],
              "largest": links[links.kind == "largest"],
              "overweight": links[links.kind == "overweight"]}
    rows = []
    for label, group in groups.items():
        a, b = group.origin.map(sectors), group.candidate.map(sectors)
        if a.isna().any() or b.isna().any():
            raise ValueError("Missing sector")
        hits = group[["origin", "candidate"]].merge(
            groups["largest"][["origin", "candidate"]], validate="one_to_one")
        rows.append(dict(group=label, pairs=len(group), origins=group.origin.nunique(),
                         same_sector=a.eq(b).sum(), largest_hits=len(hits)))
    pd.DataFrame(rows).to_csv(OUT / "sector_audit.csv", index=False, lineterminator="\n")


def roster(out=OUT):
    frame = pd.read_csv(out / "issuers.csv")
    return frame[frame.eligible].copy()


def extract(*, cache=CACHE, out=OUT, period="30-JUN-2024"):
    wiki = pd.read_csv(cache/"wikipedia.csv")
    wiki["ticker"] = wiki.Symbol.str.replace(".", "-", regex=False)
    wiki.rename(columns={"GICS Sector": "sector"})[["ticker", "sector"]].to_csv(
        out / "sectors.csv", index=False, lineterminator="\n")
    for f in json.loads((out/"filings_inputs.json").read_text()):
        if digest(cache / f["file"]) != f["sha256"]:
            raise ValueError("Filing source changed")
    ids = roster(out)
    filings = duckdb.read_parquet(str(cache/"submission.parquet")).df()
    filings["CIK"] = filings.CIK.astype(int)
    filings = filings[(filings.PERIODOFREPORT == period) & (filings.SUBMISSIONTYPE == "13F-HR")]
    issuers = ids[["CIK", "ticker"]].drop_duplicates().rename(columns={"ticker": "origin"})
    managers = filings.merge(issuers, on="CIK", validate="many_to_one")
    managers["filed"] = pd.to_datetime(managers.FILING_DATE, format="%d-%b-%Y")
    managers = managers.sort_values(["filed", "ACCESSION_NUMBER"]).drop_duplicates("CIK")
    table_data = duckdb.read_parquet(str(cache/"infotable.parquet"))
    rows = duckdb.sql("""
        SELECT t.ACCESSION_NUMBER, t.INFOTABLE_SK, m.origin, t.NAMEOFISSUER, t.TITLEOFCLASS,
               t.CUSIP, CAST(t.VALUE AS BIGINT) AS reported_value
        FROM table_data t JOIN managers m USING (ACCESSION_NUMBER)
        WHERE COALESCE(TRIM(t.PUTCALL),'')='' AND TRIM(t.SSHPRNAMTTYPE)='SH'
              AND CAST(t.VALUE AS BIGINT)>0
        """).df()
    rows["security_hash"] = rows.pop("CUSIP").str.strip().map(digest_key)
    rows = rows.merge(ids[["ticker", "security_hash"]], on="security_hash", how="left",
                      validate="many_to_one").rename(columns={"ticker": "candidate"})
    covered = rows[rows.candidate.notna() & rows.origin.ne(rows.candidate)].copy()
    if covered.duplicated(["ACCESSION_NUMBER", "INFOTABLE_SK"]).any():
        raise ValueError("Duplicate holding record")
    for label, group in [("all_share", rows), ("covered", covered)]:
        managers[label+"_rows"] = managers.origin.map(group.groupby("origin").size()).fillna(0).astype(int)
        managers[label+"_value"] = managers.origin.map(
            group.groupby("origin").reported_value.sum()).fillna(0).astype("int64")
    managers.sort_values("origin").to_csv(out/"managers.csv", index=False, lineterminator="\n")
    covered.sort_values(["origin","candidate","INFOTABLE_SK"]).to_csv(
        out/"evidence.csv.gz", index=False, lineterminator="\n", compression={"method": "gzip", "mtime": 0})
    print("Managers, positive share rows, eligible rows", len(managers), len(rows), len(covered))


def targets(positions, origins, index_weights):
    totals = positions.groupby(["origin", "candidate"]).reported_value.sum().unstack(fill_value=0)
    totals = totals.reindex(index=origins, columns=index_weights.index, fill_value=0)
    out = []
    for origin, values in totals.iterrows():
        actual = values.drop(origin)
        eligible = index_weights.drop(origin)
        weight = actual / max(1, actual.sum())
        gap = weight - eligible / eligible.sum()
        for kind, scores in [("largest", actual), ("overweight", gap)]:
            top = scores[scores > 0].sort_values(ascending=False, kind="stable").head(10)
            for j, ticker in enumerate(top.index, 1):
                out.append((kind, origin, ticker, j, actual[ticker], weight[ticker], gap[ticker]))
    return pd.DataFrame(out, columns="kind origin candidate position value share excess".split())


def frozen(out=OUT):
    meta = json.loads((out/"freeze.json").read_text())
    path = out/"ranks.csv.gz"
    if digest(path) != meta["rank_sha256"]:
        raise ValueError("Rankings changed")
    data = pd.read_csv(path, float_precision="round_trip")
    names = set(roster(out).ticker)
    if (len(data) != len(names)*(len(names)-1) or set(data.origin) != names
            or set(data.candidate) != names or data.candidate.eq(data.origin).any()
            or data.duplicated(["origin", "candidate"]).any()):
        raise ValueError("Incomplete frozen panel")
    return data


def evaluate():
    universe = roster().groupby("ticker").weight_pct.sum().sort_index()
    managers = pd.read_csv(OUT/"managers.csv")
    origins = managers.origin.to_list()
    records = pd.read_csv(OUT/"evidence.csv.gz")
    lookup = roster().set_index("security_hash").ticker
    if not (records.security_hash.map(lookup) == records.candidate).all():
        raise ValueError("Issuer mismatch")
    ranks = frozen()
    panel = ranks[ranks.origin.isin(origins)].sort_values(["origin","candidate"])
    assigned = targets(records, origins, universe)
    sector_audit(panel, assigned)
    classified = assigned.merge(panel[["origin", "candidate", *[m+"_rank" for m in METHODS]]],
                                on=["origin", "candidate"], validate="many_to_one", how="left")
    if classified.isna().any().any():
        raise ValueError("Unmatched label")
    classified.to_csv(OUT / "labels.csv", index=False, float_format="%.12g", lineterminator="\n")
    n = len(origins)
    draws = np.random.default_rng(6521).integers(n, size=(10000, n))
    result = []
    for kind, links in assigned.groupby("kind"):
        truth = pd.crosstab(links.origin, links.candidate).reindex(
            index=origins, columns=universe.index, fill_value=0).to_numpy(dtype=int)
        popularity = truth.sum(axis=0)
        leaders = np.argsort(-popularity, kind="stable")[:10]
        print(kind, "links, issuers, leaders", len(links), links.candidate.nunique(),
              list(zip(universe.index[leaders], popularity[leaders])))
        for k in [1, 3, 10]:
            hits = {}
            for method in ["pearson", *[m for m in METHODS if m != "pearson"]]:
                top = panel[panel[method+"_rank"] <= k]
                selected = pd.crosstab(top.origin, top.candidate).reindex(
                    index=origins, columns=universe.index, fill_value=0).to_numpy(dtype=int)
                if not np.all(selected.sum(1) == k):
                    raise ValueError("Incomplete budget")
                success = selected*truth
                hits[method] = success.sum(axis=1)
                expected, var = assignment_moments(selected, truth)
                row = dict(kind=kind, k=k, method=method, slots=k*n, eligible_pairs=len(links),
                           hits=success.sum(), other_hits=success.sum()-success[:, leaders].sum(),
                           oracle=np.minimum(k, truth.sum(axis=1)).sum(), constant=popularity[leaders[:k]].sum(),
                           uniform=k*len(links)/(len(universe)-1), perm_mean=expected, perm_sd=np.sqrt(var))
                for multiple in (1, 10):
                    diff = hits[method]-multiple*hits["pearson"]
                    lo, hi = np.quantile(diff[draws].mean(axis=1), [.025, .975])
                    row.update({f"diff{multiple}": diff.mean(), f"lo{multiple}": lo, f"hi{multiple}": hi})
                result.append(row)
    report = pd.DataFrame(result)
    print(report[report.k == 10].round(3).to_string(index=False))
    report.to_csv(OUT / "results.csv", index=False, float_format="%.10g", lineterminator="\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--extract", action="store_true")
    if cli.parse_args().extract:
        extract()
    evaluate()
