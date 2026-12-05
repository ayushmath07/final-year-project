"""Re-evaluate matched calendar-year links using issuer-announced earnings dates."""
import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT
from experiments.supplier_replication import chart_panel


def window_scores(origin, responses, starts):
    pair_returns = responses[starts] * np.sign(origin[starts,None])
    count = np.isfinite(pair_returns).sum(axis=0)
    return np.divide(np.abs(np.nansum(pair_returns,axis=0)), count,
                     out=np.full(count.shape,np.nan), where=count==len(starts))


def main():
    panel,_,_ = chart_panel(sector_adjust=True)
    two_day = (panel + panel.shift(-1)).iloc[:-3]
    later = (panel.shift(-2) + panel.shift(-3)).iloc[:-3]
    index = pd.read_csv(OUT/"pair_results.csv")
    links = pd.concat([index[(index.phase=="test") & (index.adjustment=="market") &
                             (index.method=="correlation")], pd.read_csv(OUT/"heldout_evidence.csv")])
    events = pd.read_csv(DATA/"customer_earnings_2025.csv",parse_dates=["date"])
    rows = []
    for src, calendar in events.groupby("customer"):
        dates = two_day.index.get_indexer(calendar.date)
        if len(set(dates))!=4 or min(dates)<0:
            raise ValueError("expected four distinct observed announcement sessions")
        names = two_day.columns
        origin = two_day[src].to_numpy()
        # Use four price moves for a fair event-count comparison; their windows cannot overlap.
        extreme = []
        for i in np.argsort(-np.abs(origin)):
            if np.isfinite(origin[i]) and all(abs(i-j)>=2 for j in extreme):
                extreme.append(i)
            if len(extreme)==4:
                break
        methods = {"earnings":dates, "price_extremes":extreme}
        for quarter in range(4):
            methods[f"omit_{quarter+1}"] = np.delete(dates,quarter)
        for shift in range(1,len(two_day)):
            methods[f"shift_{shift}"] = (dates+shift)%len(two_day)
        for mode,response in [("concurrent",two_day),("delayed",later)]:
            estimates = {k:window_scores(origin,response.to_numpy(),np.asarray(v)) for k,v in methods.items()}
            estimates["correlation"] = panel.corrwith(panel[src]).abs().to_numpy()
            scores = pd.DataFrame(estimates,index=names)
            for row in links[links.customer==src].itertuples():
                peers = scores.loc[row.controls.split("|")]
                target = scores.loc[row.supplier]
                diff = peers.rsub(target,axis=1)
                wins = ((diff>0)+.5*(diff==0)).where(diff.notna()).mean()
                for method,win in wins.items():
                    rows.append((src,row.supplier,mode,method,win))
    results = pd.DataFrame(rows,columns=["customer","supplier","window","method","win"])
    results[~results.method.str.startswith("shift_")].to_csv(OUT/"customer_earnings_links.csv",index=False)
    means = results.groupby(["window","method","customer"]).win.mean().groupby(level=[0,1]).mean().unstack()
    means.T.to_csv(OUT/"customer_earnings_calendars.csv")
    print(means[["earnings","price_extremes","correlation"]])
    for mode,row in means.iterrows():
        shifts = row.filter(like="shift_")
        print(mode,"shifts at least as good",sum(shifts>=row.earnings),"of",len(shifts))
    print(results[(results.method=="earnings")&(results.window=="concurrent")].groupby("customer").win.agg(["count","mean"]))


if __name__=="__main__":
    main()
