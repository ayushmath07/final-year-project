"""Test whether isolated origin shocks recover more filing-verified customer links."""
import argparse
import json
from functools import cache

import duckdb
import numpy as np
import pandas as pd

from experiments.boeing_grounding import prior_correlation
from experiments.incremental_shock_response import archive_2025, archive_2026, paired_summary
from experiments.large_network import DATA, OUT
from experiments.overnight_links import load_prices


BLEND_WEIGHTS = (0.0, 0.10, 0.25, 0.50)
SELECTION = OUT / "shock_breadth_selection.json"


def breadth_weights(reference, candidates):
    """Return a weight for each date and candidate, excluding that candidate from the count."""
    observed = reference.notna()
    extreme = reference.abs().ge(2)
    count = observed.sum(axis=1).to_numpy()[:, None] - observed.reindex(
        columns=candidates, fill_value=False
    ).to_numpy()
    hit = extreme.sum(axis=1).to_numpy()[:, None] - extreme.reindex(
        columns=candidates, fill_value=False
    ).to_numpy()
    totals = len(reference.columns) - candidates.isin(reference.columns).astype(int)
    enough = (count >= .80 * totals) & (count > 0)
    breadth = np.divide(hit, count, out=np.full(count.shape, np.nan), where=enough)
    return pd.DataFrame(1 / (1 + breadth / .05), index=reference.index, columns=candidates)


def event_percentile(response, signs, weights):
    components = []
    for lag in (0, 1):
        mass = weights.shift(lag).where(response.notna())
        signed = response.mul(signs.shift(lag), axis=0)
        value = signed.mul(mass).sum().abs() / (5 + mass.sum())
        components.append(value.rank(pct=True))
    return (components[0] + components[1]) / 2


def rotate_observed(weights, numerator):
    def rotate(term):
        observed = term.dropna()
        return pd.Series(np.roll(observed, len(observed) * numerator // 4), index=observed.index)

    return weights.apply(rotate).reindex(weights.index)


def score_origin(sample, origin, candidates, reference, peers, blend_weights, rotations):
    series = sample[origin].clip(-8, 8)
    response = sample.loc[:, candidates].clip(-8, 8)
    signs = np.sign(series.where(series.abs().ge(2)))
    market = breadth_weights(sample[reference], candidates)
    peer = breadth_weights(sample[peers], candidates)
    common = market.notna() & peer.notna()
    market = market.where(common).where(signs.notna(), axis=0)
    peer = peer.where(common).where(signs.notna(), axis=0)
    unweighted = pd.DataFrame(1., index=peer.index, columns=peer.columns).where(peer.notna())

    corr = response.corrwith(series).abs()
    corr_pct = corr.rank(pct=True)
    plain = event_percentile(response, signs, unweighted)
    from_peers = event_percentile(response, signs, peer)
    from_market = event_percentile(response, signs, market)
    scores = pd.DataFrame({
        "correlation": corr, "event": plain, "original_blend": .90 * corr_pct + .10 * plain,
        "peer_event": from_peers, "market_event": from_market,
        "market_blend_0.10": .90 * corr_pct + .10 * from_market,
    })
    for weight in blend_weights:
        scores[f"peer_blend_{weight:.2f}"] = (1 - weight) * corr_pct + weight * from_peers
    if rotations:
        for shift in (1, 2, 3):
            rotated = event_percentile(response, signs, rotate_observed(peer, shift))
            scores[f"rotated_{shift}"] = .90 * corr_pct + .10 * rotated
    return scores, peer.count(), peer.sum()


def evaluate(panel, evidence, eligible, cohort, membership, returns, blend_weights, rotations):
    rows = []
    start = panel.index[0]
    cutoff = returns.index[returns.index < start][-1]
    active = membership.start.le(cutoff) & membership.end.fillna(cutoff).ge(cutoff)
    reference = set(membership.loc[active, "ticker"]) & set(panel.columns) & set(returns.columns)
    calibration = returns.loc[str(start.year - 1)]
    reference = reference & set(calibration.columns[calibration.count().ge(230)])

    @cache
    def find_peers(origin):
        ordered = prior_correlation(calibration, sorted(reference - {origin}), origin).dropna()
        nearest = ordered.nlargest(30).index
        if len(nearest) < 30:
            raise ValueError(f"fewer than 30 calibration peers for {origin}")
        return nearest

    for (origin, end), group in evidence.groupby(["customer", "end"]):
        sample = panel.loc[:end]
        market_names = sorted(reference - {origin})
        candidates = pd.Index(sorted(set(eligible(sample)) - {origin}))
        scores, event_count, weight_sum = score_origin(
            sample, origin, candidates, market_names, find_peers(origin), blend_weights, rotations
        )
        ranks = scores.rank(ascending=False)
        for edge in group.itertuples(index=False):
            controls = edge.controls.split("|")
            target, compared = scores.loc[edge.supplier], scores.loc[controls]
            if target.isna().any() or compared.isna().any().any():
                raise ValueError(f"incomplete scores for {origin}, {edge.supplier}, {end}")
            wins = compared.lt(target).mean() + .5 * compared.eq(target).mean()
            edge_ranks = ranks.loc[edge.supplier]
            if rotations:
                # Ranks from distinct permutations are kept in the detailed records.
                wins["rotation_mean"] = wins[[f"rotated_{k}" for k in (1, 2, 3)]].mean()
            for method, win in wins.items():
                rows.append(dict(cohort=cohort, customer=origin, supplier=edge.supplier, end=end,
                                 method=method, win=win, rank=edge_ranks.get(method, np.nan),
                                 candidates=len(scores), events=event_count[edge.supplier],
                                 weight_mass=weight_sum[edge.supplier], controls=edge.controls))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true", help="choose the blend weight using H1 2025")
    args = parser.parse_args()
    prices = load_prices(start="2023-12-20")["adj_close"]
    returns = np.log(prices.where(prices.gt(0))).diff()
    membership = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    if args.development:
        panel, evidence, eligible = archive_2025(True)
        scores = evaluate(panel, evidence, eligible, "2025 H1", membership, returns, BLEND_WEIGHTS, False)
        stats = paired_summary(scores)
        blends = stats.loc[stats.method.str.startswith("peer_blend_")]
        chosen = blends.sort_values(["mean_win", "method"], ascending=[False, True]).iloc[0]
        weight = float(chosen.method.rsplit("_", 1)[1])
        SELECTION.write_text(json.dumps({"weight": weight}) + "\n", encoding="utf-8")
        stats.to_csv(OUT / "shock_breadth_development.csv", index=False)
        print(f"Selected peer blend weight {weight:.2f}")
    else:
        weight = json.loads(SELECTION.read_text(encoding="utf-8"))["weight"]
        if weight not in BLEND_WEIGHTS:
            raise ValueError("invalid frozen weight")
        blocks = []
        for cohort, archive in (("2025 H2", archive_2025(False)), ("FY2026", archive_2026())):
            panel, evidence, eligible = archive
            blocks.append(evaluate(panel, evidence, eligible, cohort, membership, returns, sorted({weight, .10}), True))
        scores = pd.concat(blocks, ignore_index=True)
        stats = paired_summary(scores)
        stats.loc[stats.method.eq("rotation_mean"), "top_10"] = np.nan
        scores.to_csv(OUT / "shock_breadth_test_links.csv", index=False)
        stats.to_csv(OUT / "shock_breadth_test_summary.csv", index=False)
    print(stats.to_string(index=False))


if __name__ == "__main__":
    main()
