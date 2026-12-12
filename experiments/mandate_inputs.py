"""Source snapshots for the equity mandate experiment."""
import argparse
import json
from pathlib import Path

import requests

from experiments.correlation_review import digest

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "reports/_build/mandates"
OUT = ROOT / "reports/research/mandates"
SP = ("https://raw.githubusercontent.com/riazarbi/sp500-scraper/"
      "ea45780d708ad279629ce2f9dd20cb86e7ba6505/{}/sp500/csv/20240628.csv")
HF = "https://huggingface.co/datasets/syncster-data/economic-data/resolve/main/sec/form13f/"
QUARTER = "01jun2024-31aug2024.parquet"


def download(stage, *, cache=CACHE, out=OUT, sp=SP, quarter=QUARTER):
    out.mkdir(exist_ok=True, parents=True)
    cache.mkdir(exist_ok=True, parents=True)
    if stage == "roster":
        files = {f"{s}.csv": sp.format(s) for s in ("wikipedia", "ishares", "tidyquant")}
    else:
        files = {f"{s}.parquet": HF + s + "/" + quarter for s in ("submission", "infotable")}
    records = []
    for file, url in files.items():
        target = cache / file
        if not target.is_file():
            with requests.get(url, timeout=120) as r:
                r.raise_for_status()
                if file.endswith(".parquet") and not (r.content[:4] == r.content[-4:] == b"PAR1"):
                    raise ValueError("Unexpected filing archive")
                target.write_bytes(r.content)
        records.append(dict(file=file, url=url, sha256=digest(target), size=target.stat().st_size))
        print(file, target.stat().st_size, flush=True)
    manifest = out / (stage + "_inputs.json")
    if manifest.exists() and records != json.loads(manifest.read_text()):
        raise ValueError("Input has changed since the archived snapshot")
    manifest.write_text(json.dumps(records, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["roster", "filings"])
    download(parser.parse_args().stage)
