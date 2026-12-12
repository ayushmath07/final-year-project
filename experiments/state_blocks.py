"""Exploratory identical-universe controls and within-year stability."""
import numpy as np
import pandas as pd
from experiments.state_paths import OUT, scan, symbols
from experiments.state_mixture import mixture
from experiments.blind_paths import blind
from src.link_screen import profiles


def rank(r, origin, method):
    market = r.SPY
    stocks = r.drop(columns="SPY")
    names = stocks.columns.drop(origin)
    design = np.column_stack([np.ones(len(r)), market])
    resid = stocks - design @ np.linalg.lstsq(design, stocks.values, rcond=None)[0]
    p = profiles(resid / resid.std(), origin).loc[names, ["corr","instant","lag"]].rank(pct=True)
    scores = pd.DataFrame(index=names)
    scores["event"] = (p.instant + p.lag) / 2
    scores["blend"] = .9 * p["corr"] + .1 * scores.event
    scores["pearson"] = stocks[names].corrwith(stocks[origin]).abs()
    scores["adjusted"] = resid[names].corrwith(resid[origin]).abs()
    z = symbols(stocks.sub(market, axis=0))
    if method == "blind":
        origins = z.columns.intersection("GM INTC LDOS BA F CSCO NOC LMT DE TXN MMM PG".split())
        scores[method] = np.max([
            blind(z[origins].values[:len(z)-h], z[names].values[h:])[0][origins.get_loc(origin)]
            for h in range(3)], axis=0)
    else:
        args = z[origin], z[names], symbols(market)
        scores[method] = mixture(*args) if method == "mixture" else scan(*args)[0]
    assert np.isfinite(scores.values).all()
    return scores.round(12).rank(ascending=False, method="first")


def run():
    rows = []
    for cohort, method in [("awards","channel"), ("later","mixture"), ("early","blind")]:
        labels = pd.read_csv(OUT / f"{cohort}_joined.csv")
        for (year, origin), g in labels[~labels.source.isin([4,16])].groupby(["year","origin"]):
            r = pd.read_csv(OUT / f"returns_{year}.csv.gz")
            full, left, right = [rank(panel, origin, method) for panel in
                                 (r, r.iloc[:len(r)//2], r.iloc[len(r)//2:])]
            truth = set(g.candidate)
            for m in full:
                if m + "_rank" in g:
                    np.testing.assert_array_equal(full.loc[g.candidate,m], g[m+"_rank"])
                stable = set(full.index[(left[m]<=10) & (right[m]<=10)])
                matched = set(full.index[full[m]<=len(stable)])
                rows.append(dict(cohort=cohort, year=year, origin=origin, method=m,
                    hits10=len(truth & set(full.index[full[m]<=10])),
                    hits25=len(truth & set(full.index[full[m]<=25])),
                    overlap=len(stable), stable_hits=len(stable & truth),
                    matched_hits=len(matched & truth)))
    results = pd.DataFrame(rows)
    results.to_csv(OUT / "blocks.csv", index=False)
    print(results.groupby(["cohort","method"]).sum(numeric_only=True).drop(columns="year"))


if __name__ == "__main__":
    run()
