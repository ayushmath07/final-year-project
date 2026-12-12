"""Download DOL Schedule A and dated issuer metadata without exposing plan participants."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "reports/_build/plan_network"
OUT = ROOT / "reports/research/plan_network"
ROSTER = ("https://raw.githubusercontent.com/datasets/s-and-p-500-companies/"
          "a9ae84af4152b8d9a7ef821eccda708a7a44469e/data/constituents.csv")
HF = "https://huggingface.co/datasets/syncster-data/economic-data/resolve/main/sec/financial_statements/sub/"
DOL = "https://askebsa.dol.gov/FOIA%20Files/{0}/Latest/F_SCH_A_{0}_Latest.zip"


def fetch(name, url):
    path = CACHE / name
    if not path.exists():
        with requests.get(url, timeout=90) as r:
            r.raise_for_status()
            data = r.content
        if name.endswith(".parquet") and not (data.startswith(b"PAR1") and data.endswith(b"PAR1")):
            raise ValueError("Unexpected SEC file")
        if name.endswith(".zip") and not data.startswith(b"PK"):
            raise ValueError("Unexpected schedule archive")
        path.write_bytes(data)
    if name.endswith(".zip"):
        with ZipFile(path) as z:
            if z.testzip() is not None:
                raise ValueError("Invalid ZIP")
    print(name, path.stat().st_size, flush=True)
    return dict(file=name, url=url, sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def download(stage):
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if stage == "reference":
        sources = {"roster.csv": ROSTER, "plans_2022.zip": DOL.format(2022)}
        sources.update({f"2023q{q}.parquet": HF + f"2023q{q}.parquet" for q in range(1, 5)})
    else:
        sources = {"plans_2024.zip": DOL.format(2024)}
    inputs = [fetch(k, v) for k, v in sources.items()]
    manifest = OUT / f"{stage}_inputs.json"
    if manifest.exists() and json.loads(manifest.read_text()) != inputs:
        raise ValueError("Source differs from snapshot")
    manifest.write_text(json.dumps(inputs, indent=2) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=["reference", "test"])
    download(cli.parse_args().stage)
