"""Retrieve the pilot filings and search the blinded company pairs."""
import argparse
import hashlib
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup

from experiments.freeze_discovery_pilot import PILOT

CACHE = Path(__file__).resolve().parents[1] / "reports/_build/discovery_pilot"


def load_page(url):
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=45)
            response.raise_for_status()
            return BeautifulSoup(response.content, "html.parser")
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def acquire(origin):
    if origin == "SYF":
        # Synchrony uses a custom ordering of its 10-K. Read the issuer's complete HTML.
        source = "https://www.sec.gov/Archives/edgar/data/1601712/000160171226000006/syf-20251231.htm"
        copy = ("https://investors.synchrony.com/filings-regulatory/sec-filings/all-sec-filings/"
                "content/0001601712-26-000006/syf-20251231.htm")
        page = load_page(copy)
        for tag in page.find_all(["ix:header", "style", "script"]):
            tag.decompose()
        body = " ".join(page.stripped_strings)
        if "December 31, 2025" not in body or len(body) < 300000:
            raise ValueError("Incomplete Synchrony filing")
        return source, copy, "filing\t" + " ".join(body.split())
    symbol = "psky" if origin == "SKYD" else origin.lower()
    url = f"https://filings.tools/{symbol}/10-k/2025-12-31"
    page = load_page(url)
    original = page.find("a", string="Original on sec.gov")
    if not original:
        raise ValueError(f"Missing original filing URL for {origin}")
    sections = []
    for section in page.select("section.section[id]"):
        content = section.select_one(".md")
        more = section.find("a", string="Open the full section")
        if more:
            content = load_page(urljoin(url, more["href"])).select_one(".md")
        if content is None:
            raise ValueError(f"Missing {origin} section {section['id']}")
        sections.append((section["id"], " ".join(content.stripped_strings)))
    if len(sections) < 10 or not any(section == "item-8" for section, _ in sections):
        raise ValueError(f"Incomplete sections for {origin}")
    body = "\n".join(section + "\t" + passage for section, passage in sections)
    return original["href"], url, body


def fetch():
    CACHE.mkdir(parents=True, exist_ok=True)
    origins = sorted(pd.read_csv(PILOT / "blind_queue.csv").origin.unique())
    records = []
    for origin in origins:
        dest = CACHE / f"{origin}.txt"
        meta = CACHE / f"{origin}.urls"
        if not dest.exists() or not meta.exists():
            source, copy, body = acquire(origin)
            dest.write_bytes(body.encode("utf-8"))
            meta.write_text(f"{source}\n{copy}\n", encoding="utf-8")
        source, copy = meta.read_text(encoding="utf-8").splitlines()
        records.append((origin, source, copy, hashlib.sha256(dest.read_bytes()).hexdigest()))
        print("Fetched", origin, dest.stat().st_size, flush=True)
    manifest = pd.DataFrame(records, columns=["origin","sec_original","text_copy","text_sha256"])
    path = PILOT / "filings.csv"
    if path.exists():
        if not manifest.equals(pd.read_csv(path)):
            raise ValueError("Retrieved filing differs from the published manifest")
    else:
        manifest.to_csv(path, index=False)


def normalize(value):
    value = unicodedata.normalize("NFKD", value).casefold().replace("&", " and ")
    return " ".join(re.findall(r"[a-z0-9]+", value))


def search():
    queue = pd.read_csv(PILOT / "blind_queue.csv")
    names = pd.read_csv(PILOT / "aliases.csv").set_index("ticker").aliases
    files = pd.read_csv(PILOT / "filings.csv").set_index("origin")
    passages = []
    summary = []
    for origin, pairs in queue.groupby("origin"):
        dest = CACHE / f"{origin}.txt"
        if hashlib.sha256(dest.read_bytes()).hexdigest() != files.loc[origin, "text_sha256"]:
            raise ValueError(f"Filing changed for {origin}")
        body = dest.read_text(encoding="utf-8")
        parts = re.split(r"^([a-z][\w-]*)\t", body, flags=re.MULTILINE)
        if parts[0] or len(parts) < 3:
            raise ValueError(f"Malformed filing cache for {origin}")
        sections = [(section, normalize(passage)) for section, passage in zip(parts[1::2], parts[2::2])]
        for case in pairs.itertuples():
            aliases = names[case.candidate].split("|")
            pattern = re.compile(r"\b(?:" + "|".join(re.escape(normalize(x)) for x in aliases) + r")\b")
            hits = []
            for section, text in sections:
                for m in pattern.finditer(text):
                    hits.append(section)
                    passages.append((case.case_id, origin, case.candidate, section,
                                     text[max(0, m.start()-200):m.end()+220]))
            summary.append((case.case_id, origin, case.candidate, len(hits), "|".join(dict.fromkeys(hits))))
    pd.DataFrame(summary, columns=["case_id","origin","candidate","mentions","sections"]).sort_values(
        "case_id").to_csv(PILOT / "mention_counts.csv", index=False)
    pd.DataFrame(passages, columns=["case_id","origin","candidate","section","context"]).to_csv(
        CACHE / "passages.csv", index=False)


def summarize():
    key = pd.read_csv(PILOT / "method_key.csv")
    queue = pd.read_csv(PILOT / "blind_queue.csv")
    decisions = pd.read_csv(PILOT / "adjudications.csv")
    ids = ["case_id", "origin", "candidate"]
    paired = queue.merge(decisions, on=ids, how="outer", indicator=True, validate="one_to_one")
    if not paired._merge.eq("both").all() or not paired.status.isin(
            ["confirmed", "contradicted", "unresolved"]).all():
        raise ValueError("Every frozen pair requires exactly one valid decision")
    scored = key.merge(paired[ids + ["status"]], on=["origin", "candidate"],
                       how="left", validate="many_to_one")
    counts = scored.groupby(["origin", "method"]).size()
    if scored.status.isna().any() or len(counts) != 60 or not counts.eq(10).all():
        raise ValueError("Expected five complete ten-candidate lists per origin")
    metrics = scored.assign(hit=scored.status.eq("confirmed")).pivot_table(
        index="origin", columns="method", values="hit", aggfunc="sum").astype(int)
    if metrics.isna().any().any() or metrics.shape != (12, 5):
        raise ValueError("Unexpected enrollment")
    rng = np.random.default_rng(20261211)
    draws = rng.integers(12, size=(10000, 12))
    rows = []
    for method in metrics:
        delta = (metrics[method] - metrics["correlation"]).to_numpy()
        lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
        states = scored.loc[scored.method.eq(method), "status"].value_counts()
        rows.append((method, 120, states.get("confirmed", 0), states.get("contradicted", 0),
                     states.get("unresolved", 0), metrics[method].mean(), delta.mean(), lo, hi))
    results = pd.DataFrame(rows, columns=["method", "slots", "confirmed", "contradicted",
                           "unresolved", "confirmed_per_ten", "difference_vs_pearson", "lo95", "hi95"])
    results.to_csv(PILOT / "results.csv", index=False)
    metrics.to_csv(PILOT / "hits_by_origin.csv")
    print(results.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"fetch": fetch, "search": search, "summarize": summarize}
    parser.add_argument("stage", choices=stages)
    stages[parser.parse_args().stage]()
