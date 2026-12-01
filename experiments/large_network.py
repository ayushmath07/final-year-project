"""Calendar-2025 retrospective customer-shock to supplier ranking benchmark."""
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/real"
OUT = ROOT / "reports/research/large_network"
SECTOR = "XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY".split()


def load_panel():
    members = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    date = pd.Timestamp("2024-12-31")
    eligible = members.loc[(members.start <= date) & (members.end.fillna(date) >= date), "ticker"]
    prices = duckdb.sql("""
        SELECT date,ticker,adj_close,close*volume AS turnover FROM read_parquet(?)
        WHERE date BETWEEN '2024-01-01' AND '2025-12-31' AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet")]).df()
    prices = prices[prices.ticker.isin([*eligible, "SPY", *SECTOR])]
    p = prices.pivot(index="date", columns="ticker", values="adj_close")
    p = p.loc[p.SPY.notna()]
    r = np.log(p.where(p > 0)).diff()
    prior = r.loc["2024"].dropna(how="all")
    tickers = sorted(set(prior.columns[prior.count() >= 230]) & set(eligible))
    # Separate fund returns and firm returns. All factor estimates use 2024 only.
    etfs = ["SPY", *SECTOR]
    factors = r[etfs]
    sector_corr = prior[tickers].apply(lambda x: prior[SECTOR].corrwith(x))
    sector = sector_corr.idxmax()
    median_turnover = prices[prices.date.dt.year == 2024].groupby("ticker").turnover.median()
    exposures = pd.DataFrame({"sector_proxy": sector, "vol": prior[tickers].std(),
                              "turnover": median_turnover.reindex(tickers)})
    views = {}
    for adjustment in ("market", "sector"):
        result = {}
        for firm in tickers:
            cols = ["SPY"] if adjustment == "market" else ["SPY", sector[firm]]
            x = np.column_stack([np.ones(len(r)), factors[cols]])
            y = r[firm].to_numpy()
            use = (r.index.year == 2024) & np.isfinite(y) & np.isfinite(x).all(axis=1)
            residual = y - x @ np.linalg.lstsq(x[use], y[use], rcond=None)[0]
            result[firm] = residual / residual[use].std()
        views[adjustment] = pd.DataFrame(result, index=r.index).loc["2025"]
    return views, exposures


def scores(frame, threshold, horizon, start, placebo=False):
    """Signed, event-triggered cumulative response; missing pairs excluded per lag."""
    z = frame.to_numpy().clip(-8, 8)
    event = np.where(np.abs(z) >= threshold, np.sign(z), 0)
    if placebo:
        event = np.roll(event, len(event)//2, axis=0)
    numerator = np.zeros((z.shape[1], z.shape[1]))
    count = np.zeros_like(numerator)
    for lag in range(start, start + horizon):
        origins = event[:len(z)-lag]
        targets = z[lag:]
        numerator += origins.T @ np.nan_to_num(targets)
        count += np.abs(origins).T @ np.isfinite(targets).astype(float)
    return pd.DataFrame(np.abs(numerator) / (count + 5*horizon),
                        index=frame.columns, columns=frame.columns)


def benchmark():
    OUT.mkdir(parents=True, exist_ok=True)
    views, features = load_panel()
    edges = pd.read_csv(DATA / "edgar_edges.csv")
    # Use only reports whose filename identifies a calendar year-end overlapping
    # both evaluation halves. Labels are retrospective and never model inputs.
    links = edges[(edges.fiscal_year == 2025) & edges.filing_url.str.contains(r'20251231[^/]*$', regex=True)]
    links = links[links.customer.isin(features.index) & links.supplier.isin(features.index)]
    print("eligible securities, links, customers", len(features), len(links), links.customer.nunique())
    groups = {c: int(hashlib.sha256(c.encode()).hexdigest(), 16) % 2 for c in links.customer.unique()}
    numeric = np.log(features[["vol","turnover"]])
    numeric = (numeric - numeric.mean()) / numeric.std()
    rows = []
    for phase, half in [("development",0), ("test",1)]:
        selected = links[links.customer.map(groups) == half]
        for adjustment, panel in views.items():
            sample = panel[(panel.index.month <= 6) == (half == 0)]
            # Explicit coverage criterion on the observed evaluation period.
            sample = sample.loc[:, sample.count() >= 0.90*len(sample)]
            candidates = {}
            for link in selected.itertuples():
                src, dst = link.customer, link.supplier
                if src not in sample or dst not in sample:
                    continue
                known = links.loc[links.customer == src, "supplier"]
                pool = features.loc[sample.columns]
                pool = pool[(pool.sector_proxy == features.at[dst,"sector_proxy"]) &
                            ~pool.index.isin([src,*known])]
                distance = (numeric.loc[pool.index] - numeric.loc[dst]).pow(2).sum(axis=1)
                if len(distance) >= 5:
                    candidates[src,dst] = distance.nsmallest(10).index
            methods = {"correlation": sample.corr().abs()}
            for threshold in [2, 2.5, 3]:
                for horizon in [1, 2, 5, 10]:
                    for start in [0,1]:
                        name = f"shock_{threshold}_{start}_{horizon}"
                        if phase == "test" and name != lock["method"]:
                            continue
                        methods[name] = scores(sample, threshold, horizon, start)
            if phase == "test":
                chosen = lock["method"]
                methods = {k:v for k,v in methods.items() if k in ("correlation",chosen)}
                if chosen.startswith("shock"):
                    _, th, start, h = chosen.split("_")
                    methods["shifted"] = scores(sample,float(th),int(h),int(start),True)
            for method, matrix in methods.items():
                if phase == "test" and adjustment == lock["adjustment"] and method != "shifted":
                    ranked = matrix.copy()
                    np.fill_diagonal(ranked.values, np.nan)
                    ranked.rename_axis(index="origin", columns="candidate").to_parquet(
                        OUT/f"test_scores_{method}.parquet")
                for (src,dst), controls in candidates.items():
                    positive = matrix.at[src,dst]
                    comparison = matrix.loc[src,controls]
                    win = ((positive > comparison) + 0.5*(positive == comparison)).mean()
                    rows.append(dict(phase=phase, adjustment=adjustment, method=method,
                                     customer=src,supplier=dst,score=positive,win=win,
                                     controls="|".join(controls)))
        if phase == "development":
            dev = pd.DataFrame(rows)
            by_origin = dev.groupby(["adjustment","method","customer"]).win.mean()
            avg = by_origin.groupby(level=[0,1]).mean().reset_index()
            best = avg[avg.method.str.startswith("shock")].sort_values(
                ["win","adjustment","method"],ascending=[False,True,True]).iloc[0]
            lock = {"method":best.method,"adjustment":best.adjustment}
            (OUT/"selection.json").write_text(json.dumps(lock,indent=2))
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT/"pair_results.csv",index=False)
    test = frame[(frame.phase == "test") & (frame.adjustment == lock["adjustment"])]
    print(lock, test.groupby("method").customer.nunique(), test.groupby(["method","customer"]).win.mean().groupby(level=0).mean())
    features.to_csv(OUT/"universe.csv",index_label="ticker")


if __name__ == "__main__":
    benchmark()
