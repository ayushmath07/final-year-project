"""Build two anonymized panels of share counts from the original 13F reports."""
import json
import duckdb
import pandas as pd
from experiments.allotment_inputs import CACHE, HF, ROOT, fetch
from experiments.correlation_review import digest

OUT = ROOT/"reports/research/conversions"
DATES = ("20251231", "20260331")
ARCHIVES = ("01dec2025-28feb2026", "01mar2026-31may2026")


def acquire():
    OUT.mkdir(exist_ok=True, parents=True)
    records = [fetch((date+"_"+table+".parquet", HF+table+"/"+archive+".parquet"))
               for date, archive in zip(DATES, ARCHIVES) for table in ("submission", "infotable")]
    manifest = OUT/"inputs.json"
    if manifest.exists() and json.loads(manifest.read_text()) != records:
        raise ValueError("Archive changed")
    manifest.write_text(json.dumps(records, indent=2)+"\n")


def build():
    for r in json.loads((OUT/"inputs.json").read_text()):
        if digest(CACHE/r["file"]) != r["sha256"]:
            raise ValueError("Archive mismatch")
    for day in DATES:
        reports = duckdb.read_parquet(str(CACHE/(day+"_submission.parquet"))).df()
        period = pd.Timestamp(day).strftime("%d-%b-%Y").upper()
        mask = reports.PERIODOFREPORT.eq(period) & reports.SUBMISSIONTYPE.eq("13F-HR")
        managers = reports.loc[mask].copy()
        managers["CIK"] = managers.CIK.astype(int)
        managers["filed"] = pd.to_datetime(managers.FILING_DATE, format="%d-%b-%Y")
        managers = managers.sort_values(["filed", "ACCESSION_NUMBER"]).drop_duplicates("CIK")
        positions = duckdb.read_parquet(str(CACHE/(day+"_infotable.parquet")))
        holdings = duckdb.sql("""
            SELECT f.CIK AS manager, sha256(trim(p.CUSIP)) AS security,
                   CAST(sum(cast(p.SSHPRNAMT AS bigint)) AS bigint) AS shares
            FROM positions p JOIN managers f USING (ACCESSION_NUMBER)
            WHERE trim(p.SSHPRNAMTTYPE)='SH' AND coalesce(trim(p.PUTCALL),'')=''
            AND cast(p.SSHPRNAMT AS bigint)>0 AND regexp_full_match(trim(p.CUSIP),'[A-Z0-9]{9}')
            GROUP BY 1,2
        """)
        holdings.write_parquet(str(CACHE/(day+"_counts.parquet")))
        managers[["CIK", "ACCESSION_NUMBER"]].to_csv(CACHE/(day+"_filers.csv"), index=False)


def panel():
    before, after = [duckdb.read_parquet(str(CACHE/(date+"_counts.parquet"))) for date in DATES]
    first, last = [pd.read_csv(CACHE/(date+"_filers.csv")).CIK for date in DATES]
    managers = pd.DataFrame(dict(manager=sorted(set(first) & set(last))))
    counts = duckdb.sql("""
        SELECT security, count(*) FILTER (WHERE t=0) AS n0, count(*) FILTER (WHERE t=1) AS n1
        FROM (SELECT manager,security,0 AS t FROM before UNION ALL
              SELECT manager,security,1 AS t FROM after)
        JOIN managers USING (manager) GROUP BY security ORDER BY security
    """).df().set_index("security")
    return managers.manager.to_numpy(), counts


if __name__ == "__main__":
    acquire()
    build()
    managers, counts = panel()
    print(len(managers), len(counts))
    for n in [50, 100, 150, 200, 250, 300, 500]:
        print(n, "dropouts, arrivals, incumbents",
              ((counts.n0 >= n) & (counts.n1 <= .05*counts.n0)).sum(),
              ((counts.n1 >= n) & (counts.n0 <= .05*counts.n1)).sum(),
              ((counts.n0 >= n) & (counts.n1 >= n)).sum())
