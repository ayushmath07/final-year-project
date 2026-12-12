"""Check frozen lists against identified EIA coal deliveries."""
import argparse
import json

import numpy as np
import pandas as pd

from experiments.correlation_review import digest
from experiments.download_fuel_network import CACHE, main as acquire
from experiments.extract_eia_mine_shipments import parse_receipts
from experiments.fuel_assays import DEST, FUEL, source, write
from experiments.fuel_signatures import METHODS

URL = "https://www.eia.gov/electricity/data/eia923/xls/f923_2025.zip"
KEY = ["plant", "mine"]


def extract():
    info = json.loads((CACHE / "fuel_2025.json").read_text())[0]
    if digest(CACHE / info["file"]) != info["sha256"] or info["url"] != URL:
        raise ValueError("Unexpected shipment archive")
    book = source(2025)
    try:
        data = parse_receipts(book, 2025)
    finally:
        book.close()
    if set(data.date.dt.month) != set(range(1, 13)):
        raise ValueError("Incomplete shipment months")
    write(data, "shipments_2025")
    info.update(rows=len(data), extracted_sha256=digest(DEST / "shipments_2025.csv.gz"))
    (DEST / "shipment_source.json").write_text(json.dumps(info, indent=2)+"\n")


def frozen(year):
    path = DEST / f"ranks_{year}.csv.gz"
    meta = json.loads((DEST / f"freeze_{year}.json").read_text())
    if digest(path) != meta["sha256"]:
        raise ValueError("Rankings differ from freeze")
    ranks = pd.read_csv(path)
    if ranks.duplicated(KEY).any() or len(ranks) != meta["pairs"]:
        raise ValueError("Pair mismatch")
    for m in METHODS:
        order = ranks.sort_values(["plant", m, "mine"], ascending=[True, False, True])
        if not order.groupby("plant").cumcount().add(1).eq(order[m+"_rank"]).all():
            raise ValueError("Bad ordering for "+m)
    return ranks


def labels(year):
    past = pd.read_csv(FUEL / "coal_shipments.csv.gz", parse_dates=["date"])
    if year == 2025:
        file = DEST / "shipments_2025.csv.gz"
        if digest(file) != json.loads((DEST / "shipment_source.json").read_text())["extracted_sha256"]:
            raise ValueError("Incorrect shipment file")
        target = pd.read_csv(file)
    else:
        target = past[past.date.dt.year == year]
    history = past[past.date.dt.year < year][KEY].drop_duplicates()
    annual = target.groupby(KEY, as_index=False).heat.sum()
    annual["first_seen"] = ~pd.MultiIndex.from_frame(annual[KEY]).isin(pd.MultiIndex.from_frame(history))
    return annual


def evaluate(year):
    ranks = frozen(year)
    edges = labels(year)
    ledger = edges.merge(ranks[KEY+[m+"_rank" for m in METHODS]], how="left", on=KEY, validate="one_to_one")
    ledger["enrolled"] = ledger.plant.isin(ranks.plant)
    ledger["covered"] = ledger[METHODS[0]+"_rank"].notna()
    ledger.to_csv(DEST / f"evidence_{year}.csv", index=False, lineterminator="\n")
    plants = np.sort(ranks.plant.unique())
    draws = np.random.default_rng(6512).integers(len(plants), size=(10000, len(plants)))
    print(year, "annual, enrolled, covered, first seen covered", len(edges), ledger.enrolled.sum(),
          ledger.covered.sum(), (ledger.covered & ledger.first_seen).sum())
    print("sites", edges.plant.nunique(), edges.mine.nunique(), "covered plants", ledger.loc[
        ledger.covered, "plant"].nunique())
    rows = []
    for k in (1, 10):
        hits = {m: ledger[ledger[m+"_rank"] <= k] for m in METHODS}
        pooled = pd.concat(list(hits.values())).groupby("mine").size()
        leader = int(pooled.idxmax())
        ceiling = int(ledger[ledger.covered].groupby("plant").size().clip(upper=k).sum())
        counts = {m: h.groupby("plant").size().reindex(plants, fill_value=0).to_numpy()
                  for m, h in hits.items()}
        primary = counts[METHODS[0]]
        for method, h in hits.items():
            base = counts[method]
            record = dict(year=year, k=k, method=method, slots=k*len(plants), ceiling=ceiling,
                          hits=len(h), suppliers=h.mine.nunique(), first_seen=h.first_seen.sum(),
                          removed_mine=leader, other_hits=h.mine.ne(leader).sum(),
                          primary_ratio=primary.sum()/len(h) if len(h) else np.nan)
            for mult in (1, 10):
                delta = primary - mult*base
                lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
                record.update({f"delta_{mult}": delta.mean(), f"lo_{mult}": lo, f"hi_{mult}": hi})
            rows.append(record)
    report = pd.DataFrame(rows)
    report.to_csv(DEST / f"results_{year}.csv", index=False, lineterminator="\n", float_format="%.10g")
    print(report.round(4).to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=["download", "extract", "evaluate"])
    choice = cli.parse_args().stage
    if choice == "download":
        acquire({"f923_2025.zip": URL}, "fuel_2025.json")
    elif choice == "extract":
        extract()
    else:
        for year in (2022, 2025):
            evaluate(year)
