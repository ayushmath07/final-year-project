"""Rank the fixed 2022 GM award labels using the Mendeley price panel."""
from pathlib import Path

import numpy as np
import pandas as pd

from src.link_screen import price_residuals, rank_candidates


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "real"
OUT = ROOT / "reports" / "research" / "large_network"


def main():
    with pd.ExcelFile(DATA / "mendeley_main.xlsx", engine="openpyxl") as book:
        stocks = book.parse("StockPrice", index_col=0)
        market = book.parse("Rm&Rf", usecols=[0, 3], index_col=0).iloc[:, 0]
    prices = stocks.join(market.rename("market"), how="left", validate="one_to_one")
    if prices.loc["2021":"2022", "market"].isna().any():
        raise ValueError("missing benchmark on a stock price date")
    sample = price_residuals(prices, "market", "2022-01-01", "2022-12-31")
    scores = rank_candidates(sample, "GM").rename(columns={"rank": "blend_rank"})
    scores["event_rank"] = rank_candidates(sample, "GM", method="event")["rank"]
    scores["corr_rank"] = scores["corr"].rank(ascending=False)
    labels = pd.read_csv(DATA / "gm_2022_award_crosswalk.csv").set_index("ticker")
    if not labels.index.is_unique or not labels.index.isin(scores.index).all():
        raise ValueError("the frozen labels must each correspond to one scored ticker")
    scores = scores.join(labels.award_recipient)
    prior = np.log(prices.loc[:, scores.index.union(["GM"])]).diff().loc["2021"]
    features = pd.DataFrame({"gm_corr": prior.corrwith(prior.GM).abs(), "vol": prior.std()})
    features = features.loc[scores.index].rank(pct=True)
    unlabeled = features.drop(index=labels.index)
    comparisons = []
    for ticker in labels.index:
        distance = unlabeled.sub(features.loc[ticker]).pow(2).sum(axis=1, skipna=False)
        for control in distance.dropna().sort_index().nsmallest(20).index:
            row = {"supplier": ticker, "control": control}
            for method in ("blend", "event", "corr"):
                ranks = scores[f"{method}_rank"]
                row[method] = float(ranks[ticker] < ranks[control]) + 0.5 * (ranks[ticker] == ranks[control])
            comparisons.append(row)
    pairs = pd.DataFrame(comparisons)
    if not pairs.groupby("supplier").size().reindex(labels.index).eq(20).all():
        raise ValueError("insufficient comparison companies")
    scores.to_csv(OUT / "gm_2022_rankings.csv")
    pairs.to_csv(OUT / "gm_2022_comparisons.csv", index=False)
    # Leave out one signed event at a time, retaining all sessions for correlation.
    signed = np.sign(sample.GM.where(sample.GM.abs() >= 2))
    candidates = sample[scores.index].clip(-8, 8)
    sensitivity = {}
    for day in signed.dropna().index:
        kept = signed.copy()
        kept.loc[day] = np.nan
        blend = 0.90 * scores["corr"].rank(pct=True)
        for delay in (0, 1):
            products = candidates.mul(kept.shift(delay), axis=0)
            response = products.sum().abs() / (5 + products.count())
            blend += 0.05 * response.rank(pct=True)
        sensitivity[day.date()] = blend.rank(ascending=False)
    pd.DataFrame(sensitivity).to_csv(OUT / "gm_2022_leave_one_shock_out.csv")
    print(len(sample), "sessions,", len(scores), "candidates,", scores.origin_shocks.iloc[0], "GM shocks")
    columns = ["blend_rank", "event_rank", "corr_rank"]
    print(scores.loc[labels.index, columns])
    print("Matched wins", pairs[["blend", "event", "corr"]].mean().to_dict())


if __name__ == "__main__":
    main()
