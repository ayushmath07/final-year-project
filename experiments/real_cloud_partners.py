"""Rank candidates using market data, then join dated public partner labels."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.group_var import fit_group_var
from src.preprocessing import log_returns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/real"


def main():
    prices = pd.read_csv(DATA / "us_large_caps_2022_2025.csv", index_col="Date", parse_dates=True)
    returns = log_returns(prices)
    market = returns.pop("SPY")
    design = np.column_stack([np.ones(len(market)), market])
    history = returns.index.year < 2024
    beta = np.linalg.lstsq(design[history], returns.loc[history], rcond=None)[0]
    residual = returns - design @ beta
    states = (residual / residual.loc[history].std(ddof=0)).loc["2024":"2025"]
    firm = states.columns.get_loc("NVDA")
    dates = pd.read_csv(DATA / "nvidia_earnings_dates.csv", parse_dates=["date"])
    reaction = states.index.searchsorted(dates.date, side="right")
    lags = 2
    if (reaction + lags >= len(states)).any():
        raise ValueError("Incomplete post-announcement window")
    marked = np.zeros(len(states), dtype=bool)
    for lag in range(1, lags + 1):
        marked[reaction + lag] = True
    w = 1 + 5 * marked[lags:]
    scores = pd.DataFrame(index=states.columns)
    for method, weights in (("event", w), ("uniform", np.ones_like(w)),
                            ("shifted", np.roll(w, len(w)//2))):
        _, coef = fit_group_var(states.to_numpy(), lags, 0.02, weights)
        scores[method] = np.linalg.norm(coef[:, :, firm], axis=0)
    scores["correlation"] = states.corr()["NVDA"].abs()
    scores = scores.drop(index="NVDA")
    methods = list(scores.columns)
    network = pd.read_csv(DATA / "nvidia_h100_network.csv")
    assert pd.to_datetime(network.disclosed).max() < states.index.min()
    assert set(network.target) <= set(scores.index)
    scores["listed"] = scores.index.isin(network.target)
    for method in methods:
        rank = scores[method].rank(ascending=False, method="average")
        scores[f"{method}_rank"] = rank
        print(method, "partner ranks", rank[scores.listed].to_dict(),
              "mean", rank[scores.listed].mean())
    scores.sort_values("event_rank").to_csv(ROOT / "reports/research/real_cloud_rankings.csv",
                                            index_label="candidate")
    # Sensitivity check across all circular offsets of the same event calendar.
    calendar = []
    for offset in range(len(w)):
        _, coef = fit_group_var(states.to_numpy(), lags, 0.02, np.roll(w, offset))
        strength = pd.Series(np.linalg.norm(coef[:, :, firm], axis=0), index=states.columns)
        ranks = strength.drop("NVDA").rank(ascending=False)
        calendar.append(ranks.loc[network.target].mean())
    assert np.isclose(calendar[0], scores.loc[scores.listed, "event_rank"].mean())
    print("Other offsets matching or improving actual mean rank:",
          sum(value <= calendar[0] for value in calendar[1:]), "of", len(calendar)-1)
    print(len(states), "trading sessions;", marked.sum(), "weighted sessions")


if __name__ == "__main__":
    main()
