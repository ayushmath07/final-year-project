"""Archive federal contract subawards for an independent commercial-link benchmark."""
import calendar
import hashlib
import json
from pathlib import Path

import requests

API = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
OUT = Path(__file__).resolve().parents[1] / "reports/_build/subaward_cohort"
FIELDS = [
    "Prime Award ID", "Prime Recipient Name", "Prime Award Recipient UEI",
    "Sub-Award ID", "Sub-Awardee Name", "Sub-Recipient UEI", "Sub-Award Date",
    "Sub-Award Amount", "Awarding Agency", "Sub-Award Type",
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    with requests.Session() as session:
        for year in (2024, 2025):
            for month in range(7, 13):
                start = f"{year}-{month:02d}-01"
                end = f"{year}-{month:02d}-{calendar.monthrange(year, month)[1]}"
                params = {
                    "subawards": True, "page": 1, "limit": 100,
                    "sort": "Sub-Award Amount", "order": "desc", "fields": FIELDS,
                    "filters": {"award_type_codes": ["A", "B", "C", "D"],
                                "time_period": [{"start_date": start, "end_date": end}]},
                }
                dest = OUT / f"{start[:7]}.json"
                content = dest.read_bytes() if dest.exists() else None
                if content is None:
                    response = session.post(API, json=params, timeout=60)
                    response.raise_for_status()
                    content = response.content
                rows = json.loads(content)["results"]
                amounts = [row["Sub-Award Amount"] for row in rows]
                if (len(rows) != 100 or amounts != sorted(amounts, reverse=True)
                        or not all(start <= row["Sub-Award Date"][:10] <= end for row in rows)):
                    raise ValueError(f"Unexpected results for {start[:7]}")
                if not dest.exists():
                    temp = dest.with_suffix(".tmp")
                    temp.write_bytes(content)
                    temp.replace(dest)
                manifest.append({"month": start[:7], "rows": len(rows), "request": params,
                                 "sha256": hashlib.sha256(content).hexdigest()})
                print(start[:7], len(rows), flush=True)
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
