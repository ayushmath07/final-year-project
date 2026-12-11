"""Download versioned EIA tables and MSHA public records for the fuel-network study."""
import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "reports/_build/fuel_network"
PUDL = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/v2026.1.0/"
MSHA = "https://arlweb.msha.gov/OpenGovernmentData/DataSets/"
EIA = "https://www.eia.gov/electricity/data/eia923/archive/xls/"
SOURCES = {
    name + ".parquet": PUDL + name + ".parquet"
    for name in (
        "core_eia923__monthly_fuel_receipts_costs", "core_eia923__entity_coalmine",
        "core_eia923__monthly_generation_fuel",
        "core_eia860__scd_ownership", "core_eia860__scd_plants", "core_eia__entity_utilities",
    )
}
SOURCES.update({name: MSHA + name for name in (
    "OrdersIssued.zip", "MinesProdQuarterly.zip", "ControllerOperatorHistory.zip")})


def chunk(url, start, end, size, etag):
    headers = {"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity"}
    for attempt in range(3):
        try:
            params = {"part": f"{start}-{end}", "attempt": attempt}
            with requests.get(url, params=params, headers=headers, timeout=(15, 40)) as resp:
                resp.raise_for_status()
                if (resp.status_code != 206
                        or resp.headers.get("Content-Range") != f"bytes {start}-{end}/{size}"
                        or etag and resp.headers.get("ETag") not in (None, etag)
                        or len(resp.content) != end-start+1):
                    raise ValueError(f"Invalid range {start}-{end} for {url}")
                return resp.content
        except (requests.RequestException, ValueError):
            if attempt == 2:
                raise


def acquire(name, url, pool):
    target = CACHE / name
    if not target.is_file():
        head = requests.head(url, timeout=20, allow_redirects=True)
        head.raise_for_status()
        size = int(head.headers["Content-Length"])
        block = 1_500_000
        parts = [(start, min(start + block, size) - 1) for start in range(0, size, block)]
        etag = head.headers.get("ETag")
        temporary = target.with_suffix(".partial")
        with temporary.open("wb") as stream:
            for start in range(0, len(parts), 6):
                futures = [pool.submit(chunk, url, a, b, size, etag) for a, b in parts[start:start+6]]
                for future in futures:
                    stream.write(future.result())
        temporary.replace(target)
    if name.endswith(".zip"):
        with ZipFile(target) as archive:
            if archive.testzip() is not None:
                raise ValueError(f"Invalid archive {target}")
    else:
        with target.open("rb") as stream:
            stream.seek(-4, 2)
            if stream.read() != b"PAR1":
                raise ValueError(f"Invalid parquet file {target}")
    record = {"file": name, "url": url, "bytes": target.stat().st_size,
              "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
    print(name, record["bytes"], flush=True)
    return record


def main(sources, manifest):
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as ranges:
        with ThreadPoolExecutor(max_workers=3) as files:
            jobs = [files.submit(acquire, name, url, ranges) for name, url in sources.items()]
            records = [job.result() for job in jobs]
    (CACHE / manifest).write_text(json.dumps(records, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts", nargs="+", type=int, choices=range(2014, 2025))
    args = parser.parse_args()
    if args.receipts:
        names = sorted({f"f923_{year}.zip" for year in args.receipts})
        main({name: EIA + name for name in names}, "raw_receipt_files.json")
    else:
        main(SOURCES, "inputs.json")
