"""Verify frozen sector-fund rankings against an independent quarterly N-PORT archive."""
import argparse
import json

import duckdb
import numpy as np
import pandas as pd

from experiments.partition_inputs import CACHE, ENDPOINT, OUT, fetch, metadata
from experiments.partition_rank import METHODS, lock_digest
from experiments.witness_evidence import tie_range


def locked():
    """Verify the lock and the entire opportunity set before any outcome access."""
    lock = json.loads((OUT/"freeze.json").read_text())
    required = {"funds.csv", "issuers.csv", "ranks.csv.gz"}
    if not required.issubset(lock["files"]):
        raise ValueError("Incomplete prediction lock")
    for name, sha in lock["files"].items():
        if lock_digest(OUT/name) != sha:
            raise ValueError("Frozen input changed: "+name)
    funds = pd.read_csv(OUT/"funds.csv", dtype=str)
    stocks = pd.read_csv(OUT/"issuers.csv")
    stocks = stocks[stocks.eligible].copy()
    if (not funds.fund.is_unique or not funds.accession.is_unique or
            not funds.series.is_unique or not stocks.security_hash.is_unique or
            not stocks.isin_hash.is_unique or stocks.ticker.isna().any()):
        raise ValueError("Ambiguous fund or security roster")
    frame = pd.read_csv(OUT/"ranks.csv.gz", float_precision="round_trip")
    expected = pd.MultiIndex.from_product([funds.fund, stocks.ticker.unique()])
    observed = pd.MultiIndex.from_frame(frame[["fund", "ticker"]])
    if (len(frame) != lock["pairs"] or not observed.is_unique or
            len(observed) != len(expected) or not observed.isin(expected).all() or
            not frame.family.eq(frame.fund.map(funds.set_index("fund").family)).all()):
        raise ValueError("Changed prediction pairs or fund families")
    ordered = frame.sort_values(["fund", "ticker"])
    for method in METHODS:
        score = ordered[method].round(10)
        ranks = score.groupby(ordered.fund).rank(method="first", ascending=False)
        if not np.isfinite(score).all() or not ranks.eq(ordered[method+"_rank"]).all():
            raise ValueError("Changed scores or tie order: "+method)
    return funds, stocks, frame


def extract():
    funds, _, _ = locked()
    reference = metadata()
    fields = ["fund", "family", "series", "accession"]
    for table in (funds, reference):
        table.sort_values("fund", inplace=True, ignore_index=True)
    if (not funds[fields].astype(str).equals(reference[fields].astype(str)) or
            not pd.to_datetime(funds.date).eq(pd.to_datetime(reference.date)).all()):
        raise ValueError("Report metadata differs from the locked roster")
    records = [fetch(name+"2025q4.parquet", ENDPOINT.format(table))
               for name, table in (("holdings", "FUND_REPORTED_HOLDING"),
                                   ("identifiers", "IDENTIFIERS"))]
    manifest = OUT/"holding_inputs.json"
    if manifest.exists() and json.loads(manifest.read_text()) != records:
        raise ValueError("Quarterly archive revision")
    holdings, ids = [duckdb.read_parquet(str(CACHE/r["file"])) for r in records]
    raw = duckdb.sql("""
        SELECT fund, accession, HOLDING_ID AS id, ISSUER_NAME AS issuer,
               CASE WHEN regexp_full_match(trim(ISSUER_CUSIP),'[A-Z0-9]{9}')
                    THEN sha256(trim(ISSUER_CUSIP)) END AS security_hash,
               CURRENCY_CODE AS currency, CAST(CURRENCY_VALUE AS DOUBLE) AS usd,
               CAST(PERCENTAGE AS DOUBLE) AS net_pct
        FROM holdings JOIN funds ON ACCESSION_NUMBER=accession
        WHERE ASSET_CAT='EC' AND PAYOFF_PROFILE='Long' AND CURRENCY_VALUE>0 AND BALANCE>0
        ORDER BY fund,id""").df()
    # One holding may have several identifier records. Never multiply its value.
    if not raw.id.is_unique or raw.id.isna().any():
        raise ValueError("Holding ID cannot be used as a unique identifier")
    international = duckdb.sql("""
        SELECT DISTINCT id, sha256(trim(IDENTIFIER_ISIN)) AS isin_hash
        FROM ids JOIN raw ON HOLDING_ID=id
        WHERE regexp_full_match(trim(IDENTIFIER_ISIN),'[A-Z0-9]{12}')
        ORDER BY id, isin_hash""").df()
    mapping = international.groupby("id").isin_hash.agg(" ".join)
    raw["isin_hash"] = raw.id.map(mapping).fillna("")
    validate(raw, funds)
    raw.to_csv(OUT/"equities.csv.gz", index=False, lineterminator="\n",
               compression={"method":"gzip", "mtime":0})
    manifest.write_text(json.dumps(records, indent=2)+"\n")


def validate(raw, funds):
    if (not raw.id.is_unique or raw.id.isna().any() or
            not raw.accession.eq(raw.fund.map(funds.set_index("fund").accession)).all() or
            not raw.currency.eq("USD").all() or not raw.usd.gt(0).all() or
            not np.isfinite(raw[["usd", "net_pct"]]).all().all()):
        raise ValueError("Invalid holding coverage, amounts or currency")


def resolve(raw, stocks):
    """Map only exact security keys. Missing and unknown identifiers stay unmatched."""
    primary = stocks.set_index("security_hash").ticker.to_dict()
    secondary = stocks.set_index("isin_hash").security_hash.to_dict()
    links = []
    for row in raw.itertuples():
        direct = row.security_hash if pd.notna(row.security_hash) and row.security_hash in primary else None
        hashes = row.isin_hash.split() if pd.notna(row.isin_hash) else []
        alternates = {secondary[h] for h in hashes if h in secondary}
        if len(alternates)>1 or (direct and alternates and direct not in alternates):
            raise ValueError("Conflicting security identifiers on holding "+str(row.id))
        if direct:
            links.append((primary[direct], "primary"))
        elif alternates:
            links.append((primary[next(iter(alternates))], "fallback"))
        else:
            links.append((None, "unmatched"))
    resolved = raw.copy()
    resolved[["ticker", "match"]] = pd.DataFrame(links, index=raw.index,
                                                   columns=["ticker", "match"])
    return resolved


def label(frame, resolved, primary_only=False):
    allowed = ["primary"] if primary_only else ["primary", "fallback"]
    used = resolved[resolved.match.isin(allowed)]
    positions = used.groupby(["fund", "ticker"], as_index=False)[["usd", "net_pct"]].sum()
    data = frame.merge(positions, on=["fund", "ticker"], how="left", validate="1:1")
    data["held"] = data.usd.notna()
    ordered = data.sort_values(["fund", "ticker"])
    data["filed_rank"] = ordered.groupby("fund").usd.rank(method="first", ascending=False)
    data["hit"] = data.filed_rank.le(10)
    coverage = data.groupby("fund").agg(candidates=("ticker","size"), covered=("held","sum"),
                                        covered_pct=("net_pct","sum"), targets=("hit","sum"))
    coverage["equity_rows"] = resolved.groupby("fund").size().reindex(coverage.index, fill_value=0)
    coverage["total_equity_pct"] = resolved.groupby("fund").net_pct.sum().reindex(
        coverage.index, fill_value=0.)
    for name in ("primary", "fallback"):
        counts = used[used.match.eq(name)].groupby("fund").size()
        coverage[name+"_rows"] = counts.reindex(coverage.index, fill_value=0)
    coverage["unmatched_rows"] = (coverage.equity_rows-coverage.primary_rows-
                                  coverage.fallback_rows)
    if coverage.covered.sum()!=len(positions):
        raise ValueError("Covered stock missing from candidates")
    return data, coverage.reset_index()


def scores(data):
    records = []
    for fund, g in data.groupby("fund"):
        for method in METHODS:
            top = g[g[method+"_rank"]<=10]
            first = top[top[method+"_rank"]==1]
            if len(top)!=10 or len(first)!=1:
                raise ValueError("Incomplete review budget")
            rounded = g.assign(score=g[method].round(10))
            lo, hi, avg = tie_range(rounded, "score", 10)
            a,b,c = tie_range(rounded.assign(hit=g.filed_rank.eq(1)), "score", 1)
            records.append(dict(fund=fund, family=g.family.iloc[0], method=method,
                                slots=len(top), hits=top.hit.sum(), any_held=top.held.sum(),
                                first=first.filed_rank.eq(1).sum(), tie_low=lo, tie_high=hi,
                                tie_mean=avg, first_low=a, first_high=b, first_mean=c))
    return pd.DataFrame(records)


def evaluate():
    funds, stocks, frame = locked()
    raw = pd.read_csv(OUT/"equities.csv.gz", float_precision="round_trip", keep_default_na=False)
    validate(raw, funds)
    resolved = resolve(raw, stocks)
    data, coverage = label(frame, resolved)
    primary, primary_coverage = label(frame, resolved, primary_only=True)
    return dict(results=scores(data), coverage=coverage, audit=data,
                primary_results=scores(primary), primary_coverage=primary_coverage)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--extract", action="store_true")
    if cli.parse_args().extract:
        extract()
    tables = evaluate()
    for name, table in tables.items():
        if name=="audit":
            table.to_csv(OUT/"audit.csv.gz", index=False, lineterminator="\n",
                         compression={"method":"gzip", "mtime":0})
        else:
            table.to_csv(OUT/(name+".csv"), index=False, lineterminator="\n")
    print(tables["results"].groupby("method").sum(numeric_only=True).to_string())
    print(tables["results"].groupby(["method", "family"]).hits.sum().unstack())
