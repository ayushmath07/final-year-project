"""Score all ordered potential manager and security pairs before accessing filings."""
import json
import duckdb
import numpy as np
import pandas as pd
from scipy.special import logsumexp

from experiments.correlation_review import digest
from experiments.large_network import DATA
from experiments.mandate_inputs import CACHE, OUT
from src.link_screen import price_residuals

SLOPES = (.1, .3)
METHODS = ["paired", "long", "folded", "pearson", "weight"]


def universe(cache=CACHE):
    wiki, ivv, tidy = [pd.read_csv(cache / f"{name}.csv", dtype=str)
                       for name in ("wikipedia", "ishares", "tidyquant")]
    wiki["symbol"] = wiki.Symbol.str.replace(".", "-", regex=False)
    ivv["symbol"] = ivv.symbol.replace({"BRKB": "BRK-B", "BFB": "BF-B"})
    merged = wiki.merge(tidy[["symbol", "identifier"]], on="symbol", validate="one_to_one")
    merged = merged.merge(ivv[["symbol", "CUSIP", "weight_pct"]], on="symbol", validate="one_to_one")
    if len(merged) != len(wiki) or (merged.CUSIP.ne("-") & merged.CUSIP.ne(merged.identifier)).any():
        raise ValueError("Dated security rosters disagree")
    if (merged.identifier.duplicated().any()
            or not merged.identifier.str.fullmatch("[0-9A-Z]{9}").all()):
        raise ValueError("Ambiguous security key")
    merged["CIK"] = merged.CIK.astype(int)
    merged["weight_pct"] = merged.weight_pct.astype(float)
    merged["ticker"] = merged.groupby("CIK").symbol.transform("min")
    merged["security_hash"] = [digest_key(s) for s in merged.identifier]
    return merged[["ticker", "symbol", "CIK", "Security", "weight_pct", "security_hash"]].sort_values("symbol")


def digest_key(value):
    import hashlib
    return hashlib.sha256(value.encode("ascii")).hexdigest()


def price_panel(roster, start, end):
    names = sorted(set(roster.ticker) | {"SPY"})
    raw = duckdb.sql("""
        SELECT ticker, date, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ?
        AND source <> 'carried-patch' AND ticker IN (SELECT unnest(?))
    """, params=[str(DATA / "prices.parquet"), f"{pd.Timestamp(start).year-2}-12-20", end, names]).df()
    panel = raw.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    return panel.loc[panel.SPY.notna()]


def sample(roster, start="2023-07-01", end="2024-06-28"):
    z = price_residuals(price_panel(roster, start, end), "SPY", start, end)
    z = z.loc[:, z.notna().all() & z.std().gt(0)].sort_index(axis=1)
    return z.clip(-8, 8)


def pair_days(driver, months):
    """No outcome values or issuer roles enter pairing."""
    first, second = [], []
    for month in np.unique(months):
        days = np.flatnonzero(months == month)
        ordered = days[np.argsort(np.abs(driver[days]), kind="stable")]
        n = len(days)//2
        first.extend(ordered[::-1][:n])
        second.extend(ordered[:n])
    return np.asarray(first, dtype=int), np.asarray(second, dtype=int)


def log_kernel(x, y, slope, folded):
    shift = slope*x
    positive = -np.abs(y-shift)
    if not folded:
        return positive
    return np.logaddexp(positive, -np.abs(y+shift)) - np.log(2.)


def log_odds(a, b, u, v, slope, folded):
    return (log_kernel(a, u, slope, folded) + log_kernel(b, v, slope, folded)
            - log_kernel(a, v, slope, folded) - log_kernel(b, u, slope, folded))


def paths(driver, returns, months):
    first, second = pair_days(driver, months)
    a, b = driver[first, None], driver[second, None]
    u, v = returns[first], returns[second]
    paths = []
    for folded in [False, True]:
        for slope in SLOPES:
            odds = log_odds(a, b, u, v, slope, folded)
            paths.append((np.log(2.) - np.logaddexp(0., -odds)).sum(axis=0))
    return np.array(paths)


def scores(z, weights):
    values = z.to_numpy()
    months = z.index.to_period("M").asi8
    # Entry [i,j] asks if manager i reacts to security j.
    log_paths = np.stack([paths(x, values, months) for x in values.T], axis=-1)
    return dict(paired=logsumexp(log_paths, axis=0)-np.log(len(log_paths)),
                long=logsumexp(log_paths[:len(SLOPES)], axis=0)-np.log(len(SLOPES)),
                folded=logsumexp(log_paths[len(SLOPES):], axis=0)-np.log(len(SLOPES)),
                pearson=z.corr().abs().to_numpy(),
                weight=np.broadcast_to(weights, (len(weights), len(weights))))


def rank():
    roster = universe()
    z = sample(roster)
    roster["eligible"] = roster.ticker.isin(z.columns)
    roster.to_csv(OUT / "issuers.csv", index=False, lineterminator="\n")
    weights = roster.groupby("ticker").weight_pct.sum().loc[z.columns].to_numpy()
    tables = scores(z, weights)
    i, j = np.where(~np.eye(z.shape[1], dtype=bool))
    names = z.columns.to_numpy()
    out = pd.DataFrame({"origin": names[i], "candidate": names[j]})
    for method, data in tables.items():
        arr = data[i, j]
        if not np.all(np.isfinite(arr)):
            raise ValueError(method)
        out[method] = arr
        out[method+"_rank"] = out.groupby("origin")[method].rank(
            ascending=False, method="first").astype(int)
    # Preserve every rank for independent audits and candidate coverage checks.
    path = OUT / "ranks.csv.gz"
    out.to_csv(path, index=False, lineterminator="\n", compression={"method": "gzip", "mtime": 0})
    meta = dict(issuers=len(names), ordered_pairs=len(out), sessions=len(z),
                pairs=len(pair_days(z.iloc[:, 0].values, z.index.to_period("M").asi8)[0]),
                price_sha256=digest(DATA/"prices.parquet"), rank_sha256=digest(path))
    print(meta)
    (OUT / "freeze.json").write_text(json.dumps(meta, indent=2)+"\n")


if __name__ == "__main__":
    rank()
