"""Test whether withdrawal orders and aggregate shipments recover coal supply ties."""
import argparse
from io import StringIO
import json
from zipfile import ZipFile

import duckdb
import numpy as np
import pandas as pd

from experiments.correlation_review import digest
from experiments.distribution_recovery import best
from experiments.download_fuel_network import CACHE, ROOT
from experiments.subaward_rankings import pearson

OUT = ROOT / "reports/research/fuel_network"
K = 10
STAGES = {"development": (2015, 2019), "holdout": (2021, 2024)}


def exposure_bounds(deficit, cut, replacement_limit, disturbance_limit):
    """Return sharp exposure bounds given positive proportional cuts."""
    if cut <= 0 or cut > 1 or replacement_limit < 0 or disturbance_limit < 0:
        raise ValueError("Invalid proportional cut or sensitivity limits")
    lower = np.maximum(0, (deficit - disturbance_limit) / cut)
    upper = np.minimum(1, (deficit + replacement_limit + disturbance_limit) / cut)
    return lower, upper


def orders():
    with ZipFile(CACHE / "OrdersIssued.zip") as archive:
        lines = archive.read(archive.namelist()[0]).decode("cp1252").splitlines()
    header = next(i for i, line in enumerate(lines) if line.startswith("Coal or Metal|"))
    rows = pd.read_csv(StringIO("\n".join(lines[header:])), sep="|", dtype=str)
    rows = rows.rename(columns={
        "Mine ID": "mine", "Mine Name": "msha_mine_name", "Operator Name (Violations)": "operator",
        "Controller Name @ Violations": "controller", "Violation No.": "order_id",
        "Violation Date Issued": "issued", "Termination Date": "terminated"})
    rows = rows.loc[rows["Coal or Metal"].str.strip().eq("C")
                    & rows["Violator Type"].str.strip().str.casefold().eq("operator")].copy()
    for col in ("mine", "order_id"):
        rows[col] = rows[col].str.strip()
    rows = rows[rows.mine.str.fullmatch(r"\d{7}", na=False)]
    rows["mine"] = rows.mine.astype(int)
    for col in ("issued", "terminated"):
        rows[col] = pd.to_datetime(rows[col].str.strip(), format="%m/%d/%Y", errors="coerce")
    rows["days"] = (rows.terminated - rows.issued).dt.days
    rows = rows.sort_values(["issued", "order_id"]).drop_duplicates("order_id")
    return rows


def select_orders(rows, first, last):
    chosen, last_order = [], {}
    for row in rows.itertuples():
        if pd.isna(row.issued) or pd.isna(row.days) or row.days < 14:
            continue
        previous = last_order.get(row.mine)
        last_order[row.mine] = row.issued
        if first <= row.issued.year <= last:
            if previous is None or (row.issued - previous).days >= 365:
                chosen.append(row.Index)
    return rows.loc[chosen]


def mine_production(begin, end, mines=None):
    parts = []
    fields = ["MINE_ID", "CAL_YR", "CAL_QTR", "COAL_PRODUCTION"]
    with ZipFile(CACHE / "MinesProdQuarterly.zip") as archive:
        with archive.open(archive.namelist()[0]) as stream:
            for portion in pd.read_csv(stream, sep="|", usecols=fields, encoding="cp1252",
                                       chunksize=200_000, dtype={"MINE_ID": str}):
                portion["MINE_ID"] = pd.to_numeric(portion.MINE_ID, errors="coerce")
                take = portion.CAL_YR.between(begin, end)
                if mines is not None:
                    take &= portion.MINE_ID.isin(mines)
                parts.append(portion.loc[take].copy())
    data = pd.concat(parts, ignore_index=True)
    date = pd.to_datetime({"year": data.CAL_YR, "month": 3*data.CAL_QTR-2, "day": 1})
    data["quarter"] = date.dt.to_period("Q")
    panel = data.groupby(["quarter", "MINE_ID"]).COAL_PRODUCTION.sum(min_count=1).unstack()
    panel = panel.loc[:, panel.gt(0).any()]
    return panel.reindex(pd.period_range(f"{begin}Q1", f"{end}Q4", freq="Q"))


def production_collapses(panel, first, last):
    same_season = panel.shift(4)
    sustained = (panel.gt(0).rolling(8).sum().shift(1).ge(7)
                 & panel.rolling(8, min_periods=7).median().shift(1).ge(100_000))
    recent = panel.shift(1).ge(.5*panel.shift(5)) & panel.shift(5).gt(0)
    triggered = panel.ge(0) & same_season.gt(0) & panel.le(.25*same_season) & sustained & recent
    triggered &= ~triggered.shift(1, fill_value=False).rolling(3, min_periods=1).max().astype(bool)
    rows = []
    for q, valid in triggered.iterrows():
        if first <= q.year <= last:
            rows.extend((f"{int(mine):07d}-{q}", int(mine), q.start_time, np.nan, "", "", "")
                        for mine in triggered.columns[valid])
    return pd.DataFrame(rows, columns=["order_id", "mine", "issued", "days",
                                       "msha_mine_name", "operator", "controller"])


def energy_inputs(begin, end, first, last):
    monthly = CACHE / "core_eia923__monthly_fuel_receipts_costs.parquet"
    mines = CACHE / "core_eia923__entity_coalmine.parquet"
    params = [str(monthly), str(mines), pd.Timestamp(begin, 1, 1), pd.Timestamp(end, 12, 1)]
    heat = duckdb.sql("""
        WITH mine_lookup AS (
            SELECT mine_id_pudl, min(mine_id_msha) AS mine
            FROM read_parquet(?) GROUP BY mine_id_pudl HAVING count(DISTINCT mine_id_msha) = 1
        )
        SELECT m.mine, r.plant_id_eia AS plant, r.report_date AS date,
               sum(r.fuel_received_units * r.fuel_mmbtu_per_unit) FILTER (
                   WHERE r.fuel_received_units >= 0 AND r.fuel_mmbtu_per_unit > 0) AS heat,
               count(*) FILTER (WHERE r.fuel_received_units < 0 OR r.fuel_mmbtu_per_unit <= 0
                  OR r.fuel_received_units IS NULL OR r.fuel_mmbtu_per_unit IS NULL) AS invalid
          FROM read_parquet(?) r LEFT JOIN mine_lookup m USING (mine_id_pudl)
         WHERE r.fuel_group_code = 'coal' AND r.report_date BETWEEN ? AND ?
         GROUP BY 1, 2, 3
    """, params=[params[1], params[0], *params[2:]]).df()
    operation = CACHE / "core_eia923__monthly_generation_fuel.parquet"
    reporting = duckdb.sql("""
        SELECT DISTINCT plant_id_eia AS plant, report_date AS date FROM read_parquet(?)
        WHERE report_date BETWEEN ? AND ? AND net_generation_mwh IS NOT NULL
    """, params=[str(operation), *params[2:]]).df()
    all_plants = np.sort(heat.plant.unique())
    index = pd.date_range(pd.Timestamp(begin, 1, 1), pd.Timestamp(end, 12, 1), freq="MS")
    observed = (reporting.loc[reporting.plant.isin(all_plants)].assign(reported=True)
                .pivot(index="date", columns="plant", values="reported")
                .reindex(index=index, columns=all_plants).eq(True))
    grouped = heat.groupby(["date", "plant"])[["heat", "invalid"]].sum(min_count=1)
    totals = grouped.heat.unstack().reindex(index=index, columns=all_plants)
    invalid = grouped.invalid.unstack().reindex(index=index, columns=all_plants).gt(0)
    totals = totals.where(totals.notna() | ~observed, 0).mask(invalid)
    usable = heat.groupby(["date", "plant"]).invalid.transform("sum").eq(0)
    recent = heat[usable & heat.mine.gt(0) & heat.heat.gt(0) & heat.date.dt.year.gt(2024)].copy()
    path = OUT / "coal_shipments.csv.gz"
    metadata = json.loads((OUT / "raw_shipment_sources.json").read_text(encoding="utf-8"))
    if digest(path) != metadata["output_sha256"]:
        raise ValueError("Recovered shipment labels have changed")
    historic = pd.read_csv(path, parse_dates=["date"])
    missing_years = set(range(first-1, last+1)) - set(historic.date.dt.year)
    if missing_years:
        raise ValueError(f"Missing original mine identifiers for {sorted(missing_years)}")
    recent["date"] = recent.date.astype("datetime64[ns]")
    known = pd.concat([historic, recent[["mine", "plant", "date", "heat"]]], ignore_index=True)
    known["mine"] = known.mine.astype(int)
    return totals, known


def quality_summary(events, windows, stage):
    rows = []
    if windows.empty:
        return pd.DataFrame()
    valid = windows.groupby("mine").size()
    n_clusters = len(valid)
    ranks = (windows.pivot(index=["mine", "order_id"], columns="method", values="hits")
             .groupby(level=0).agg(["sum", "size"]))
    heights = ranks[("pearson", "size")].to_numpy()
    highest_hit_mine = ranks.xs("sum", axis=1, level=1).sum(axis=1).idxmax()
    rng = np.random.default_rng(556091)
    draws = rng.integers(n_clusters, size=(10000, n_clusters))
    for method, group in windows.groupby("method"):
        delta = (ranks[(method, "sum")] - ranks[("pearson", "sum")]).to_numpy()
        boot = delta[draws].sum(axis=1) / heights[draws].sum(axis=1)
        enough = n_clusters >= 10 and group.oracle.sum() > 0
        lo, hi = np.quantile(boot, [.025, .975]) if enough else (np.nan, np.nan)
        rows.append({
            "stage": stage, "method": method, "eligible_orders": len(events), "active_mines": n_clusters,
            "lists": len(group), "reviews": group.reviews.sum(), "hits": group.hits.sum(),
            "covered_link_events": group.covered.sum(), "oracle_hits": group.oracle.sum(),
            "covered_high_share": group.high_share.sum(), "hits_high_share": group.hits_high_share.sum(),
            "finite_reviews": group.finite_reviews.sum(),
            "highest_hit_mine": highest_hit_mine,
            "hits_without_highest_hit_mine": group.hits.sum() - ranks.loc[highest_hit_mine, (method, "sum")],
            "delta_hits_per_list": delta.sum()/heights.sum(), "lo95": lo, "hi95": hi,
        })
    return pd.DataFrame(rows)


def replacement_checks(edges, events):
    sample = edges.loc[edges.covered & edges.prior_season_focal_heat.gt(0)
                       & edges.prior_season_total_heat.gt(0) & edges.post_total_heat.notna()].copy()
    sample = sample.merge(events[["order_id", "production_change"]], on="order_id", validate="many_to_one")
    before, after = sample.prior_season_total_heat, sample.post_total_heat
    focal_before, focal_after = sample.prior_season_focal_heat, sample.post_focal_heat
    lost = focal_before-focal_after
    other_change = (after-focal_after)-(before-focal_before)
    declined = lost.ge(.10*focal_before)
    sample["focal_loss_fraction"] = lost/focal_before
    sample["share_replaced"] = (other_change/lost).where(declined)
    sample["aggregate_deficit"] = (before-after)/before
    sample["same_season_ship_share"] = focal_before/before
    return sample


def bounds_sensitivity(checks):
    sample = checks.loc[checks.production_change.between(-1, -.00001)].copy()
    rows = []
    for replacement in (0., .25, .5):
        for disturbance in (.05, .15, .30):
            cut = -sample.production_change
            lower = np.maximum(0, (sample.aggregate_deficit - disturbance)/cut)
            upper = np.minimum(1, (sample.aggregate_deficit + replacement + disturbance)/cut)
            observed = sample.same_season_ship_share
            rows.append((replacement, disturbance, len(sample), int(lower.gt(upper).sum()),
                         int(lower.gt(0).sum()), int((observed.ge(lower) & observed.le(upper)).sum())))
    return pd.DataFrame(rows, columns=["replacement_limit", "disturbance_limit", "linked_observations",
                                       "infeasible", "positive_lower_bound", "observed_share_in_interval"])


def run(stage, design):
    for item in json.loads((OUT / "source_files.json").read_text(encoding="utf-8")):
        if digest(CACHE / item["file"]) != item["sha256"]:
            raise ValueError(f"Input snapshot changed for {item['file']}")
    first, last = STAGES[stage]
    use_production = design == "production"
    if use_production:
        production = mine_production(first-3, last+1)
        events = production_collapses(production, first, last)
    else:
        all_orders = orders()
        events = select_orders(all_orders, first, last)
        production = mine_production(first-3, last+1, set(events.mine))
    ids = set(events.mine)
    monthly, known = energy_inputs(first-3, last+1, first, last)
    quarter = monthly.groupby(monthly.index.to_period("Q")).sum(min_count=3)
    mine_heat = {mine: group.pivot_table(index="date", columns="plant", values="heat", aggfunc="sum")
                 for mine, group in known[known.mine.isin(ids)].groupby("mine")}
    window_rows, lead_rows, edge_rows, event_rows = [], [], [], []
    for event in events.itertuples():
        month = event.issued.to_period("M").start_time
        baseline = monthly.loc[month-pd.DateOffset(months=12):month-pd.DateOffset(months=1)]
        months = 3 if use_production else 2
        offset = 0 if use_production else 1
        post_dates = pd.date_range(month+pd.DateOffset(months=offset), periods=months, freq="MS")
        prior_dates = post_dates-pd.DateOffset(years=1)
        after, before = monthly.reindex(post_dates), monthly.reindex(prior_dates)
        candidates = baseline.gt(0).sum().ge(8) & before.gt(0).sum().ge(2)
        names = monthly.columns[candidates].to_numpy()
        q = event.issued.to_period("Q")
        post_q = q if use_production else q+1
        base_q = post_q-4
        origin = production[event.mine] if event.mine in production else pd.Series(dtype=float)
        prod_before, prod_after = origin.get(base_q, np.nan), origin.get(post_q, np.nan)
        production_change = prod_after/prod_before-1 if prod_before > 0 else np.nan
        event_rows.append((event.order_id, event.mine, event.issued, event.days, event.msha_mine_name,
                           event.operator, event.controller, len(names), prod_before, prod_after,
                           production_change))
        if len(names) < K:
            continue
        focal = mine_heat.get(event.mine, pd.DataFrame()).reindex(index=monthly.index, columns=monthly.columns)
        labeled = focal.reindex(baseline.index).sum().gt(0)
        covered = set(labeled.index[labeled & candidates])
        reference_heat = baseline.sum(min_count=1)
        baseline_focal = focal.reindex(baseline.index).sum()
        high_share = set(baseline_focal.index[(baseline_focal/reference_heat).ge(.25)]) & covered
        prior_total, after_total = before.sum(min_count=months), after.sum(min_count=months)
        estimate = np.log1p(prior_total[names]) - np.log1p(after_total[names])
        q_dates = pd.period_range(q-8, q-1, freq="Q")
        x, y = origin.reindex(q_dates).to_numpy(), quarter.reindex(q_dates)[names].to_numpy()
        correlation = pearson(x[:, None], y)[0]
        correlation[~(np.isfinite(x[:, None]) & np.isfinite(y)).all(axis=0)] = np.nan
        methods = {"receipt_shortfall": estimate.to_numpy(), "pearson": correlation}
        if use_production:
            history = np.log1p(quarter.reindex(q_dates-4)[names]).set_axis(q_dates)
            seasonal = history - np.log1p(quarter.reindex(q_dates)[names])
            center = seasonal.median()
            spread = 1.4826 * seasonal.sub(center).abs().median()
            adjusted = ((estimate-center) / spread.clip(lower=.15)).where(seasonal.count() >= 6)
            methods["historical_shortfall"] = adjusted.to_numpy()
        for method, scores in methods.items():
            selection = best(scores, K)
            hits = len(covered.intersection(names[selection]))
            window_rows.append((event.order_id, event.mine, method, len(names), K, int(labeled.sum()),
                                len(covered), min(K, len(covered)), hits, len(high_share),
                                len(high_share.intersection(names[selection])), np.isfinite(scores).sum(),
                                np.isfinite(scores[selection]).sum()))
            lead_rows.extend((event.order_id, event.mine, method, rank, names[j], scores[j], names[j] in covered)
                             for rank, j in enumerate(selection, 1))
        prior_focal = focal.reindex(prior_dates).fillna(0).sum().where(prior_total.notna())
        after_focal = focal.reindex(post_dates).fillna(0).sum().where(after_total.notna())
        for plant in labeled.index[labeled]:
            edge_rows.append((event.order_id, event.mine, plant, bool(candidates[plant]),
                              baseline_focal[plant]/reference_heat[plant], prior_focal[plant],
                              after_focal[plant], prior_total[plant], after_total[plant]))

    windows = pd.DataFrame(window_rows, columns=["order_id", "mine", "method", "candidates", "reviews",
        "labels", "covered", "oracle", "hits", "high_share", "hits_high_share", "finite_scores",
        "finite_reviews"])
    leads = pd.DataFrame(lead_rows, columns=["order_id", "mine", "method", "rank", "plant", "score", "verified"])
    edges = pd.DataFrame(edge_rows, columns=["order_id", "mine", "plant", "covered", "pre_event_share",
                                           "prior_season_focal_heat", "post_focal_heat",
                                           "prior_season_total_heat", "post_total_heat"])
    first_stage = pd.DataFrame(event_rows, columns=["order_id", "mine", "issued", "days", "mine_name",
                                                   "operator", "controller", "candidates", "prior_production",
                                                   "post_production", "production_change"])
    if use_production:
        print(stage, len(events), "enrolled coal production collapses")
    else:
        risks = all_orders.loc[all_orders.issued.dt.year.between(first, last)]
        print(stage, len(risks), "operator coal orders,",
              risks.terminated.isna().sum(), "missing termination;", len(events), "enrolled")
    summary = quality_summary(events, windows, stage)
    for name, frame in (("coverage", windows), ("leads", leads), ("edges", edges),
                        ("events", first_stage), ("summary", summary)):
        prefix = f"{design}_{stage}"
        frame.to_csv(OUT / f"{prefix}_{name}.csv", index=False, lineterminator="\n", float_format="%.10g")
    if use_production:
        checks = replacement_checks(edges, first_stage)
        checks.to_csv(OUT / f"{prefix}_replacements.csv", index=False, lineterminator="\n", float_format="%.10g")
        bounds_sensitivity(checks).to_csv(OUT / f"{prefix}_bounds.csv", index=False, lineterminator="\n")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=STAGES)
    cli.add_argument("--design", choices=["orders", "production"], default="orders")
    args = cli.parse_args()
    run(args.stage, args.design)
