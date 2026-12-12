"""Rank every incumbent for each qualifying new index listing."""
import json
import hashlib
import duckdb
import numpy as np
import pandas as pd

from experiments.allotment_inputs import CACHE, DATES, OUT
from experiments.correlation_review import digest
from experiments.large_network import DATA
from src.allotment import transfer

METHODS = ("transfer", "price", "excess", "shares", "logshares", "jaccard", "consensus")


def complete_key(s):
    if len(s) != 8:
        return s
    digits = [int(ch, 36) * (1 + i % 2) for i, ch in enumerate(s)]
    return s + str(-sum(d//10 + d%10 for d in digits) % 10)


def holdings(date, roster):
    submissions = duckdb.read_parquet(str(CACHE/(date+"_submission.parquet"))).df()
    period = pd.Timestamp(date).strftime("%d-%b-%Y").upper()
    filings = submissions[(submissions.PERIODOFREPORT == period) &
                          (submissions.SUBMISSIONTYPE == "13F-HR")].copy()
    filings["CIK"] = filings.CIK.astype(int)
    filings["date"] = pd.to_datetime(filings.FILING_DATE, format="%d-%b-%Y")
    filings = filings.sort_values(["date", "ACCESSION_NUMBER"]).drop_duplicates("CIK")
    positions = duckdb.read_parquet(str(CACHE/(date+"_infotable.parquet")))
    data = duckdb.sql("""
        SELECT f.CIK, r.symbol, sum(cast(p.SSHPRNAMT as bigint)) as amount
        FROM positions p JOIN filings f USING (ACCESSION_NUMBER)
        JOIN roster r ON trim(p.CUSIP) = r.identifier
        WHERE coalesce(trim(p.PUTCALL),'')='' AND trim(p.SSHPRNAMTTYPE)='SH'
        AND cast(p.SSHPRNAMT as bigint) > 0
        GROUP BY f.CIK, r.symbol
    """).df()
    return (data.pivot(index="CIK", columns="symbol", values="amount")
            .reindex(index=sorted(filings.CIK), columns=roster.symbol).fillna(0).astype("int64"))


def entrants():
    membership = duckdb.read_parquet(str(DATA/"membership_intervals.parquet")).df()
    first = duckdb.sql("""
        SELECT ticker,min(date) AS first_date FROM read_parquet(?)
        WHERE source <> 'carried-patch' AND adj_close>0 GROUP BY ticker
    """, params=[str(DATA/"prices.parquet")]).df().set_index("ticker").first_date
    eligible = membership[membership.start.between("2023-01-01", "2026-06-30")].copy()
    ages = (eligible.start - eligible.ticker.map(first)).dt.days
    return eligible[ages.between(0, 90)].sort_values(["start", "ticker"]), membership, first


def price_returns(start):
    raw = duckdb.sql("""
        SELECT ticker,date,adj_close FROM read_parquet(?)
        WHERE source <> 'carried-patch' AND adj_close>0 AND date BETWEEN ? AND ?
    """, params=[str(DATA/"prices.parquet"), start, start + pd.Timedelta(days=125)]).df()
    wide = raw.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    wide = wide[wide.SPY.notna()].head(64)
    if len(wide) != 64 or wide.index[0] != start:
        raise ValueError("Invalid trading window")
    return np.log(wide).diff().iloc[1:]


def correlation(matrix, origin):
    values = matrix.astype(float)
    values -= values.mean(0)
    norms = np.linalg.norm(values, axis=0)
    return np.abs((values[:, origin] @ values) / (norms[origin] * norms))


def score(positions, changes, origin):
    tickers = positions.columns
    fold = np.array([int(hashlib.sha256(str(i).encode()).hexdigest(), 16) % 2
                     for i in positions.index])
    y = positions[origin].to_numpy()
    frame = pd.DataFrame(index=tickers)
    frame["price"] = changes.corrwith(changes[origin]).abs()
    excess = changes.sub(changes.SPY, axis=0)
    frame["excess"] = excess.corrwith(excess[origin]).abs()
    frame["sessions"] = changes[changes[origin].notna()].count()
    frame["reports"] = (positions > 0).sum()
    if frame.at[origin, "reports"] < 20 or frame.at[origin, "sessions"] < 50:
        raise ValueError("Insufficient entrant coverage")
    index = tickers.get_loc(origin)
    amounts = positions.to_numpy()
    frame["shares"] = correlation(amounts, index)
    frame["logshares"] = correlation(np.log1p(amounts), index)
    frame["jaccard"] = (((amounts > 0) & (y[:, None] > 0)).sum(0) /
                        ((amounts > 0) | (y[:, None] > 0)).sum(0))
    frame = frame.drop(index=origin).dropna()
    frame = frame[(frame.reports >= 20) & (frame.sessions >= 50)].sort_index()
    evidence = [transfer(positions[s].to_numpy(), y, fold) for s in frame.index]
    frame = frame.join(pd.DataFrame(evidence, index=frame.index))
    for method in METHODS:
        frame[method+"_rank"] = frame[method].rank(method="first", ascending=False).astype(int)
    return frame.rename_axis("candidate").reset_index().assign(origin=origin)


def run():
    for item in json.loads((OUT/"inputs.json").read_text()):
        if digest(CACHE/item["file"]) != item["sha256"]:
            raise ValueError("Source mismatch")
    cohort, membership, first = entrants()
    rows, coverage = [], []
    for event in cohort.itertuples():
        origin, start = event.ticker, event.start
        day = min(d for d in DATES if 0 <= (pd.Timestamp(d)-start).days <= 3)
        period = (start + pd.offsets.QuarterEnd(0)).strftime("%Y%m%d")
        tickers = pd.read_csv(CACHE/(day+".csv"), dtype=str)[["symbol", "identifier"]]
        current = membership[(membership.start <= start) &
                             (membership.end.isna() | (membership.end >= start))]
        old = current[current.ticker.map(first) <= start-pd.Timedelta(days=180)]
        roster = tickers[tickers.symbol.isin(set(old.ticker) | {origin})].copy()
        roster["identifier"] = roster.identifier.map(complete_key)
        if roster.identifier.duplicated().any() or not roster.identifier.str.fullmatch("[0-9A-Z]{9}").all():
            raise ValueError("Nonunique or invalid security keys")
        counts = holdings(period, roster)
        returns = price_returns(start)
        panel = score(counts, returns, origin)
        print(origin, len(panel), period, flush=True)
        rows.append(panel)
        coverage.append(dict(origin=origin, entry=start.date(), first_day=first[origin].date(),
                             snapshot=day, period=period, price_end=returns.index[-1].date(),
                             filers=len(counts), holders=(counts[origin] > 0).sum(),
                             incumbents=len(old), mapped=len(roster)-1, candidates=len(panel)))
    ranks = pd.concat(rows, ignore_index=True)
    ranks.to_csv(OUT/"ranks.csv", index=False, lineterminator="\n")
    pd.DataFrame(coverage).to_csv(OUT/"coverage.csv", index=False, lineterminator="\n")
    metadata = dict(prices=digest(DATA/"prices.parquet"), membership=digest(DATA/"membership_intervals.parquet"),
                    pairs=len(ranks), origins=len(rows), ranks=digest(OUT/"ranks.csv"))
    (OUT/"freeze.json").write_text(json.dumps(metadata, indent=2)+"\n")


if __name__ == "__main__":
    run()
