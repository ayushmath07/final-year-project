"""Test dated Boeing shocks against aircraft exposure documented by fleet sources."""
import duckdb
import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT
from src.link_screen import price_residuals


def win_rate(scores, exposed, controls):
    delta = scores[exposed].to_numpy()[:, None] - scores[controls].to_numpy()
    return ((delta > 0) + 0.5 * (delta == 0)).mean()


def prior_correlation(prior, candidates, origin="BA"):
    """Absolute partial Pearson correlation with the origin, controlling for SPY."""
    coefficients = {}
    for ticker in candidates:
        sample = prior[["SPY", origin, ticker]].dropna()
        if len(sample) < 230:
            continue
        design = np.column_stack([np.ones(len(sample)), sample.SPY])
        values = sample[[origin, ticker]].to_numpy()
        residuals = values - design @ np.linalg.lstsq(design, values, rcond=None)[0]
        coefficients[ticker] = abs(np.corrcoef(residuals.T)[0, 1])
    return pd.Series(coefficients)


def event_inputs(event, members, airlines):
    year = event.year
    history_start = pd.Timestamp(year - 2, 12, 20)
    observation_end = pd.Timestamp(year, 4, 30)
    frame = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet"), history_start, observation_end]).df()
    market_dates = pd.DatetimeIndex(frame.loc[frame.ticker.eq("SPY"), "date"]).sort_values()
    cutoff = market_dates[market_dates < event][-1]
    roster = members.loc[members.start.le(cutoff) & members.end.fillna(cutoff).ge(cutoff), "ticker"]
    frame = frame[frame.ticker.isin([*roster, *airlines, "BA", "SPY", "XLI"])]
    prices = frame.pivot(index="date", columns="ticker", values="adj_close").reindex(market_dates)
    market_panel = prices.drop(columns="XLI")
    prior = np.log(market_panel.where(market_panel > 0)).diff().loc[str(year - 1)]
    start = pd.Timestamp(year, 1, 1)
    market = price_residuals(market_panel, "SPY", start, observation_end)
    industrial = price_residuals(prices, "SPY", start, observation_end, sector_etfs=["XLI"])
    return market, industrial, prior


def main():
    events = pd.read_csv(DATA / "boeing_grounding_events.csv", parse_dates=["first_session"])
    fleets = pd.read_csv(DATA / "boeing_grounding_fleets.csv", parse_dates=["first_session"])
    members = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    ranked = []
    diagnostics = []
    for event in events.itertuples(index=False):
        date = event.first_session
        fleet = fleets.loc[fleets.first_session.eq(date)].set_index("ticker")
        exposed = fleet.index[fleet.aircraft_affected.gt(0)]
        controls = fleet.index[fleet.aircraft_affected.eq(0)]
        if len(fleet) != 5 or not fleet.index.is_unique or not len(exposed) or not len(controls):
            raise ValueError(f"invalid fleet labels for {date.date()}")
        market, industrial, prior = event_inputs(date, members, fleet.index)
        first = market.index.get_loc(date)
        window = market.index[first:first + 2]
        if len(window) != 2:
            raise ValueError(f"incomplete event window for {date.date()}")
        scores = pd.DataFrame({
            "two_session": -market.loc[window].sum(min_count=2),
            "first_session_only": -market.loc[window[0]],
            "next_session_only": -market.loc[window[1]],
            "industrial_adjusted": -industrial.loc[window].sum(min_count=2),
        }).drop(index="BA").dropna(subset=["two_session"])
        scores["prior_corr"] = prior_correlation(prior, scores.index)
        if scores.loc[fleet.index].isna().any().any():
            raise ValueError(f"incomplete calibration or scores for fleet labels on {date.date()}")
        score_names = scores.columns.to_list()
        scores = scores.join(scores.rank(ascending=False).add_suffix("_rank"))
        scores = scores.join(fleet[["aircraft_affected", "fleet_source"]])
        scores.insert(0, "event_date", date.date())
        ranked.append(scores.sort_values("two_session_rank").rename_axis("ticker"))

        actual = win_rate(scores.two_session, exposed, controls)
        placebo = []
        for index in range(min(60, len(market)) - 1):
            if abs(index - first) <= 5:
                continue
            values = market.iloc[index:index + 2][fleet.index]
            if values.notna().all().all():
                placebo.append(win_rate(-values.sum(), exposed, controls))
        diagnostics.append({
            "event_date": date.date(), "candidates": len(scores),
            "boeing_market_residual_t0": market.at[date, "BA"],
            "airline_pair_comparisons": len(exposed) * len(controls),
            **{name: win_rate(scores[name], exposed, controls) for name in score_names},
            "placebo_windows": len(placebo), "placebo_at_least_actual": sum(value >= actual for value in placebo),
        })
    summary = pd.DataFrame(diagnostics)
    pd.concat(ranked).to_csv(OUT / "boeing_grounding_rankings.csv")
    summary.to_csv(OUT / "boeing_grounding_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
