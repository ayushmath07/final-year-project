"""Evaluate endpoint-excluding common factors against archived commercial links."""
import argparse
import hashlib
import json
from functools import cache

import numpy as np
import pandas as pd

from experiments.incremental_shock_response import paired_summary
from experiments.large_network import DATA, OUT, SECTOR
from experiments.overnight_links import inputs, load_prices
from src.link_screen import profiles


COUNTS = (0, 3, 10)
SELECTION = OUT / "reference_factor_selection.json"


def standard_residual(y, factors, calibration):
    design = np.column_stack([np.ones(len(y)), factors])
    values = y.to_numpy()
    use = calibration & np.isfinite(values) & np.isfinite(design).all(axis=1)
    if use.sum() < 230:
        return np.full(len(y), np.nan)
    residual = values - design @ np.linalg.lstsq(design[use], values[use], rcond=None)[0]
    scale = residual[use].std()
    return residual / scale if scale > 1e-12 else np.full(len(y), np.nan)


def partitions(names):
    return pd.Series({name: hashlib.sha256(name.encode("ascii")).digest()[0] % 4 for name in names})


def factor_scores(reference, calibration, count):
    """Learn weights in calibration and form contemporaneous reference portfolios."""
    if reference.shape[1] < count:
        raise ValueError("too few reference stocks for the selected factor count")
    observed = reference.notna().mean(axis=1).ge(.90)
    complete_input = reference.fillna(0).to_numpy()
    _, _, vectors = np.linalg.svd(complete_input[calibration & observed], full_matrices=False)
    projected = complete_input @ vectors[:count].T
    projected[~observed] = np.nan
    return projected


def adjustment_views(prices, year, max_count):
    returns = np.log(prices.where(prices > 0)).diff().loc[:str(year)]
    calibration = returns.index.year == year - 1
    year_returns = returns.loc[calibration]
    indices = set(pd.read_csv(OUT / "universe.csv").ticker)
    names = year_returns.columns[year_returns.count().ge(230)].difference(["SPY", *SECTOR])
    market = pd.DataFrame({
        name: standard_residual(returns[name], returns[["SPY"]], calibration) for name in names
    }, index=returns.index).dropna(axis=1, how="all")
    groups = partitions(market.columns)
    sector = {}
    for name in market:
        matched = year_returns[SECTOR].corrwith(year_returns[name]).idxmax()
        sector[name] = standard_residual(returns[name], returns[["SPY", matched]], calibration)
    sector = pd.DataFrame(sector, index=returns.index)

    @cache
    def components(excluded):
        reference = market[sorted(indices.intersection(groups.index[~groups.isin(excluded)]))]
        return factor_scores(reference, calibration, max_count)

    @cache
    def view(adjustment, excluded):
        if adjustment == "market":
            return market.loc[str(year)]
        if adjustment == "sector":
            return sector.loc[str(year)]
        count = int(adjustment.removeprefix("pc"))
        factors = components(excluded)[:, :count]
        columns = groups.index[groups.isin(excluded)]
        adjusted = {name: standard_residual(market[name], factors, calibration) for name in columns}
        return pd.DataFrame(adjusted, index=market.index).loc[str(year)]

    return groups, view


def score_origin(view, groups, names, origin, start, end, adjustment):
    pieces = []
    for group in sorted(groups.loc[names].unique()):
        targets = groups.loc[names]
        targets = targets.index[targets.eq(group)]
        excluded = tuple(sorted({groups.at[origin], group}))
        panel = view(adjustment, excluded).loc[start:end, [origin, *targets]]
        scores = profiles(panel, origin).loc[targets, ["corr", "instant", "lag"]]
        scores["shocks"] = int(panel[origin].abs().ge(2).sum())
        pieces.append(scores)
    components = pd.concat(pieces).dropna()
    if len(components) != len(names):
        raise ValueError(f"incomplete candidate scores for {origin} with {adjustment} adjustment")
    pct = components[["corr", "instant", "lag"]].rank(pct=True)
    event = (pct.instant + pct.lag) / 2
    return pd.DataFrame({"corr": components["corr"], "event": event,
                         "blend": .90 * pct["corr"] + .10 * event}), components.shocks


def evaluate(evidence, cohort, panel, eligible, groups, view, adjustments, start):
    rows = []
    for (origin, end), pair_group in evidence.groupby(["customer", "end"]):
        names = pd.Index(sorted(set(eligible(panel.loc[start:end])) - {origin}))
        for adjustment in adjustments:
            scores, shocks = score_origin(view, groups, names, origin, start, end, adjustment)
            ranks = scores.rank(ascending=False)
            for edge in pair_group.itertuples(index=False):
                controls = edge.controls.split("|")
                block = scores.loc[controls]
                reference = scores.loc[edge.supplier]
                if reference.isna().any() or block.isna().any().any():
                    raise ValueError(f"incomplete scores for {origin}, {edge.supplier}, {adjustment}")
                wins = block.lt(reference).mean() + .5 * block.eq(reference).mean()
                for method, win in wins.items():
                    name = "correlation" if (adjustment, method) == ("market", "corr") else f"{adjustment}_{method}"
                    rows.append(dict(cohort=cohort, customer=origin, supplier=edge.supplier, end=end, method=name,
                                     win=win, rank=ranks.at[edge.supplier, method], candidates=len(scores),
                                     shocks=shocks.at[edge.supplier], controls=edge.controls))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true")
    args = parser.parse_args()
    if not args.development:
        chosen = json.loads(SELECTION.read_text(encoding="utf-8"))["count"]
        if chosen not in COUNTS:
            raise ValueError("invalid frozen factor choice")
        print("Development-selected additional factors:", chosen)
    adjustments = ["market", "sector", *[f"pc{k}" for k in COUNTS if k]]
    prices = load_prices(start="2024-01-01")
    adjusted_close = prices["adj_close"]
    groups, view = adjustment_views(adjusted_close, 2025, max(COUNTS))
    daily = view("market", ()).clip(-8, 8)
    index = set(pd.read_csv(OUT / "universe.csv").ticker)
    suppliers = set(pd.read_csv(DATA / "edgar_edges.csv").supplier) - index
    archive = pd.read_csv(OUT / "supplier_replication.csv")
    phase = "development" if args.development else "test"
    first, end = ("2025-01-01", "2025-06-30") if args.development else ("2025-07-01", "2025-12-31")
    edges = archive.loc[archive.phase.eq(phase) & archive.method.eq("correlation")].assign(end=end)

    def eligible_25(sample):
        return set(sample.columns[sample.count().ge(.90 * len(sample))]) & suppliers

    result = evaluate(edges, "2025 H1" if args.development else "2025 H2", daily, eligible_25,
                      groups, view, adjustments, first)
    if args.development:
        stats = paired_summary(result)
        names = {f"pc{k}_blend" if k else "market_blend": k for k in COUNTS}
        selection = stats.loc[stats.method.isin(names)].assign(count=lambda frame: frame.method.map(names))
        count = int(selection.sort_values(["mean_win", "count"], ascending=[False, True]).iloc[0]["count"])
        SELECTION.write_text(json.dumps({"count": count}) + "\n", encoding="utf-8")
        stats.to_csv(OUT / "reference_factor_development.csv", index=False)
        print("Selected additional factors:", count)
    else:
        _, daily, gap, session = inputs(prices)
        groups, view = adjustment_views(adjusted_close, 2026, max(COUNTS))
        archive = pd.read_csv(OUT / "overnight_fy2026.csv")
        edges = archive.loc[archive.method.eq("correlation")]

        def eligible_26(sample):
            minimum = .90 * len(sample)
            return daily.columns[(sample.count() >= minimum) & (gap.loc[sample.index].count() >= minimum)
                                 & (session.loc[sample.index].count() >= minimum)]

        replication = evaluate(edges, "FY2026", daily, eligible_26, groups, view, adjustments, "2026-01-01")
        result = pd.concat([result, replication], ignore_index=True)
        result.to_csv(OUT / "reference_factor_test_links.csv", index=False)
        stats = paired_summary(result)
        stats.to_csv(OUT / "reference_factor_test_summary.csv", index=False)
    print(stats.to_string(index=False))


if __name__ == "__main__":
    main()
