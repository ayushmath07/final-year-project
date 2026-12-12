"""Dated rosters and SEC manager share reports for the allocation study."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import time

import requests

from experiments.correlation_review import digest
from experiments.mandate_inputs import HF, ROOT, SP

OUT = ROOT / "reports/research/allotments"
CACHE = ROOT / "reports/_build/allotments"
DATES = ("20230105", "20230705", "20231003", "20240403", "20241001",
         "20251031", "20251104", "20260602", "20260630")
ARCHIVES = {
    "20230331": "2023q2",
    "20230930": "2023q4",
    "20231231": "01jan2024-29feb2024",
    "20240630": "01jun2024-31aug2024",
    "20240930": "01sep2024-30nov2024",
    "20251231": "01dec2025-28feb2026",
    "20260630": "01jun2026-31aug2026",
}


def fetch(item):
    file, url = item
    target = CACHE / file
    cached = ROOT / "reports/_build/mandates" / file.removeprefix("20240630_")
    if file.startswith("20240630_") and cached.exists() and not target.exists():
        shutil.copyfile(cached, target)
    if not target.exists():
        for attempt in range(3):
            try:
                response = requests.get(url, timeout=180)
                response.raise_for_status()
                if file.endswith(".parquet") and not (response.content[:4] == response.content[-4:] == b"PAR1"):
                    raise ValueError(file)
                target.write_bytes(response.content)
                break
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(2)
    print(file, target.stat().st_size, flush=True)
    return dict(file=file, url=url, size=target.stat().st_size, sha256=digest(target))


def download():
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    files = [(d+".csv", SP.format("tidyquant").replace("20240628", d)) for d in DATES]
    files.extend((d+"_"+table+".parquet", HF+table+"/"+archive+".parquet")
                 for d, archive in ARCHIVES.items() for table in ("submission", "infotable"))
    with ThreadPoolExecutor(3) as ex:
        data = list(ex.map(fetch, files))
    manifest = OUT/"inputs.json"
    if manifest.exists() and data != json.loads(manifest.read_text()):
        raise ValueError("Source file has changed")
    manifest.write_text(json.dumps(data, indent=2)+"\n")


if __name__ == "__main__":
    download()
