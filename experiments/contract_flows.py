"""Reconstruct subcontracts from coarsened company totals, then test recurrence."""
import calendar
import hashlib
import sys
import time
from pathlib import Path
import requests
import pandas as pd
import numpy as np

from experiments.download_subaward_cohort import API, FIELDS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/research/contract_flows"
CACHE = ROOT / "reports/_build/flows"


def download(year, pages=10, months=12):
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    with requests.Session() as session:
        for month in range(1,months+1):
            start = f"{year}-{month:02}-01"
            end = f"{year}-{month:02}-{calendar.monthrange(year,month)[1]}"
            for page in range(1, pages+1):
                path = CACHE / f"{start}_{page}.json"
                query = dict(subawards=True, page=page, limit=100, sort="Sub-Award Amount",
                             order="desc", fields=FIELDS,
                             filters=dict(award_type_codes=list("ABCD"),
                                          time_period=[dict(start_date=start,end_date=end)]))
                if not path.exists():
                    for attempt in range(5):
                        try:
                            r = session.post(API, json=query, timeout=90)
                        except (requests.Timeout, requests.ConnectionError):
                            if attempt == 4:
                                raise
                            time.sleep(2**attempt)
                            continue
                        if r.ok:
                            break
                        time.sleep(2**attempt)
                    r.raise_for_status()
                    path.write_bytes(r.content)
                    time.sleep(.1)
                import json
                rows = json.loads(path.read_bytes())["results"]
                records.extend(rows)
                if len(rows)<100:
                    break
            print(start,len(records),flush=True)
    df = pd.DataFrame(records).drop_duplicates()
    df = df.rename(columns={"Prime Award Recipient UEI":"buyer","Sub-Recipient UEI":"vendor",
                  "Sub-Award Date":"date","Sub-Award Amount":"amount",
                  "Prime Recipient Name":"pname","Sub-Awardee Name":"sname",
                  "prime_award_generated_internal_id":"award","Sub-Award ID":"sub"})
    for c in ("buyer","vendor"):
        df = df[df[c].str.fullmatch("[A-Z0-9]{12}",na=False)]
    df = df[(df.amount>0)&(df.buyer!=df.vendor)]
    assert df.date.str.startswith(str(year)).all()
    df = df.sort_values("amount",kind="stable").drop_duplicates(
        ["date","buyer","vendor","award","sub"],keep="last").sort_values(["date","internal_id"])
    save(df[["internal_id","date","buyer","vendor","amount","award","sub","pname","sname"]],f"flows_{year}_{months}")


def save(df,name):
    path = OUT / f"{name}.csv.gz"
    if path.exists():
        raise FileExistsError(path)
    df.to_csv(path,index=False,compression={"method":"gzip","mtime":0})
    print(path.name, len(df), hashlib.sha256(path.read_bytes()).hexdigest())


def read(name):
    return pd.read_csv(OUT / f"{name}.csv.gz", dtype={"buyer":str,"vendor":str})


if __name__ == "__main__":
    download(int(sys.argv[1]), months=int(sys.argv[2]) if len(sys.argv)>2 else 12)
