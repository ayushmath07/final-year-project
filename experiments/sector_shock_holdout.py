"""Test pre-period sector adjustment on non-calendar-year filing links."""
import re

import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT
from experiments.supplier_replication import chart_panel
from src.link_screen import rank_candidates


def calendar_check(data, panel):
    """Sensitivity to a common fractional rotation, preserving each origin's signed shocks."""
    outcomes = []
    events = data[(data.adjustment=="market_sector") & (data.method=="event")]
    for (src,end), links in events.groupby(["customer","end"]):
        sample = panel.loc[:end].clip(-8,8)
        sample = sample.loc[:, sample.count()>=.90*len(sample)]
        y = sample.drop(columns=src)
        signal = sample[src].where(sample[src].abs()>=2).apply(np.sign).fillna(0).to_numpy()
        offsets = np.floor(np.arange(100)*len(sample)/100).astype(int)
        tags = np.stack([np.roll(signal,i) for i in offsets])
        values = y.to_numpy()
        valid = np.isfinite(values).astype(float)
        values = np.nan_to_num(values)
        components = []
        for lag in (0,1):
            aligned = tags[:,:len(sample)-lag]
            component = abs(aligned@values[lag:])/(5+abs(aligned)@valid[lag:])
            components.append(pd.DataFrame(component,columns=y.columns).rank(axis=1,pct=True))
        score = (components[0]+components[1])/2
        for link in links.itertuples():
            comparisons = score[link.controls.split("|")].sub(score[link.supplier],axis=0)
            win = ((comparisons<0)+.5*(comparisons==0)).mean(axis=1)
            if not np.isclose(win.iloc[0],link.win):
                raise ValueError("unshifted score disagrees with original held-out comparison")
            outcomes.append(win.rename(src))
    means = pd.concat(outcomes,axis=1).T.groupby(level=0).mean().mean()
    means.rename("customer_weighted_win").rename_axis("fractional_shift_percent").to_csv(
        OUT/"sector_shock_calendars.csv")
    print("other calendars matching or beating actual",int((means.iloc[1:]>=means.iloc[0]).sum()),"of 99")


def main():
    labels = pd.read_csv(DATA/"edgar_edges.csv")
    fields = {}
    for adjust in [False, True]:
        fields[adjust], features, _ = chart_panel(sector_adjust=adjust)
    results = []
    for edge in labels[labels.fiscal_year==2025].itertuples():
        match = re.search(r"(2025\d{4})[^/]*$",edge.filing_url)
        if not match or match[1]=="20251231":
            continue
        end = pd.Timestamp(match[1])
        src,dst = edge.customer,edge.supplier
        series = [panel.loc[:end] for panel in fields.values()]
        if len(series[0])<60:
            continue
        eligible = (series[0].count()>=.9*len(series[0])) & (series[1].count()>=.9*len(series[1]))
        names = eligible[eligible].index
        if not {src,dst}<=set(names):
            continue
        known = labels.loc[labels.customer==src,"supplier"]
        controls = features.loc[names.difference([src,*known])]
        controls = controls[controls.sector==features.at[dst,"sector"]]
        if len(controls)<5:
            continue
        metrics = ["vol","turnover"]
        distance = np.log(controls[metrics]/features.loc[dst,metrics].astype(float)).pow(2).sum(axis=1)
        peers = distance.nsmallest(10).index
        for sample,adjustment in zip(series,["market","market_sector"]):
            scores = rank_candidates(sample[names],src)
            event = (scores.instant.rank(pct=True)+scores.lag.rank(pct=True))/2
            for method,score in [("blend",scores.score),("event",event),("correlation",scores["corr"])]:
                win = ((score[dst]>score[peers])+.5*(score[dst]==score[peers])).mean()
                results.append(dict(customer=src,supplier=dst,end=end.date(),days=len(sample),
                               adjustment=adjustment,method=method,win=win,rank=score.rank(ascending=False)[dst],
                               candidates=len(score),shocks=scores.origin_shocks.iloc[0],controls="|".join(peers),
                               filing_url=edge.filing_url))
    data = pd.DataFrame(results)
    data.to_csv(OUT/"sector_shock_holdout.csv",index=False)
    table = data.groupby(["customer","adjustment","method"]).win.mean().unstack(["adjustment","method"])
    draws = np.random.default_rng(38).integers(len(table),size=(10000,len(table)))
    def report(name,s):
        print(name,round(s.mean(),4),np.quantile(s.to_numpy()[draws].mean(axis=1),[.025,.975]))
    for key in table:
        report(key,table[key])
    for method in ["event","blend"]:
        report(method+" adjustment effect",table["market_sector",method]-table["market",method])
    report("adjusted blend minus adjusted correlation",table["market_sector","blend"]-table["market_sector","correlation"])
    print("links",len(data)//6,"customers",len(table))
    calendar_check(data,fields[True])


if __name__=="__main__":
    main()
