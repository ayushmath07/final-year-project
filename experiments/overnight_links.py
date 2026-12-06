"""Frozen FY2026 test: origin overnight gaps and subsequent supplier intraday moves."""
import json
import re

import duckdb
import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT, SECTOR


def load_prices(start="2024-12-01"):
    index = pd.read_csv(OUT/"universe.csv").ticker
    base = duckdb.sql("""select date,ticker,open,close,adj_close,volume from read_parquet(?)
        where date between ? and '2026-10-31' and source <> 'carried-patch'""",
        params=[str(DATA/"prices.parquet"), start]).df()
    base = base[base.ticker.isin([*index,"SPY",*SECTOR])].copy()
    base["date"] = base.date.astype("datetime64[ns]")
    frames = [base]
    for path in sorted((DATA/"supplier_charts").glob("*.json")):
        c = json.loads(path.read_text())
        meta = c["meta"]
        if (meta.get("currency"),meta.get("exchangeTimezoneName")) != ("USD","America/New_York"):
            continue
        if meta["symbol"].replace("-", ".").upper() != path.stem.replace("-", ".").upper():
            continue
        q = c["indicators"]["quote"][0]
        dates = pd.to_datetime(c["timestamp"],unit="s",utc=True).tz_convert("America/New_York")
        frames.append(pd.DataFrame(dict(date=dates.tz_localize(None).normalize(),ticker=path.stem,
                    open=q["open"],close=q["close"],volume=q["volume"],
                    adj_close=c["indicators"]["adjclose"][0]["adjclose"])))
    prices = pd.concat(frames).pivot(index="date",columns="ticker",values=["open","close","adj_close","volume"])
    return prices.loc[prices["adj_close"].SPY.notna()].astype(float)


def inputs(prices=None):
    prices = load_prices() if prices is None else prices
    def log_positive(v):
        return np.log(v.where(v>0))
    daily = log_positive(prices["adj_close"]).diff()
    session = log_positive(prices["close"])-log_positive(prices["open"])
    gap = daily-session
    cal = daily.loc["2025"]
    tickers = cal.columns[(cal.count()>=230)&~cal.columns.isin(["SPY",*SECTOR])]
    features = pd.DataFrame({"sector":cal[tickers].apply(lambda x: cal[SECTOR].corrwith(x).idxmax()),
                 "vol":cal[tickers].std(),"turnover":(prices["close"]*prices["volume"]).loc["2025",tickers].median()})
    def residuals(panel):
        market = panel.SPY
        result = {}
        for name in tickers:
            history = panel.loc["2025",name].dropna()
            m = market.reindex(history.index)
            beta = history.cov(m)/m.var()
            net = panel[name]-beta*market
            result[name] = ((net-net.loc["2025"].mean())/net.loc["2025"].std()).clip(-8,8)
        return pd.DataFrame(result).loc["2026"]
    return features, residuals(daily), residuals(gap), residuals(session)


def main():
    features,daily,gap,session = inputs()
    labels = pd.read_csv(DATA/"edgar_edges.csv")
    metrics = []
    for edge in labels[labels.fiscal_year==2026].itertuples():
        match = re.search(r'(2026\d{4})[^/]*$',edge.filing_url)
        if not match:
            continue
        end = pd.to_datetime(match[1])
        d,g,s = (p.loc[:end] for p in (daily,gap,session))
        names = d.columns[(d.count()>=.9*len(d))&(s.count()>=.9*len(d))&(g.count()>=.9*len(d))]
        src,dst = edge.customer,edge.supplier
        if len(d)<40 or not {src,dst}<=set(names):
            continue
        exclude = [src,*labels.loc[labels.customer==src,"supplier"]]
        pool = features.loc[names.difference(exclude)]
        pool = pool[pool.sector==features.at[dst,"sector"]]
        if len(pool)<5:
            continue
        distance = np.log(pool[["vol","turnover"]]/features.loc[dst,["vol","turnover"]].astype(float)).pow(2).sum(axis=1)
        controls = distance.nsmallest(10).index
        shock = np.sign(g[src]).where(g[src].abs()>=2)
        def response(tag):
            prod = s.mul(tag,axis=0)
            return prod.sum().abs()/(5+prod.count())
        daily_score = d.corrwith(d[src]).abs()
        event_score = response(shock)
        pool_names = names.drop(src)
        blend = .9*daily_score[pool_names].rank(pct=True)+.1*event_score[pool_names].rank(pct=True)
        for method,values in dict(correlation=daily_score,event=event_score,blend=blend,
                   continuous=s.corrwith(g[src]).abs(),
                   placebo=response(pd.Series(np.roll(shock,len(d)//2),index=d.index))).items():
            win = ((values[dst]>values[controls])+.5*(values[dst]==values[controls])).mean()
            metrics.append(dict(customer=src,supplier=dst,end=end.date(),days=len(d),shocks=shock.count(),
                 method=method,rank=values[pool_names].rank(ascending=False)[dst],candidates=len(pool_names),
                 win=win,controls="|".join(controls),filing_url=edge.filing_url))
    results = pd.DataFrame(metrics)
    results.to_csv(OUT/"overnight_fy2026.csv",index=False)
    means = results.groupby(["customer","method"]).win.mean().unstack()
    means["blend_gain"] = means.blend-means.correlation
    draws = np.random.default_rng(38).integers(len(means),size=(10000,len(means)))
    print(len(results)//5,"links",len(means),"customers")
    for method in means:
        y = means[method].to_numpy()
        print(method,y.mean(),np.quantile(y[draws].mean(axis=1),[.025,.975]))


if __name__=="__main__":
    main()
