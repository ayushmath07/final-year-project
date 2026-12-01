"""Evaluate fixed daily-return scores against Apple's end-FY2023 disclosure."""
import duckdb
import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT, SECTOR
from src.link_screen import price_residuals, rank_candidates


def main():
    members = duckdb.read_parquet(str(DATA/"membership_intervals.parquet")).df()
    cutoff = pd.Timestamp("2022-12-30")
    eligible = members.loc[(members.start<=cutoff) & (members.end.fillna(cutoff)>=cutoff),"ticker"]
    frame = duckdb.sql("""select date,ticker,adj_close from read_parquet(?)
                        where date between '2021-12-30' and '2023-09-30'
                        and source <> 'carried-patch'""",params=[str(DATA/"prices.parquet")]).df()
    p = frame[frame.ticker.isin([*eligible,*SECTOR,"SPY"])].pivot(index="date",columns="ticker",values="adj_close")
    p = p.loc[p.SPY.notna()]
    sample = price_residuals(p.drop(columns=SECTOR),"SPY","2023-01-01","2023-09-30")
    scores = rank_candidates(sample,"AAPL")
    hist = np.log(p).diff().loc["2022"]
    scores["sector_proxy"] = hist[scores.index].apply(lambda y: hist[SECTOR].corrwith(y).idxmax())
    network = pd.read_csv(DATA/"apple_fy2023_crosswalk.csv").set_index("ticker")
    scores = scores.join(network)
    known = scores.page.notna()
    for method in ["score","corr","instant","lag"]:
        ranks = scores[method].rank(ascending=False)
        within = []
        for ticker,row in scores.loc[known].iterrows():
            peers = scores.loc[(~known)&(scores.sector_proxy==row.sector_proxy),method]
            within.append(((row[method]>peers)+.5*(row[method]==peers)).mean())
        print(method,"median rank",ranks[known].median(),"top 25",int((ranks[known]<=25).sum()),
              "sector-proxy peer wins",np.mean(within))
    scores.to_csv(OUT/"apple_fy2023_rankings.csv")
    # Follow-up timing diagnostic: preserve signed shocks, response series and
    # the number of eligible lagged rows at every shift.
    x = sample.AAPL.to_numpy()
    events = np.where(abs(x[:-1])>=2,np.sign(x[:-1]),0.0)
    y = sample.loc[:,scores.index].iloc[1:].clip(-8,8).to_numpy()
    shifts = np.stack([np.roll(events,k) for k in range(len(events))])
    values = abs(shifts @ np.nan_to_num(y))/(5 + abs(shifts) @ np.isfinite(y).astype(float))
    wins = []
    for j in np.flatnonzero(known):
        peers = (~known) & (scores.sector_proxy==scores.sector_proxy.iloc[j])
        differences = values[:,[j]] - values[:,peers.to_numpy()]
        wins.append(((differences>0)+.5*(differences==0)).mean(axis=1))
    calendar = np.mean(wins,axis=0)
    print("lag timing check",calendar[0],sum(calendar[1:]>=calendar[0]),"of",len(calendar)-1)
    pd.Series(calendar,name="matched_win").rename_axis("shift_sessions").to_csv(OUT/"apple_fy2023_calendar.csv")
    print("scored",len(scores),"documented",known.sum(),"shocks",scores.origin_shocks.iloc[0])


if __name__=="__main__":
    main()
