"""Compare physical and information dates for two documented supplier-facility fires."""
import duckdb
import pandas as pd

from experiments.large_network import DATA, OUT
from src.link_screen import price_residuals


def load_episode(events, membership):
    first = events.first_session.min()
    start = pd.Timestamp(first.year - 2, 12, 20)
    end = events.first_session.max() + pd.Timedelta(days=7)
    frame = duckdb.sql("""
        SELECT date, ticker, adj_close FROM read_parquet(?)
        WHERE date BETWEEN ? AND ? AND source <> 'carried-patch'
    """, params=[str(DATA / "prices.parquet"), start, end]).df()
    calendar = pd.DatetimeIndex(frame.loc[frame.ticker.eq("SPY"), "date"]).sort_values()
    cutoff = calendar[calendar < first][-1]
    current = membership.start.le(cutoff) & membership.end.fillna(cutoff).ge(cutoff)
    roster = set(membership.loc[current, "ticker"]) | set(events.target) | {"SPY", "XLY"}
    prices = frame.loc[frame.ticker.isin(roster)].pivot(
        index="date", columns="ticker", values="adj_close"
    ).reindex(calendar)
    evaluation_start = pd.Timestamp(first.year, 1, 1)
    market = price_residuals(prices.drop(columns="XLY"), "SPY", evaluation_start, end)
    sector = price_residuals(prices, "SPY", evaluation_start, end, sector_etfs=["XLY"])
    return cutoff, market, sector


def signed_response(residuals, event):
    position = residuals.index.get_loc(event.first_session)
    window = residuals.iloc[position:position + event.sessions]
    if len(window) != event.sessions:
        raise ValueError(f"incomplete window for {event.episode} {event.stage}")
    return event.sign * window.sum(min_count=event.sessions), window.index[-1]


def empirical_tail(history, observed):
    """Estimate each candidate's upper tail from comparable signed historical windows."""
    return (1 + history.ge(observed).sum()) / (1 + history.count())


def score_episode(events, membership):
    cutoff, market, sector = load_episode(events, membership)
    first = events.first_session.min()
    history = market.iloc[:market.index.get_loc(first) - 4]
    score_frames = {}
    priors = {}
    end_sessions = {}
    for event in events.itertuples(index=False):
        response, end_sessions[event.stage] = signed_response(market, event)
        sector_response, _ = signed_response(sector, event)
        prior = (event.sign * history.rolling(event.sessions, min_periods=event.sessions).sum()).iloc[
            event.sessions - 1:
        ].tail(90)
        priors[event.stage] = prior
        score_frames[event.stage] = pd.DataFrame({
            "market_score": response,
            "sector_score": sector_response,
            "tail_probability": empirical_tail(prior, response).where(prior.count().ge(60)),
        }).dropna()

    roster = pd.concat(score_frames, axis=1, join="inner").index
    if len(roster) < 2 or not set(events.target) <= set(roster):
        raise ValueError(f"no usable common roster for {events.episode.iloc[0]}")
    summaries, all_ranks, date_checks = [], [], []
    for event in events.itertuples(index=False):
        scores = score_frames[event.stage].loc[roster]
        ranks = pd.DataFrame({
            "market_rank": scores.market_score.rank(ascending=False),
            "sector_rank": scores.sector_score.rank(ascending=False),
            "tail_rank": scores.tail_probability.rank(),
        })
        prior = priors[event.stage].loc[:, roster].dropna()
        prior_rank = prior.rank(axis=1, ascending=False)[event.target]
        actual_rank = ranks.loc[event.target, "market_rank"]
        info = {"episode": event.episode, "stage": event.stage, "first_session": event.first_session.date()}
        summaries.append(dict(info, last_session=end_sessions[event.stage].date(), target=event.target,
                              main=event.main, sign=event.sign, roster_date=cutoff.date(),
                              candidates=len(roster), **scores.loc[event.target].to_dict(),
                              **ranks.loc[event.target].to_dict(), date_windows=len(prior_rank),
                              date_windows_at_least_actual=int(prior_rank.le(actual_rank).sum())))
        all_ranks.append(scores.join(ranks).assign(**info).rename_axis("candidate"))
        date_checks.append(prior_rank.rename("target_rank").to_frame().assign(**info).rename_axis("comparison_end"))
    return pd.DataFrame(summaries), pd.concat(all_ranks), pd.concat(date_checks)


def main():
    data = pd.read_csv(DATA / "plant_disruption_events.csv", parse_dates=["first_session"])
    membership = duckdb.read_parquet(str(DATA / "membership_intervals.parquet")).df()
    results = [score_episode(episode, membership) for _, episode in data.groupby("episode", sort=False)]
    summary, ranks, placebo = (pd.concat(frames) for frames in zip(*results, strict=True))
    summary.to_csv(OUT / "plant_disruption_summary.csv", index=False)
    ranks.to_csv(OUT / "plant_disruption_rankings.csv")
    placebo.to_csv(OUT / "plant_disruption_placebo.csv")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
