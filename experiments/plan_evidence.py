"""Evaluate previously frozen price-only and insurer-aware rankings on Schedule A."""
import argparse
import json

import numpy as np
import pandas as pd

from experiments.plan_network import AUX, OUT, PRICE, TICKERS, contracts, digest

KEY = ["ticker", "provider"]


def matrix(year, origins):
    rows = pd.read_csv(OUT / f"records_{year}.csv.gz", dtype=str)
    accepted = rows.drop_duplicates(KEY)
    if not set(accepted.ticker) <= set(origins) or not set(accepted.provider) <= set(TICKERS):
        raise ValueError("Out-of-sample issuer")
    return pd.crosstab(accepted.ticker, accepted.provider).reindex(
        index=origins, columns=TICKERS, fill_value=0).to_numpy(dtype=int)


def assignment_moments(choices, truth):
    """Mean and variance for a uniform permutation of complete employer rows."""
    n = len(choices)
    scores = choices.astype(float) @ truth.T
    centered = scores - scores.mean(axis=0) - scores.mean(axis=1, keepdims=True) + scores.mean()
    return scores.sum()/n, np.square(centered).sum()/(n-1)


def read_freeze():
    meta = json.loads((OUT / "freeze.json").read_text())
    path = OUT / "ranks.csv.gz"
    if digest(path) != meta["rankings"]:
        raise ValueError("Frozen rank file changed")
    rankings = pd.read_csv(path)
    names = pd.read_csv(OUT / "issuers.csv").ticker.tolist()
    sponsors = sorted(set(names) - set(TICKERS))
    if len(sponsors) != meta["sponsors"] or rankings.duplicated(["pool", "method", *KEY]).any():
        raise ValueError("Bad roster or duplicate ranks")
    for pool, methods, k in [("market", PRICE, 10), ("carrier", PRICE + AUX, 7)]:
        block = rankings[rankings.pool == pool]
        if (set(block.provider) - set(names if pool == "market" else TICKERS)
                or block.ticker.eq(block.provider).any()):
            raise ValueError("Ineligible candidate")
        expected = pd.MultiIndex.from_product([methods, sponsors, range(1, k+1)])
        actual = pd.MultiIndex.from_frame(block[["method", "ticker", "rank"]])
        if not actual.is_unique or set(expected) != set(actual):
            raise ValueError("Inconsistent ranking budget")
    return rankings, sponsors, len(names)-1


def evaluate():
    ranks, sponsors, width = read_freeze()
    old = matrix(2022, sponsors)
    now = matrix(2024, sponsors)
    new = now*(1-old)
    print("prior, current, without prior, current sponsors", old.sum(), now.sum(),
          new.sum(), (now.sum(1)>0).sum())
    n = len(sponsors)
    draws = np.random.default_rng(6513).integers(n, size=(10000, n))
    summary, details, comparisons = [], [], []
    for pool, budgets in [("market", [1, 3, 10]), ("carrier", [1, 3])]:
        for k in budgets:
            outcomes = {}
            block = ranks[(ranks.pool == pool) & (ranks["rank"] <= k)]
            for method, frame in block.groupby("method"):
                selected = pd.crosstab(frame.ticker, frame.provider).reindex(
                    index=sponsors, columns=TICKERS, fill_value=0).to_numpy(dtype=int)
                hits = selected * now
                fresh = selected * new
                expected, variance = assignment_moments(selected, now)
                outcomes[method] = hits.sum(1)
                record = dict(pool=pool, k=k, method=method, reviews=n*k, covered=now.sum(),
                              hits=hits.sum(), new_hits=fresh.sum(), selected_carriers=selected.sum(),
                              ceiling=np.minimum(now.sum(1), k).sum(),
                              uniform=k*now.sum() / (width if pool == "market" else len(TICKERS)),
                              perm_mean=expected, perm_sd=np.sqrt(variance))
                summary.append(record)
                for j, provider in enumerate(TICKERS):
                    details.append(dict(pool=pool, k=k, method=method, provider=provider,
                                        selected=selected[:, j].sum(), covered=now[:, j].sum(),
                                        new=new[:, j].sum(), hits=hits[:, j].sum(),
                                        new_hits=fresh[:, j].sum()))
            for method, values in outcomes.items():
                for reference in (["pearson", "frequency"] if method == "peers" else ["pearson"]):
                    if method == reference:
                        continue
                    delta = values-outcomes[reference]
                    lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
                    comparisons.append(dict(pool=pool, k=k, method=method, reference=reference,
                                            delta=delta.mean(), lo=lo, hi=hi))
    for name, rows in [("results", summary), ("by_provider", details), ("differences", comparisons)]:
        frame = pd.DataFrame(rows)
        frame.to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n", float_format="%.10g")
        if name != "by_provider":
            print(frame.round(4).to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--extract", action="store_true")
    if cli.parse_args().extract:
        contracts(2024, pd.read_csv(OUT / "issuers.csv", dtype=str).set_index("ticker"))
    evaluate()
