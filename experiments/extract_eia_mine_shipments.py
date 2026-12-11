"""Recover original shipment-level MSHA mine identifiers from EIA Form 923."""
import hashlib
import json
import re
from io import BytesIO
from zipfile import ZipFile

import pandas as pd
from openpyxl import load_workbook

from experiments.download_fuel_network import CACHE, ROOT

OUT = ROOT / "reports/research/fuel_network"
FIELDS = {
    "year": "year", "month": "month", "plant": "plant_id", "mine": "coalmine_msha_id",
    "fuel": "fuel_group", "quantity": "quantity", "heat_per_unit": "average_heat_content",
}


def header_key(value):
    return re.sub(r"[^a-z0-9]+", "_", str(value).lower()).strip("_")


def parse_receipts(workbook, year):
    pages = [sheet for sheet in workbook.worksheets
             if "fuel receipts" in sheet.title.lower() or "fuel receipt" in sheet.title.lower()]
    if len(pages) != 1:
        raise ValueError(f"Expected one fuel receipt sheet for {year}")
    lines = pages[0].iter_rows(values_only=True)
    for fields in lines:
        keys = [header_key(value) for value in fields]
        if set(FIELDS.values()).issubset(keys):
            positions = {name: keys.index(key) for name, key in FIELDS.items()}
            break
    else:
        raise ValueError(f"Missing shipment columns for {year}")
    records = [tuple(values[position] for position in positions.values()) for values in lines
               if str(values[positions["fuel"]]).strip().casefold() == "coal"]
    frame = pd.DataFrame(records, columns=positions)
    for name in ("year", "month", "mine", "plant", "quantity", "heat_per_unit"):
        frame[name] = pd.to_numeric(frame[name], errors="coerce")
    valid = (frame.year.eq(year) & frame.month.between(1, 12) & frame.plant.gt(0)
             & frame.mine.between(1, 9_999_999) & frame.mine.mod(1).eq(0)
             & frame.quantity.gt(0) & frame.heat_per_unit.gt(0))
    frame = frame.loc[valid].copy()
    frame["date"] = pd.to_datetime({"year": frame.year, "month": frame.month, "day": 1})
    frame["heat"] = frame.quantity * frame.heat_per_unit
    frame = frame.astype({"mine": int, "plant": int})
    return frame.groupby(["mine", "plant", "date"], as_index=False).heat.sum()


def main():
    manifest = json.loads((CACHE / "raw_receipt_files.json").read_text(encoding="utf-8"))
    tables = []
    for item in manifest:
        path = CACHE / item["file"]
        year = int(path.stem.rsplit("_", 1)[1])
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Archive changed for {year}")
        with ZipFile(path) as archive:
            files = [name for name in archive.namelist()
                     if "schedules_2_3_4_5_" in name.lower() and name.lower().endswith(".xlsx")]
            if len(files) != 1:
                raise ValueError(f"Expected one EIA-923 workbook in {path.name}: {files}")
            workbook = load_workbook(BytesIO(archive.read(files[0])), read_only=True, data_only=True)
            try:
                receipts = parse_receipts(workbook, year)
            finally:
                workbook.close()
        if receipts.empty:
            raise ValueError(f"No identified coal receipts parsed for {year}")
        print(year, len(receipts), receipts.mine.nunique(), flush=True)
        tables.append(receipts)
    combined = pd.concat(tables, ignore_index=True).sort_values(["date", "mine", "plant"])
    output = OUT / "coal_shipments.csv.gz"
    combined.to_csv(output, index=False, lineterminator="\n", float_format="%.10g",
                    compression={"method": "gzip", "mtime": 0})
    metadata = {"files": manifest, "output_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
                "rows": len(combined)}
    (OUT / "raw_shipment_sources.json").write_text(json.dumps(metadata, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
