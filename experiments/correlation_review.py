"""Frozen retrospective audit of shortlist attrition and separate-date ranking."""
import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT, SECTOR
from experiments.overnight_links import load_prices
from src.link_screen import profiles

DEST = OUT.parent / "correlation_review"
K = 10
GRID = (25, 50, 100, 200)


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def input_manifest():
    paths = [DATA / "prices.parquet", DATA / "edgar_edges.csv",
             OUT / "universe.csv", OUT / "supplier_replication.csv",
             OUT / "overnight_fy2026.csv", DATA / "verified_fy2025_links.csv"]
    charts = sorted((DATA / "supplier_charts").glob("*.json"))
    chart_hashes = {p.name: digest(p) for p in charts}
    return {"files": {str(p.relative_to(DATA.parents[1])): digest(p) for p in paths},
            "chart_count": len(charts), "charts": chart_hashes}


def residual_panels(prices):
    returns = np.log(prices["adj_close"].where(prices["adj_close"] > 0)).diff()
    panels = {}
    for year in (2025, 2026):
        r = returns.loc[:str(year)]
        prior = r.index.year == year - 1
        names = r.columns[(r.loc[prior].count() >= 230)].difference(["SPY", *SECTOR])
        design = np.column_stack([np.ones(len(r)), r.SPY])
        result = {}
        for name in names:
            y = r[name].to_numpy()
            use = prior & np.isfinite(y) & np.isfinite(design).all(axis=1)
            if use.sum() < 230:
                continue
            net = y - design @ np.linalg.lstsq(design[use], y[use], rcond=None)[0]
            scale = net[use].std()
            if scale > 1e-12:
                result[name] = net / scale
        panels[year] = pd.DataFrame(result, index=r.index).clip(-8, 8)
    return panels


def split_blocks(sample, gap=5):
    midpoint = len(sample) // 2
    if midpoint - gap < 10:
        raise ValueError("too few sessions for separate-date ranking")
    return sample.iloc[:midpoint-gap], sample.iloc[midpoint:]


def ordinal(values):
    """Deterministic fixed-budget ranks: score descending, ticker ascending."""
    if values.isna().any() or not np.isfinite(values).all():
        raise ValueError("all methods must score the entire common roster")
    order = values.sort_index().sort_values(ascending=False, kind="stable").index
    return pd.Series(np.arange(1, len(order)+1), index=order).reindex(values.index)


def direct_scores(sample, origin):
    p = profiles(sample, origin).drop(index=origin)
    pct = p[["corr", "instant", "lag"]].rank(pct=True)
    event = (pct.instant + pct.lag) / 2
    spearman = sample.corrwith(sample[origin], method="spearman").abs().drop(origin)
    return pd.DataFrame({"correlation": p["corr"], "event": event,
                         "blend": .90*pct["corr"] + .10*event,
                         "spearman": spearman})


def shortlist_ranks(selection, ranking, size):
    """Excluded candidates have rank N+1 and can never enter the review budget."""
    keep = ordinal(selection).le(size)
    result = pd.Series(len(ranking)+1, index=ranking.index, dtype=int)
    result.loc[keep] = ordinal(ranking.loc[keep])
    return result


def fast_correlation(sample, origin):
    """One-source Pearson correlations with candidate-specific missing pairs."""
    y = sample.to_numpy(dtype=float)
    x = sample[origin].to_numpy(dtype=float)[:, None]
    valid = np.isfinite(y) & np.isfinite(x)
    n = valid.sum(axis=0)
    xx = np.where(valid, x, 0.)
    yy = np.where(valid, y, 0.)
    sx, sy = xx.sum(axis=0), yy.sum(axis=0)
    num = (xx*yy).sum(axis=0)-sx*sy/n
    den = np.sqrt(((xx*xx).sum(axis=0)-sx*sx/n)*((yy*yy).sum(axis=0)-sy*sy/n))
    return pd.Series(np.abs(num/den), index=sample.columns).drop(origin, errors="ignore")


def event_only(sample, origin):
    tag = np.sign(sample[origin]).where(sample[origin].abs().ge(2))
    values = []
    for delay in (0, 1):
        product = sample.mul(tag.shift(delay), axis=0)
        values.append((product.sum().abs()/(5+product.count())).drop(origin, errors="ignore"))
    return pd.concat(values,axis=1).rank(pct=True).mean(axis=1)


def selection_null(repetitions=100):
    """No commercial edges or correlations: demonstrate selection sensitivity."""
    rng = np.random.default_rng(20261206)
    rows = []
    for trial in range(repetitions):
        columns = ["origin", *[f"C{i:03d}" for i in range(680)]]
        a = pd.DataFrame(rng.normal(size=(64,681)), columns=columns)
        b = pd.DataFrame(rng.normal(size=(64,681)), columns=columns)
        chosen = ordinal(event_only(a,"origin")).nsmallest(50).index
        ca, cb = fast_correlation(a,"origin"), fast_correlation(b,"origin")
        rows.append(dict(trial=trial, shocks=int(a.origin.abs().ge(2).sum()),
                         selected_A=ca[chosen].mean(),selected_B=cb[chosen].mean(),
                         universe_A=ca.mean(),universe_B=cb.mean()))
    return pd.DataFrame(rows)


def cohort_edges(name):
    if name == "FY2026":
        return pd.read_csv(OUT / "overnight_fy2026.csv")[["customer", "supplier", "end"]].drop_duplicates()
    phase = "development" if name == "development" else "test"
    edges = pd.read_csv(OUT / "supplier_replication.csv")
    edges = edges.loc[edges.phase.eq(phase), ["customer", "supplier"]].drop_duplicates()
    return edges.assign(end="2025-06-30" if phase == "development" else "2025-12-31")


def bootstrap_delta(metrics, method, baseline, field):
    wide = metrics.groupby(["customer", "method"])[field].mean().unstack()
    delta = (wide[method] - wide[baseline]).to_numpy()
    rng = np.random.default_rng(20261206)
    draws = rng.integers(len(delta), size=(10000, len(delta)))
    lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
    return float(delta.mean()), float(lo), float(hi)


def evaluate(name, panel, selected_m):
    edges = cohort_edges(name)
    year = 2026 if name == "FY2026" else 2025
    start = f"{year}-07-01" if name == "2025 H2" else f"{year}-01-01"
    rows, ranks_out, leads, ceilings, stability, coverage, timing = [], [], [], [], [], [], []
    audited = pd.read_csv(DATA / "verified_fy2025_links.csv")
    audited_pairs = set(zip(audited.customer, audited.supplier)) if year == 2025 else set()
    for (origin, end), group in edges.groupby(["customer", "end"]):
        full = panel.loc[start:end]
        a, b = split_blocks(full)
        prior = panel.loc[str(year-1)]
        eligible = panel.columns[(a.count() >= .90*len(a)) & (b.count() >= .90*len(b))
                                 & (prior.count() >= 230)]
        labels = set(group.supplier)
        covered = labels & set(eligible) - {origin}
        for supplier in sorted(labels):
            coverage.append(dict(cohort=name, customer=origin, end=end, supplier=supplier,
                                 covered=origin in eligible and supplier in covered))
        if origin not in eligible:
            continue
        pool = eligible.sort_values()
        t0 = time.perf_counter()
        fscore = direct_scores(full[pool], origin)
        ascore = direct_scores(a[pool], origin)
        bscore = direct_scores(b[pool], origin)
        pcor = prior[pool].corrwith(prior[origin]).abs().drop(origin)
        timing.append(dict(cohort=name, customer=origin, end=end,
                           diagnostic_seconds=time.perf_counter()-t0))
        # Inference above is label-free. Business labels enter only below.
        record = pd.concat({"F":fscore,"A":ascore,"B":bscore}, axis=1)
        record.columns = [f"{method}_{block}" for block, method in record.columns]
        record["correlation_prior"] = pcor
        record["documented"] = record.index.isin(covered)
        record["audited"] = [(origin, s) in audited_pairs for s in record.index]
        record["shock_A_rank"] = ordinal(ascore.event)
        rankings = {method: ordinal(fscore[method]) for method in fscore}
        rankings["correlation_B"] = ordinal(bscore.correlation)
        rankings["correlation_prior"] = ordinal(pcor)
        for tag, size in (("50", 50), ("selected", selected_m or len(record))):
            for block, values in (("A", ascore.correlation), ("B", bscore.correlation), ("prior", pcor)):
                rankings[f"gate{tag}_corr_{block}"] = shortlist_ranks(ascore.event, values, size)
        for method, rank in rankings.items():
            top = rank.index[rank.le(K)]
            hits = len(set(top) & covered)
            rows.append(dict(cohort=name, customer=origin, end=end, method=method,
                             candidates=len(record), labels=len(labels), covered_labels=len(covered),
                             hits=hits, recall=hits/len(labels), reviews=len(top),
                             audited_hits=sum((origin,s) in audited_pairs for s in top),
                             days=len(full), days_A=len(a), days_B=len(b)))
            for supplier in top:
                leads.append(dict(cohort=name, customer=origin, end=end, method=method,
                                  supplier=supplier, rank=int(rank[supplier]),
                                  documented=supplier in covered))
            record[f"rank_{method}"] = rank
        for size in (*GRID, len(record)):
            kept = set(record.index[record.shock_A_rank.le(size)])
            recoverable = set(rankings["correlation_B"].index[rankings["correlation_B"].le(K)]) & covered
            ceilings.append(dict(cohort=name, customer=origin, end=end, M=min(size,len(record)),
                                 candidates=len(record), retained_labels=len(kept & covered),
                                 covered_labels=len(covered), corr_B_hits=len(recoverable),
                                 retained_corr_B_hits=len(kept & recoverable)))
        for method in fscore:
            ra, rb = ordinal(ascore[method]), ordinal(bscore[method])
            ta, tb = set(ra.index[ra.le(K)]), set(rb.index[rb.le(K)])
            label_names = sorted(covered)
            stability.append(dict(cohort=name, customer=origin, end=end, method=method,
                                  top10_overlap=len(ta & tb)/K, jaccard=len(ta & tb)/len(ta | tb),
                                  spearman=ascore[method].corr(bscore[method], method="spearman"),
                                  median_percentile_move=float(((ra-rb).abs()/len(ra)).median()),
                                  documented_median_percentile_move=float(((ra-rb).abs()/len(ra)).reindex(label_names).median())))
        gate = ordinal(ascore.event).le(50)
        base = {"cohort":name,"customer":origin,"end":end}
        timing[-1].update(candidates=len(record), gate_candidates=int(gate.sum()),
                          corr_A_selected=ascore.loc[gate,"correlation"].mean(),
                          corr_B_selected=bscore.loc[gate,"correlation"].mean(),
                          corr_A_universe=ascore.correlation.mean(),
                          corr_B_universe=bscore.correlation.mean(),
                          shocks_A=int(a[origin].abs().ge(2).sum()),
                          shocks_B=int(b[origin].abs().ge(2).sum()))
        # Time the actual alternatives separately, without the diagnostic overhead.
        times = {"correlation_B_seconds":[], "gate50_B_seconds":[],
                 "vectorized_correlation_B_seconds":[], "vectorized_gate50_B_seconds":[]}
        for _ in range(3):
            t0 = time.perf_counter()
            ordinal(b[pool].corrwith(b[origin]).abs().drop(origin))
            times["correlation_B_seconds"].append(time.perf_counter()-t0)
            t0 = time.perf_counter()
            ep = event_only(a[pool], origin)
            chosen = ordinal(ep).nsmallest(min(50,len(ep))).index
            ordinal(b[chosen].corrwith(b[origin]).abs())
            times["gate50_B_seconds"].append(time.perf_counter()-t0)
            t0 = time.perf_counter()
            ordinal(fast_correlation(b[pool],origin))
            times["vectorized_correlation_B_seconds"].append(time.perf_counter()-t0)
            t0 = time.perf_counter()
            chosen = ordinal(event_only(a[pool],origin)).nsmallest(min(50,len(ep))).index
            ordinal(fast_correlation(b[chosen.union([origin])],origin))
            times["vectorized_gate50_B_seconds"].append(time.perf_counter()-t0)
        timing[-1].update({key:float(np.median(values)) for key,values in times.items()})
        record.insert(0,"candidate", record.index)
        ranks_out.append(record.assign(**base))
    return {"windows":pd.DataFrame(rows), "ranks":pd.concat(ranks_out,ignore_index=True),
            "leads":pd.DataFrame(leads), "ceilings":pd.DataFrame(ceilings),
            "stability":pd.DataFrame(stability), "coverage":pd.DataFrame(coverage),
            "timing":pd.DataFrame(timing)}


def summarize(results):
    metrics, leads = results["windows"], results["leads"]
    summaries = []
    for cohort, data in metrics.groupby("cohort"):
        for method, group in data.groupby("method"):
            selected = leads[leads.cohort.eq(cohort) & leads.method.eq(method)]
            delta, lo, hi = bootstrap_delta(data, method, "correlation", "hits")
            db, lb, hb = bootstrap_delta(data, method, "correlation_B", "hits")
            dr, lr, hr = bootstrap_delta(data, method, "correlation_B", "recall")
            summaries.append(dict(cohort=cohort,method=method,customers=group.customer.nunique(),
                                  lists=len(group),labels=int(group.labels.sum()),
                                  covered_labels=int(group.covered_labels.sum()),hits=int(group.hits.sum()),
                                  reviews=int(group.reviews.sum()),audited_hits=int(group.audited_hits.sum()),
                                  customer_mean_recall=group.groupby("customer").recall.mean().mean(),
                                  delta_hits_vs_full=delta,delta_hits_vs_full_lo=lo,delta_hits_vs_full_hi=hi,
                                  delta_hits_vs_B=db,delta_hits_vs_B_lo=lb,delta_hits_vs_B_hi=hb,
                                  delta_recall_vs_B=dr,delta_recall_vs_B_lo=lr,delta_recall_vs_B_hi=hr,
                                  unique_pair_reviews=len(selected.drop_duplicates(["customer","supplier"])),
                                  unique_documented_pairs=len(selected.loc[selected.documented].drop_duplicates(["customer","supplier"])) ))
    return pd.DataFrame(summaries)


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--stage", choices=["development","test"], required=True)
    parser.add_argument("--prepared", action="store_true", help="use hash-checked derived residual panels")
    args = parser.parse_args()
    DEST.mkdir(exist_ok=True,parents=True)
    t0 = time.perf_counter()
    prepared_path = DEST / "prepared_manifest.json"
    if args.prepared:
        prepared = json.loads(prepared_path.read_text())
        manifest = prepared["inputs"]
        panels = {}
        for year in (2025,2026):
            path = DEST/f"prepared_{year}.parquet"
            if digest(path) != prepared["panels"][path.name]:
                raise ValueError(f"derived panel changed: {path}")
            panels[year] = pd.read_parquet(path)
    else:
        manifest = input_manifest()
        prices = load_prices(start="2023-12-20")
        panels = residual_panels(prices)
        hashes = {}
        for year, panel in panels.items():
            panels[year] = panel.loc[str(year-1):]
            path = DEST/f"prepared_{year}.parquet"
            panels[year].to_parquet(path)
            hashes[path.name] = digest(path)
        prepared_path.write_text(json.dumps({"inputs":manifest,"panels":hashes},indent=2)+"\n")
    prep = time.perf_counter()-t0
    selection_path = DEST / "selection.json"
    if args.stage == "development":
        results = evaluate("development", panels[2025], None)
        ceiling = results["ceilings"]
        total = ceiling.groupby("M")[["retained_corr_B_hits","corr_B_hits"]].sum()
        chosen = None
        # Only fixed grid sizes are eligible; 'all' is the conservative fallback.
        for size in GRID:
            rows = ceiling[ceiling.M.eq(size)]
            if len(rows) == len(results["timing"]) and rows.corr_B_hits.sum() > 0 and rows.retained_corr_B_hits.sum() >= .95*rows.corr_B_hits.sum():
                chosen = size
                break
        selection_path.write_text(json.dumps({"selected_M":chosen,"all_if_null":True,
                                              "K":K,"required_retention":.95,
                                              "code_sha256":digest(__file__),
                                              "protocol_sha256":digest(DEST/"PROTOCOL.md"),
                                              "inputs":manifest},indent=2)+"\n")
        print("Development gate selection:",chosen or "all",flush=True)
        print(total.to_string(),flush=True)
        if chosen is not None:
            results = evaluate("development",panels[2025],chosen)
    else:
        selection = json.loads(selection_path.read_text())
        if selection["code_sha256"] != digest(__file__) or selection["inputs"] != manifest:
            raise ValueError("code or input changed after development; inspect and rerun development")
        pieces = [evaluate(name, panels[year], selection["selected_M"])
                  for name,year in (("2025 H2",2025),("FY2026",2026))]
        results = {key:pd.concat([p[key] for p in pieces],ignore_index=True) for key in pieces[0]}
        selection_null().to_csv(DEST/"selection_null.csv",index=False)
    summary = summarize(results)
    summary.to_csv(DEST/f"{args.stage}_summary.csv",index=False)
    for key, frame in results.items():
        if key == "ranks":
            frame.to_csv(DEST/f"{args.stage}_{key}.csv.gz",index=False,compression={"method":"gzip","mtime":0})
        else:
            frame.to_csv(DEST/f"{args.stage}_{key}.csv",index=False)
    (DEST/f"{args.stage}_run.json").write_text(json.dumps({
        "preparation_seconds":prep,"total_seconds":time.perf_counter()-t0,
        "prepared_inputs":args.prepared,
        "python":platform.python_version(),"numpy":np.__version__,"pandas":pd.__version__,
        "code_sha256":digest(__file__),"inputs":manifest},indent=2)+"\n")
    print(summary[["cohort","method","labels","covered_labels","hits","reviews"]].to_string(index=False))


if __name__ == "__main__":
    main()
