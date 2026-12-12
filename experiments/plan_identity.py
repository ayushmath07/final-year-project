"""Post-freeze check of Schedule A identities against the main Form 5500 reports."""
import argparse
import json
import re
from zipfile import ZipFile

import pandas as pd

from experiments.plan_inputs import CACHE, DOL, OUT, fetch
from experiments.correlation_review import digest


def namekey(value):
    return re.sub("[^A-Z0-9]", "", value.upper().replace("&", "AND"))


def inspect(year):
    name = f"filings_{year}.zip"
    url = DOL.format(year).replace("F_SCH_A", "F_5500")
    fields = ["ACK_ID", "SPONSOR_DFE_NAME", "SPONS_DFE_EIN", "DATE_RECEIVED",
              "FORM_PLAN_YEAR_BEGIN_DATE", "FORM_TAX_PRD"]
    with ZipFile(CACHE / name) as z:
        raw, = [n for n in z.namelist() if n.lower().endswith(".csv")]
        with z.open(raw) as stream:
            master = pd.read_csv(stream, encoding="latin1", usecols=fields, dtype=str)
    issuers = pd.read_csv(OUT / "issuers.csv", dtype=str)
    rows = pd.read_csv(OUT / f"records_{year}.csv.gz", dtype=str)
    joined = rows.merge(issuers, on="ticker", validate="many_to_one")
    joined = joined.merge(master, on="ACK_ID", how="left", validate="many_to_one")
    dates = pd.to_datetime(joined.DATE_RECEIVED, errors="coerce")
    valid = (joined.SPONS_DFE_EIN.eq(joined.ein)
             & joined.FORM_PLAN_YEAR_BEGIN_DATE.eq(f"{year}-01-01")
             & joined.FORM_TAX_PRD.eq(f"{year}-12-31")
             & dates.between(f"{year}-01-01", f"{year+1}-12-31"))
    print(year, len(rows), valid.sum(), dates.min(), dates.max(), joined.ACK_ID.nunique())
    check = joined[["ticker", "name", "SPONSOR_DFE_NAME"]].drop_duplicates()
    distinct = check[check.apply(lambda r: namekey(r["name"])[:6] != namekey(r.SPONSOR_DFE_NAME)[:6], axis=1)]
    print(distinct.to_string(index=False))
    summary = joined[["ticker", "ACK_ID", "SPONSOR_DFE_NAME", "DATE_RECEIVED"]].copy()
    summary["verified"] = valid
    summary.drop_duplicates().sort_values(["ticker", "ACK_ID"]).to_csv(
        OUT / f"main_{year}.csv", index=False, lineterminator="\n")
    return dict(url=url, sha256=digest(CACHE / name), rows=len(rows), verified=int(valid.sum()),
                reports=joined.ACK_ID.nunique())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    if parser.parse_args().download:
        for y in [2022, 2024]:
            fetch(f"filings_{y}.zip", DOL.format(y).replace("F_SCH_A", "F_5500"))
    audit = {str(year): inspect(year) for year in [2022, 2024]}
    (OUT / "identity.json").write_text(json.dumps(audit, indent=2)+"\n")
