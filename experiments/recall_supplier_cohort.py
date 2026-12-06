"""Build the fixed vehicle-recall sample and transcribe component manufacturer fields."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from urllib.parse import urlparse

import pandas as pd
import requests
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from experiments.large_network import DATA


CACHE = DATA / "nhtsa_cache"
SAMPLE = DATA / "recall_supplier_cohort.csv"
TABLE = "https://data.transportation.gov/resource/6axg-epim.json"
CAMPAIGN_API = "https://api.nhtsa.gov/safetyIssues/byNhtsaId"
AUTOMAKERS = {
    "Ford Motor Company": "F",
    "General Motors, LLC": "GM",
    "Chrysler (FCA US, LLC)": "STLA",
    "Tesla, Inc.": "TSLA",
}
FORM_PREFIXES = ("RCLRPT-", "RCDNN-")
NO_NAME = {"", "-", "n/a", "na", "none", "not applicable", "unknown", "nr"}


def cached_bytes(path, url, *, params=None, download=False):
    if not path.exists() and download:
        response = requests.get(url, params=params, timeout=25)
        response.raise_for_status()
        temporary = path.with_suffix(".part")
        temporary.write_bytes(response.content)
        temporary.replace(path)
    return path.read_bytes()


def sample_campaigns(download):
    manufacturers = ", ".join(f"'{name}'" for name in AUTOMAKERS)
    query = {
        "$select": "nhtsa_id,manufacturer,report_received_date,potentially_affected,subject",
        "$where": (
            "recall_type = 'Vehicle' AND report_received_date >= '2024-01-01T00:00:00' "
            f"AND report_received_date < '2026-01-01T00:00:00' AND manufacturer IN ({manufacturers})"
        ),
        "$order": "nhtsa_id",
        "$limit": 10000,
    }
    raw = cached_bytes(CACHE / "recalls_2024_2025.json", TABLE, params=query, download=download)
    campaigns = pd.DataFrame(json.loads(raw)).drop_duplicates()
    campaigns = campaigns.rename(columns={"nhtsa_id": "campaign", "report_received_date": "register_received"})
    if len(campaigns) >= query["$limit"] or campaigns.campaign.duplicated().any():
        raise ValueError("recall table is truncated or contains conflicting duplicate campaigns")
    campaigns["year"] = pd.to_datetime(campaigns.register_received).dt.year
    campaigns["automaker"] = campaigns.manufacturer.map(AUTOMAKERS)
    campaigns["potentially_affected"] = pd.to_numeric(campaigns.potentially_affected, errors="coerce")
    eligible = campaigns.loc[campaigns.potentially_affected.gt(0)]
    selected = eligible.sort_values(
        ["year", "automaker", "potentially_affected", "campaign"], ascending=[True, True, False, True]
    ).groupby(["year", "automaker"], sort=False).head(12)
    if selected.groupby(["year", "automaker"]).ngroups != 8:
        raise ValueError("a study year is missing one or more issuers")
    return selected, len(campaigns), sha256(raw).hexdigest()


def component_names(pdf):
    text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(pdf)).pages)
    sections = re.split(r"(?im)^[ \t]*Component[ \t]+Manufacturer[^\n]*$", text)
    names = []
    for section in sections[1:]:
        field = re.split(r"(?im)^\s*(Involved Components|Chronology|Description of Remedy)\b", section, maxsplit=1)[0]
        for name in re.findall(r"(?im)^[ \t]*Name[ \t]*:[ \t]*([^\n]*)", field):
            name = name.strip()
            if name.casefold() not in NO_NAME:
                names.append(name)
    return list(dict.fromkeys(names))


def audit_campaign(campaign, download):
    base = {"campaign": campaign}
    try:
        raw = cached_bytes(CACHE / f"{campaign}.json", CAMPAIGN_API,
                           params={"nhtsaId": campaign}, download=download)
        record, = [
            recall for group in json.loads(raw)["results"] for recall in group["recalls"]
            if recall["nhtsaCampaignNumber"] == campaign
        ]
        base["api_received"] = record["reportReceivedDate"]
        reports = [
            doc for doc in record.get("associatedDocuments", [])
            if doc.get("loadDate") and doc["fileName"].upper().startswith(FORM_PREFIXES)
        ]
        if not reports:
            return dict(base, status="no indexed Part 573 report")
        report = min(reports, key=lambda doc: (pd.Timestamp(doc["loadDate"]), doc["fileName"]))
        base.update({"loaded_at": report["loadDate"], "form_url": report["url"]})
        url = urlparse(report["url"])
        if (url.scheme, url.netloc) != ("https", "static.nhtsa.gov"):
            raise ValueError("unexpected document host")
        pdf = cached_bytes(CACHE / f"{campaign}.pdf", report["url"], download=download)
        names = component_names(pdf)
        return dict(base, component_manufacturers=" | ".join(names), report_sha256=sha256(pdf).hexdigest(),
                    status="names transcribed" if names else "no text name extracted")
    except (OSError, ValueError, KeyError, PdfReadError, requests.RequestException) as exc:
        return dict(base, status="source lookup failed", detail=str(exc))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="fetch required public records to the local cache")
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    selected, population, checksum = sample_campaigns(args.download)
    with ThreadPoolExecutor(max_workers=5) as executor:
        audit = pd.DataFrame(executor.map(lambda campaign: audit_campaign(campaign, args.download), selected.campaign))
    cohort = selected.merge(audit, on="campaign", validate="one_to_one")
    cohort.to_csv(SAMPLE, index=False)
    print(f"{len(cohort)} campaigns sampled from {population}; source SHA-256 {checksum}")
    print(cohort.groupby(["year", "status"]).size().to_string())


if __name__ == "__main__":
    main()
