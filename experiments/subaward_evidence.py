"""Build dated labels from federal records and evaluate frozen top-ten lists."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from experiments.subaward_rankings import DEST, K

CACHE = Path(__file__).resolve().parents[1] / "reports/_build/subaward_cohort"
SOURCES = DEST / "issuer_crosswalk.csv"
AWARD = "https://www.usaspending.gov/award/"


def legal_key(name):
    parts = re.findall(r"[A-Z0-9]+", name.upper())
    if parts and parts[-1] == "THE":
        parts = parts[:-1]
    if parts and parts[0] == "THE":
        parts = parts[1:]
    joined = " ".join(parts)
    return re.sub(r" (INCORPORATED|CORPORATION|COMPANY|INC|CORP|CO|L L C|LLC|PLC)$", "", joined)


def issuer_map():
    entries = {}
    for row in pd.read_csv(SOURCES, dtype=str).itertuples(index=False):
        if not row.source.startswith("https://") or row.first_date > row.last_date:
            raise ValueError(f"Invalid crosswalk evidence for {row.name}")
        entries.setdefault(legal_key(row.name), []).append(row)
    if not entries:
        raise ValueError("Issuer crosswalk is empty")
    return entries


def records_from_snapshot(year, read_file):
    manifest = json.loads((DEST.parent / "subaward_manifest.json").read_text(encoding="utf-8"))
    months = [month for month in manifest if month["month"].startswith(f"{year}-")]
    for month in months:
        content = read_file(f"{month['month']}.json")
        if hashlib.sha256(content).hexdigest() != month["sha256"]:
            raise ValueError(f"Federal snapshot changed for {month['month']}")
        yield from json.loads(content)["results"]


def raw_rows(year):
    archive = DEST / "federal_sources.zip"
    if archive.exists():
        with ZipFile(archive) as frozen:
            yield from records_from_snapshot(year, frozen.read)
    else:
        yield from records_from_snapshot(year, lambda name: (CACHE / name).read_bytes())


def resolve(entries, name, day):
    active = [row for row in entries.get(legal_key(name or ""), [])
              if row.first_date <= day <= row.last_date]
    if len({row.ticker for row in active}) > 1:
        raise ValueError(f"Conflicting dated owners for {name} on {day}")
    return (active[0].ticker, active[0].source) if active else ("", "")


def frozen_ranks(year, **options):
    path = DEST / f"rankings_{year}.csv"
    compressed = path.with_suffix(".csv.gz")
    content = gzip.decompress(compressed.read_bytes()) if compressed.exists() else path.read_bytes()
    clean = content.replace(b"\r\n", b"\n")
    manifest = json.loads((DEST / f"rankings_{year}.json").read_text())
    if hashlib.sha256(clean).hexdigest() != manifest["rankings_sha256"]:
        raise ValueError("Ranking does not match the pre-evidence freeze")
    return pd.read_csv(io.BytesIO(clean), **options), manifest


def adjudicate(year):
    entries = issuer_map()
    rows = []
    for award in raw_rows(year):
        prime_id = award["prime_award_generated_internal_id"]
        subaward = award["Sub-Award ID"]
        prime_name, supplier_name = award["Prime Recipient Name"], award["Sub-Awardee Name"]
        day = award["Sub-Award Date"][:10]
        origin, origin_source = resolve(entries, prime_name, day)
        candidate, candidate_source = resolve(entries, supplier_name, day)
        rows.append((prime_id, subaward, award["internal_id"], day, award["Sub-Award Amount"],
                     prime_name, award["Prime Award Recipient UEI"], supplier_name,
                     award["Sub-Recipient UEI"], origin, candidate, origin_source, candidate_source,
                     AWARD + prime_id if prime_id else ""))
    ledger = pd.DataFrame(rows, columns=[
        "prime_id", "subaward_id", "record_id", "date", "amount", "prime_name", "prime_uei",
        "supplier_name", "supplier_uei", "origin", "candidate", "origin_evidence",
        "candidate_evidence", "award_url"])
    membership, _ = frozen_ranks(year, usecols=["origin"])
    roster = set(membership.origin)
    fields = ["prime_id", "subaward_id"]
    valid = ledger[ledger.prime_id.notna() & ledger.subaward_id.notna()].copy()
    valid = valid[valid.prime_id.ne("") & valid.subaward_id.ne("")]
    counts = valid.groupby(fields)[["prime_uei", "supplier_uei"]].transform("nunique")
    valid["conflict"] = counts.max(axis=1).gt(1)
    decisions = valid.sort_values(["date", "record_id"]).drop_duplicates(fields, keep="last").copy()
    decisions["status"] = np.select(
        [decisions.conflict, decisions.amount.le(0),
         decisions.origin.eq("") | decisions.candidate.eq(""),
         decisions.origin.eq(decisions.candidate),
         ~decisions.origin.isin(roster) | ~decisions.candidate.isin(roster)],
        ["identity_conflict", "nonpositive", "unresolved", "intra_parent", "outside_price_roster"],
        default="covered")
    ledger["status"] = decisions.status.reindex(ledger.index).fillna("repeated_or_missing_key")
    ledger.to_csv(DEST / f"evidence_{year}.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    print(year, ledger.status.value_counts().to_dict())


def evaluate(year):
    prices, manifest = frozen_ranks(year)
    enrollment = prices.groupby(["origin", "method"]).size()
    if not enrollment.eq(K).all() or len(prices) != manifest["rows"]:
        raise ValueError("Incomplete equal-budget rankings")

    def confirmed(group_year):
        ledger = pd.read_csv(DEST / f"evidence_{group_year}.csv")
        return ledger.loc[ledger.status.eq("covered"), ["origin", "candidate"]].drop_duplicates()

    labels = confirmed(year)
    matches = prices.merge(labels.assign(confirmed=True), how="left", on=["origin", "candidate"],
                           validate="many_to_one")
    matches["confirmed"] = matches.confirmed.eq(True)
    if year == 2025:
        old = confirmed(2024).assign(previous=True)
        matches = matches.merge(old, how="left", on=["origin", "candidate"], validate="many_to_one")
        matches["new"] = matches.confirmed & ~matches.previous.eq(True)
    else:
        matches["new"] = False
    hits = matches.groupby(["origin", "method"]).confirmed.sum().unstack()
    baseline = int(hits.pearson_full.sum())
    ceiling = int(labels.groupby("origin").size().clip(upper=K).sum())
    draws = np.random.default_rng(417700).integers(len(hits), size=(10000, len(hits)))
    rows = []
    for method in hits:
        delta = (hits[method] - hits.pearson_full).to_numpy()
        lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
        recovered = int(hits[method].sum())
        new = int(matches.loc[matches.method.eq(method), "new"].sum()) if year == 2025 else None
        rows.append((year, method, len(hits), K*len(hits), len(labels), recovered, new, ceiling,
                     recovered/baseline if baseline else np.nan, ceiling/baseline if baseline else np.nan,
                     float(delta.mean()), float(lo), float(hi)))
    report = pd.DataFrame(rows, columns=["year", "method", "origins", "review_slots", "covered_ties",
        "hits", "new_hits", "oracle_hits", "ratio_vs_pearson", "max_ratio", "delta_per_ten", "lo95", "hi95"])
    report.to_csv(DEST / f"results_{year}.csv", index=False)
    matches.loc[matches.confirmed].to_csv(DEST / f"confirmed_ranks_{year}.csv", index=False)
    print(report.to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=["adjudicate", "evaluate"])
    cli.add_argument("year", type=int, choices=[2024, 2025])
    args = cli.parse_args()
    {"adjudicate": adjudicate, "evaluate": evaluate}[args.stage](args.year)
