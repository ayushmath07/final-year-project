"""Re-evaluate matched calendar-year links using independently recorded earnings dates."""
import argparse

import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT
from experiments.supplier_replication import chart_panel


def window_scores(origin, responses, starts):
    pair_returns = responses[starts] * np.sign(origin[starts,None])
    count = np.isfinite(pair_returns).sum(axis=0)
    return np.divide(np.abs(np.nansum(pair_returns,axis=0)), count,
                     out=np.full(count.shape,np.nan), where=count==len(starts))


def replication_calendar(origins, pilot, observed):
    raw = pd.read_csv(DATA/"nasdaq_origin_earnings_2025.csv")
    # An estimated announcement with no reported EPS is ineligible.
    eps = raw.eps.astype(str).str.replace(r"[(),$]","",regex=True)
    reported = raw[pd.to_numeric(eps,errors="coerce").notna()].copy()
    reported["date"] = pd.to_datetime(reported.date)
    reported["surprise"] = pd.to_numeric(reported.surprise,errors="coerce")
    checked = pilot.merge(reported[["customer","date"]].drop_duplicates(),on=["customer","date"],
                          how="left",indicator=True,validate="one_to_one")
    print("issuer dates found with reported EPS:",int((checked._merge=="both").sum()),"of",len(checked))
    audit = []
    calendars = []
    for src in sorted(origins):
        rows = reported[reported.customer==src].sort_values("date")
        reason = "included"
        if src in set(pilot.customer):
            reason = "original study"
        elif len(rows)!=4 or rows.date.nunique()!=4 or rows.fiscal_quarter.nunique()!=4:
            reason = "requires four reported dates for four distinct quarters"
        elif not rows.date.isin(observed.index).all() or observed.loc[rows.date,src].isna().any():
            reason = "incomplete price windows"
        if reason=="included":
            calendars.append(rows)
        audit.append(dict(customer=src,reported_rows=len(rows),status=reason))
    pd.DataFrame(audit).to_csv(OUT/"earnings_replication_coverage.csv",index=False)
    return pd.concat(calendars,ignore_index=True)


def plot_replication(summary):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    labels = {"earnings":"Earnings dates","price_extremes":"Four largest price moves",
              "correlation":"Full-year correlation","pre_announcement":"Before the announcement",
              "eps_surprise":"Signed by EPS surprise"}
    data = summary[summary.metric.isin(labels)].iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.4,3.6),layout="constrained")
    ax.axvline(.5,color="0.55",linestyle="--",linewidth=1)
    for y,row in enumerate(data.itertuples()):
        color = "#084d5d" if row.metric=="earnings" else "#626c77"
        ax.hlines(y,row.low,row.high,color=color,linewidth=2)
        ax.plot(row.mean,y,"o",color=color)
    ax.set_yticks(range(len(data)),[labels[s] for s in data.metric])
    ax.set_xlim(0,1)
    ax.set_ylim(-.6,len(data)-.4)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Matched supplier win rate (95% customer-bootstrap interval)")
    ax.set_title("Quarterly earnings and supplier returns, 2025")
    ax.spines[["right","top","left"]].set_visible(False)
    fig.savefig(OUT/"earnings_replication.png",dpi=180)
    plt.close(fig)


def main(replication=False):
    panel,_,_ = chart_panel(sector_adjust=True)
    two_day = (panel + panel.shift(-1)).iloc[:-3]
    later = (panel.shift(-2) + panel.shift(-3)).iloc[:-3]
    index = pd.read_csv(OUT/"pair_results.csv")
    links = pd.concat([index[(index.phase=="test") & (index.adjustment=="market") &
                             (index.method=="correlation")], pd.read_csv(OUT/"heldout_evidence.csv")])
    events = pd.read_csv(DATA/"customer_earnings_2025.csv",parse_dates=["date"])
    prefix = "customer_earnings"
    if replication:
        events = replication_calendar(set(links.customer),events,two_day)
        prefix = "earnings_replication"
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
            if replication and mode=="delayed" and dates.min()>=2:
                # Negative-time control: the two sessions immediately before publication.
                pre = (panel.shift(2)+panel.shift(1)).reindex(two_day.index)
                estimates["pre_announcement"] = window_scores(origin,pre.to_numpy(),dates)
            if replication and calendar.surprise.notna().all():
                # Secondary attribution test. Orient each response by EPS surprise alone.
                signed = response.iloc[dates].mul(np.sign(calendar.surprise.to_numpy()),axis=0)
                estimates["eps_surprise"] = signed.mean(skipna=False).abs().to_numpy()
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
    results[~results.method.str.startswith("shift_")].to_csv(OUT/f"{prefix}_links.csv",index=False)
    means = results.groupby(["window","method","customer"]).win.mean().groupby(level=[0,1]).mean().unstack()
    means.T.to_csv(OUT/f"{prefix}_calendars.csv")
    print(means[["earnings","price_extremes","correlation"]])
    for mode,row in means.iterrows():
        shifts = row.filter(like="shift_")
        print(mode,"shifts at least as good",sum(shifts>=row.earnings),"of",len(shifts))
    if replication:
        delayed = results[results.window=="delayed"]
        paired = delayed.groupby(["customer","method"]).win.mean().unstack()
        rng = np.random.default_rng(42)
        summaries = []
        estimates = {key:paired[key] for key in ["earnings","price_extremes","correlation","pre_announcement","eps_surprise"]
                     if key in paired}
        for benchmark in ["price_extremes","correlation","pre_announcement"]:
            estimates[f"earnings_minus_{benchmark}"] = paired.earnings-paired[benchmark]
        for key, estimate in estimates.items():
            values = estimate.dropna().to_numpy()
            boot = rng.choice(values,size=(10000,len(values))).mean(axis=1)
            low,high = np.quantile(boot,[.025,.975])
            summaries.append(dict(metric=key,origins=len(values),mean=values.mean(),low=low,high=high))
        summary = pd.DataFrame(summaries)
        summary.to_csv(OUT/"earnings_replication_summary.csv",index=False)
        plot_replication(summary)
        print(summary.round(4).to_string(index=False))
    print(results[(results.method=="earnings")&(results.window=="concurrent")].groupby("customer").win.agg(["count","mean"]))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replication",action="store_true")
    main(parser.parse_args().replication)
