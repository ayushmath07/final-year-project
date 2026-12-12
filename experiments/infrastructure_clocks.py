"""Retrospective public outage study. Ranking does not access the link file."""
import argparse
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import requests

from experiments.correlation_review import digest
from experiments.large_network import DATA

OUT = Path("reports/research/infrastructure_clocks")
CACHE = Path("reports/_build/infrastructure_clocks")
EXTRA = "BP TTE SHEL E EQNR PBR SU CNQ ENB TRP BTU HCC ARLP AMR".split()
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{}"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DHHNGSP"
K = 10


def download():
    CACHE.mkdir(parents=True, exist_ok=True)
    for ticker in EXTRA + ["henry_hub"]:
        gas = ticker == "henry_hub"
        path = CACHE / (ticker + (".csv" if gas else ".json"))
        if path.exists():
            continue
        params = dict(period1=1608422400, period2=1667088000, interval="1d", events="history")
        if gas:
            params = dict(cosd="2020-12-20", coed="2022-10-30")
        r = requests.get(FRED if gas else URL.format(ticker), params=params,
                         headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
        r.raise_for_status()
        if gas:
            if "DHHNGSP" not in r.text.splitlines()[0]:
                raise ValueError("Unexpected gas series")
        elif not r.json()["chart"]["result"][0]["indicators"]["adjclose"]:
            raise ValueError(ticker)
        path.write_bytes(r.content)


def inputs():
    prices, membership = [DATA / f"{name}.parquet" for name in ("prices", "membership_intervals")]
    members = duckdb.read_parquet(str(membership)).df()
    quotes = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN '2020-12-20' AND '2022-10-28' AND source <> 'carried-patch'
    """, params=[str(prices)]).df()
    panel = quotes.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    panel = panel.loc[panel.SPY.notna()].copy()
    files = [prices, membership, CACHE / "henry_hub.csv"]
    for ticker in EXTRA:
        files.append(CACHE / f"{ticker}.json")
        raw = json.loads(files[-1].read_bytes())["chart"]["result"][0]
        if raw["meta"]["symbol"] != ticker:
            raise ValueError(ticker)
        dates = pd.to_datetime(raw["timestamp"], unit="s", utc=True).tz_localize(None).normalize()
        panel[ticker] = pd.Series(raw["indicators"]["adjclose"][0]["adjclose"], index=dates)
    panel["gas"] = pd.read_csv(files[2], index_col=0, parse_dates=True)["DHHNGSP"]
    returns = np.log(panel.where(panel > 0)).diff().loc["2021":]
    return returns, members, {path.name: digest(path) for path in files}


def residuals(y, factors):
    """Keep the calendar intact even for securities with gaps."""
    training = (y.index >= "2021-01-01") & (y.index < "2021-07-01")
    x = np.column_stack([np.ones(len(y)), factors.to_numpy()])
    fit = training & np.isfinite(x).all(axis=1)
    result = np.full(y.shape, np.nan)
    for j, series in enumerate(y.to_numpy().T):
        ok = fit & np.isfinite(series)
        if ok.sum() >= 110:
            beta = np.linalg.lstsq(x[ok], series[ok], rcond=None)[0]
            result[:, j] = series - x @ beta
    return pd.DataFrame(result, index=y.index, columns=y.columns)


def evidence(reference, losses):
    """Rows of reference are non-overlapping two-session losses."""
    n = np.isfinite(reference).sum(axis=0)
    tail = (reference >= losses).sum(axis=0)
    p = (1 + tail) / (1 + n)
    return np.where((n >= 50) & np.isfinite(losses), .5 / np.sqrt(p), np.nan)


def dates(index, event):
    first, update, physical = [index.get_loc(t) for t in (event.first, event.update, event.physical)]
    gap = update - first
    if gap < 2 or update + 1 >= len(index) or first < physical:
        raise ValueError("Invalid news dates")
    # Require last placebo return to precede the incident itself.
    return [(first, update)] + [(a, a + gap) for a in range(physical - gap - 1)]


def rank_frame(raw):
    """All scores share one opportunity set. Column order cannot break ties."""
    scores = raw.dropna().sort_index()
    ranks = scores.rank(ascending=False, method="first").astype(int)
    return scores.join(ranks.add_suffix("_rank"))


def study(r, members, event, spec, factors):
    asof = r.index[r.index < event.physical][-1]
    active = members.loc[(members.start <= asof)
                         & (members.end.isna() | (members.end >= asof)), "ticker"]
    roster = sorted(set(active) | set(EXTRA))
    candidates = r.reindex(columns=roster)
    market = residuals(candidates.join(r[event.proxy]), r[["SPY"]]).loc["2021"]
    proxy = market.pop(event.proxy)
    baseline = market.corrwith(proxy).abs()
    errors = residuals(candidates, r[factors])
    h2 = errors.loc["2021-07":"2021-12"].to_numpy()
    n = len(h2) // 2
    reference = -(h2[:2*n:2] + h2[1:2*n:2])
    test = errors.loc["2022"]
    losses = -(test + test.shift(-1)).to_numpy()
    frames = []
    eligible = roster
    for i, (a, b) in enumerate(dates(test.index, event)):
        x, y = losses[a], losses[b]
        ex, ey = evidence(reference, x), evidence(reference, y)
        raw = pd.DataFrame(dict(clock=(ex+ey)/2, first=x, mean=(x+y)/2,
                                proxy=baseline, update=y, first_e=ex, update_e=ey),
                           index=roster)
        # Only four measures are methods. Preserve window diagnostics separately.
        ranked = rank_frame(raw.loc[eligible, ["clock", "first", "mean", "proxy"]])
        if i == 0:
            eligible = ranked.index
            ranked = ranked.join(raw[["update", "first_e", "update_e"]])
            ranked["calibration_windows"] = pd.Series(np.isfinite(reference).sum(0), index=roster)
        else:
            ranked = ranked.filter(regex="_rank$")
        ranked = ranked.rename_axis("ticker").reset_index()
        frames.append(ranked.assign(case=event.case, spec=spec, asof=asof.date(),
                                    start=test.index[a].date(), second=test.index[b].date(),
                                    candidates=len(ranked), enrolled=len(roster)))
    return frames[0], pd.concat(frames[1:], ignore_index=True)


def generate():
    r, members, hashes = inputs()
    observed, placebo = [], []
    for event in pd.read_csv(OUT / "events.csv", parse_dates=["first", "update", "physical"]).itertuples():
        designs = {"market": ["SPY"], "sector": ["SPY", event.proxy]}
        if event.case == "freeport":
            designs["sector_gas"] = [*designs["sector"], "gas"]
        for spec, factors in designs.items():
            real, shifted = study(r, members, event, spec, factors)
            observed.append(real)
            placebo.append(shifted)
    pd.concat(observed).to_csv(OUT / "ranks.csv", index=False, float_format="%.14g", lineterminator="\n")
    pd.concat(placebo).to_csv(OUT / "placebos.csv.gz", index=False, lineterminator="\n",
                              compression={"method": "gzip", "mtime": 0})
    (OUT / "inputs.json").write_text(json.dumps(hashes, indent=2, sort_keys=True) + "\n")


def rank_limits(features, target, k):
    """Best possible rank under strict Pareto ordering and its perturbation radius."""
    delta = np.asarray(features, dtype=float) - features[target]
    if not np.isfinite(delta).all() or not 0 < k <= len(delta):
        raise ValueError("Expected finite features and a feasible budget")
    dominates = (delta >= 0).all(axis=1) & (delta > 0).any(axis=1)
    margin = np.partition(delta.min(axis=1), -k)[-k]
    return 1 + int(dominates.sum()), max(float(margin), 0) / 2


def evaluate():
    keys = ["case", "ticker"]
    links = pd.read_csv(OUT / "links.csv")[keys]
    real = pd.read_csv(OUT / "ranks.csv")
    shifted = pd.read_csv(OUT / "placebos.csv.gz").merge(links, on=keys, validate="many_to_one")
    audit = real.merge(links, on=keys, validate="many_to_one")
    rows = []
    for (case, spec), frame in real.groupby(["case", "spec"]):
        matched = audit[(audit.case == case) & (audit.spec == spec)]
        if len(matched) != (links.case == case).sum():
            raise ValueError(f"Missing target in {case} {spec}")
        for method in ["clock", "first", "mean", "proxy"]:
            col = method + "_rank"
            if sorted(frame[col]) != list(range(1, len(frame)+1)):
                raise ValueError("Incomplete rank permutation")
            rows.append((case, spec, method, len(frame), K, len(matched), (matched[col] <= K).sum()))
    summary = pd.DataFrame(rows, columns="case spec method candidates reviews covered hits".split())
    for idx, row in audit.iterrows():
        group = real[(real.case == row.case) & (real.spec == row.spec)].reset_index(drop=True)
        target = group.index[group.ticker == row.ticker].item()
        for prefix, cols in [("loss", ["first", "update"]), ("tail", ["first_e", "update_e"])]:
            best, radius = rank_limits(group[cols].to_numpy(), target, K)
            audit.loc[idx, prefix + "_best_rank"] = best
            audit.loc[idx, prefix + "_radius"] = radius
        p = shifted[(shifted.case == row.case) & (shifted.spec == row.spec)
                    & (shifted.ticker == row.ticker)]
        audit.loc[idx, "placebos"] = len(p)
        audit.loc[idx, "placebo_top10"] = (p.clock_rank <= K).sum()
        audit.loc[idx, "placebo_as_good_fraction"] = (
            p.clock_rank / p.candidates <= row.clock_rank / row.candidates).mean()
    for name, result in [("summary", summary), ("covered", audit)]:
        result.to_csv(OUT / f"{name}.csv", index=False, float_format="%.10g", lineterminator="\n")
    print(summary.to_string(index=False))
    print(audit.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["download", "rank", "evaluate"])
    {"download": download, "rank": generate, "evaluate": evaluate}[parser.parse_args().stage]()
