"""Read prior-year boiler measurements and coal assays for the supply attribution test."""
import calendar
import json
from io import BytesIO
from zipfile import ZipFile

import pandas as pd
from openpyxl import load_workbook

from experiments.correlation_review import digest
from experiments.extract_eia_mine_shipments import FIELDS, header_key
from experiments.fuel_disruption import CACHE, OUT as FUEL, mine_production

DEST = FUEL.parent / "fuel_signatures"
CHEM = ["heat", "sulfur", "ash"]
COAL = {"BIT", "SUB", "LIG", "ANT", "WC", "RC", "SC"}


def source(year):
    with ZipFile(CACHE / f"f923_{year}.zip") as z:
        name, = [n for n in z.namelist() if "schedules_2_3_4_5_" in n.lower()
                 and n.lower().endswith(".xlsx")]
        return load_workbook(BytesIO(z.read(name)), read_only=True, data_only=True)


def sheet(book, fragment, required):
    page, = [s for s in book.worksheets if fragment in s.title.lower()]
    rows = page.iter_rows(values_only=True)
    for row in rows:
        keys = list(map(header_key, row))
        if set(required) <= set(keys):
            return rows, {k: keys.index(k) for k in required}
    raise ValueError(f"Missing columns for {fragment}")


def receipts(book, year):
    columns = [FIELDS[k] for k in ("plant", "mine", "month", "quantity", "heat_per_unit")]
    columns += ["average_sulfur_content", "average_ash_content"]
    rows, ix = sheet(book, "fuel receipt", columns + ["fuel_group"])
    for row in rows:
        if str(row[ix["fuel_group"]]).strip().lower() == "coal":
            yield (year, *(row[ix[k]] for k in columns))


def boilers(book, year):
    prefixes = ["quantity_of_fuel_consumed", "mmbtu_per_unit", "sulfur_content", "ash_content"]
    months = [[f"{k}_{month.lower()}" for k in prefixes] for month in calendar.month_name[1:]]
    rows, ix = sheet(book, "boiler fuel", ["plant_id", "reported_fuel_type_code"] + sum(months, []))
    for row in rows:
        if str(row[ix["reported_fuel_type_code"]]).strip() in COAL:
            for i, fields in enumerate(months, 1):
                yield (year, row[ix["plant_id"]], i, *(row[ix[k]] for k in fields))


def write(frame, name):
    frame.to_csv(DEST / f"{name}.csv.gz", index=False, lineterminator="\n",
                 compression={"method": "gzip", "mtime": 0})


def build():
    DEST.mkdir(parents=True, exist_ok=True)
    old = json.loads((FUEL / "raw_shipment_sources.json").read_text())
    hashes = {r["file"]: r["sha256"] for r in old["files"]}
    hashes.update({r["file"]: r["sha256"] for r in json.loads(
        (FUEL / "source_files.json").read_text()) if r["file"] == "MinesProdQuarterly.zip"})
    inputs = {}
    burns, deliveries = [], []
    for year in range(2019, 2025):
        name = f"f923_{year}.zip"
        inputs[name] = digest(CACHE / name)
        if inputs[name] != hashes[name]:
            raise ValueError(name)
        book = source(year)
        try:
            burns.extend(boilers(book, year))
            deliveries.extend(receipts(book, year))
        finally:
            book.close()
        print(year, len(burns), len(deliveries), flush=True)
    fields = ["month", "tons", *CHEM]
    for name, data, cols in [("boilers", burns, ["year", "plant", *fields]),
                             ("assays", deliveries, ["year", "plant", "mine", *fields])]:
        df = pd.DataFrame(data, columns=cols).apply(pd.to_numeric, errors="coerce")
        df = df[df.plant.gt(0) & df.month.between(1, 12) & df.tons.ge(0)].copy()
        if name == "assays":
            df = df[df.mine.between(1, 9_999_999) & df.mine.mod(1).eq(0) & df.tons.gt(0)].copy()
            df["mine"] = df.mine.astype(int)
        write(df.astype({"plant": int, "month": int}), name)
    name = "MinesProdQuarterly.zip"
    inputs[name] = digest(CACHE / name)
    if inputs[name] != hashes[name]:
        raise ValueError(name)
    prod = mine_production(2019, 2024)
    write(prod.rename_axis(index="quarter", columns="mine").stack().rename("tons").reset_index(), "supply")
    (DEST / "sources.json").write_text(json.dumps(inputs, indent=2)+"\n")


if __name__ == "__main__":
    build()
