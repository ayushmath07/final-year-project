"""Reveal security names only once the predictions have been frozen."""
import json

import duckdb
import pandas as pd

from experiments.conversion_inputs import OUT, DATES, CACHE, panel
from experiments.conversion_rank import cohort, METHODS
from experiments.correlation_review import digest


def frozen(out=OUT, methods=METHODS):
    metadata = json.loads((out/"freeze.json").read_text())
    path = out/"ranks.csv.gz"
    if digest(path) != metadata["rank_sha256"]:
        raise ValueError("Changed predictions")
    rows = pd.read_csv(path, float_precision="round_trip")
    cases = pd.read_csv(out/"cases.csv")
    if (len(rows) != metadata["pairs"] or rows.duplicated(["origin", "candidate"]).any()
            or not rows.groupby("origin").size().eq(metadata["candidates"]).all()
            or rows.candidate.nunique() != metadata["candidates"]
            or set(rows.origin) != set(cases.origin)
            or not rows.kind.eq(rows.origin.map(cases.set_index("origin").kind)).all()
            or set(rows.origin) & set(rows.candidate)):
        raise ValueError("Incomplete predictions")
    for method in methods:
        expected = rows.groupby("origin")[method].rank(method="first", ascending=False)
        if not expected.eq(rows[method+"_rank"]).all():
            raise ValueError("Changed ordering")
    return metadata, rows, cases


def decode(out=OUT, dates=DATES, methods=METHODS):
    _, rows, cases = frozen(out,methods)
    _, population = panel(dates)
    original, incumbents = cohort(population)
    assert cases.equals(original)
    assert set(incumbents) == set(rows.candidate)
    names = []
    for day, kind in zip(dates, ("exit", "arrival")):
        securities = cases.loc[cases.kind == kind, "origin"].to_list()
        if kind == "arrival":
            securities.extend(incumbents.tolist())
        target = pd.DataFrame({"security":securities})
        filings = pd.read_csv(CACHE/(day+"_filers.csv"))
        positions = duckdb.read_parquet(str(CACHE/(day+"_infotable.parquet")))
        labels = duckdb.sql("""
            WITH observed AS (
                SELECT sha256(trim(p.CUSIP)) AS security, trim(p.NAMEOFISSUER) AS issuer,
                       trim(p.TITLEOFCLASS) AS class_name,
                       count(distinct f.CIK) AS reports, min(p.ACCESSION_NUMBER) AS example
                FROM positions p JOIN filings f USING (ACCESSION_NUMBER)
                WHERE trim(p.SSHPRNAMTTYPE)='SH' AND coalesce(trim(p.PUTCALL),'')=''
                AND cast(p.SSHPRNAMT AS bigint)>0
                GROUP BY 1,2,3)
            SELECT * FROM observed JOIN target USING (security)
            QUALIFY row_number() OVER (PARTITION BY security ORDER BY reports DESC,
                                        issuer,class_name)=1 ORDER BY security
        """).df()
        if len(labels) != len(target):
            raise ValueError("Unmapped security key")
        names.append(labels.assign(period=day))
    book = pd.concat(names, ignore_index=True).sort_values("security")
    book["key"] = book.security.str[:10]
    if not book.key.is_unique:
        raise ValueError("Short key collision")
    book.to_csv(out/"identities.csv", index=False, lineterminator="\n")
    issuers = book.set_index("security").issuer
    classes = book.set_index("security").class_name
    cases["issuer"] = cases.origin.map(issuers)
    cases["class"] = cases.origin.map(classes)
    cases["key"] = cases.origin.str[:10]
    print(cases[["key","kind","n0","n1","issuer","class"]].to_string(index=False))


if __name__ == "__main__":
    decode()
