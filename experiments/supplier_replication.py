"""Evaluate unseen non-index suppliers with simultaneous and lagged responses."""
import hashlib
import json

import duckdb
import numpy as np
import pandas as pd

from experiments.large_network import DATA, OUT, SECTOR


def chart_panel():
    records = []
    for path in sorted((DATA/"supplier_charts").glob("*.json")):
        item = json.loads(path.read_text())
        if item["meta"]["symbol"].replace("-",".").upper() != path.stem.replace("-",".").upper():
            continue
        if item["meta"].get("currency") != "USD" or item["meta"].get("exchangeTimezoneName") != "America/New_York":
            continue
        dates = pd.to_datetime(item["timestamp"],unit="s",utc=True).tz_convert("America/New_York")
        quote = item["indicators"]["quote"][0]
        records.append(pd.DataFrame(dict(date=dates.tz_localize(None).normalize(),ticker=path.stem,
                          adj_close=item["indicators"]["adjclose"][0]["adjclose"],
                          turnover=np.array(quote["close"],float)*np.array(quote["volume"],float))))
    index = pd.read_csv(OUT/"universe.csv").ticker
    base = duckdb.sql("""select date,ticker,adj_close,close*volume as turnover from read_parquet(?)
        where date between '2024-01-01' and '2025-12-31' and source <> 'carried-patch'""",
        params=[str(DATA/"prices.parquet")]).df()
    base["date"] = base.date.astype("datetime64[ns]")
    raw = pd.concat([base[base.ticker.isin([*index,"SPY",*SECTOR])],*records],ignore_index=True)
    p = raw.pivot(index="date",columns="ticker",values="adj_close")
    p = p.loc[p.SPY.notna()].loc[:"2025"]
    r = np.log(p.where(p>0)).diff()
    cal = r.loc["2024"]
    eligible = sorted(set(cal.columns[cal.count()>=230])-set([*SECTOR,"SPY"]))
    corr = cal[eligible].apply(lambda x: cal[SECTOR].corrwith(x))
    x = np.column_stack([np.ones(len(r)),r.SPY])
    residuals = {}
    for name in eligible:
        y = r[name].to_numpy()
        use = (r.index.year==2024) & np.isfinite(x).all(axis=1) & np.isfinite(y)
        residual = y - x @ np.linalg.lstsq(x[use],y[use],rcond=None)[0]
        residuals[name] = residual / residual[use].std()
    turnover = raw.loc[raw.date.dt.year==2024].groupby("ticker").turnover.median()
    features = pd.DataFrame({"sector":corr.idxmax(),"vol":cal[eligible].std(),"turnover":turnover.reindex(eligible)})
    return pd.DataFrame(residuals,index=r.index).loc["2025"],features,set(index)


def profiles(sample, origin, take=None):
    z = sample.clip(-8,8)
    x = z[origin]
    shock = x.where(x.abs()>=2).apply(np.sign)
    take = np.arange(len(z)) if take is None else take
    sampled = z.iloc[take]
    contemporaneous = sampled.corrwith(x.iloc[take]).abs()
    def response(tag, delay):
        product = sampled.mul(tag.shift(delay).iloc[take],axis=0)
        return product.sum().abs() / (5 + product.count())
    shifted = pd.Series(np.roll(shock.to_numpy(),len(z)//2),index=z.index)
    return pd.DataFrame({"corr":contemporaneous,"instant":response(shock,0),
                         "lag":response(shock,1),"placebo":response(shifted,0)})


def main():
    panel, features, index = chart_panel()
    edges = pd.read_csv(DATA/"edgar_edges.csv")
    labels = edges[(edges.fiscal_year==2025)&edges.filing_url.str.contains(r'20251231[^/]*$') &
                   ~edges.supplier.isin(index)]
    controls = sorted(set(edges.supplier) & set(panel) - index)
    rows = []
    predictions = []
    selection = None
    for phase in ("development","test"):
        sample = panel[(panel.index.month<=6)==(phase=="development")]
        sample = sample.loc[:,sample.count()>=len(sample)*.90]
        for customer, group in labels.groupby("customer"):
            if customer not in sample:
                continue
            score = profiles(sample,customer)
            # Common percentile scale within the non-index supplier candidate universe.
            ranks = score.reindex([s for s in controls if s in sample and s!=customer]).rank(pct=True)
            if ranks.empty:
                continue
            blocked = set(edges.loc[edges.customer==customer,"supplier"]) | {customer}
            for supplier in group.supplier:
                bucket = int(hashlib.sha256(supplier.encode()).hexdigest(),16)%2
                if supplier not in ranks.index or bucket != int(phase=="test"):
                    continue
                pool = features.loc[ranks.index.difference(list(blocked))]
                pool = pool[pool.sector==features.at[supplier,"sector"]]
                if len(pool)<5:
                    continue
                distance = np.log(pool[["vol","turnover"]]/features.loc[supplier,["vol","turnover"]].astype(float)).pow(2).sum(axis=1)
                matched = distance.nsmallest(10).index
                methods = {"correlation":ranks["corr"],"instant":ranks.instant,
                           "lag":ranks.lag,"placebo":ranks.placebo}
                for weight in (.1,.25,.5):
                    methods[f"blend_{weight}"] = ((1-weight)*ranks["corr"]+weight*(ranks.instant+ranks.lag)/2)
                for name, values in methods.items():
                    if phase=="test" and name not in [selection,"correlation","instant","lag","placebo"]:
                        continue
                    wins = (values[supplier]>values[matched])+0.5*(values[supplier]==values[matched])
                    rows.append(dict(phase=phase,customer=customer,supplier=supplier,method=name,
                                     score=values[supplier],win=wins.mean(),controls="|".join(matched),
                                     event_count=(sample[customer].abs()>=2).sum()))
            if phase == "test" and any(r["customer"]==customer and r["phase"]=="test" for r in rows):
                weight = float(selection.split("_")[1])
                def blend(r):
                    return (1-weight)*r["corr"] + weight*(r.instant+r.lag)/2
                estimates = blend(ranks)
                rng = np.random.default_rng(2026)
                votes = pd.Series(0.,index=ranks.index)
                for _ in range(80):
                    starts = rng.integers(0,len(sample)-9,int(np.ceil(len(sample)/10)))
                    take = (starts[:,None]+np.arange(10)).ravel()[:len(sample)]
                    r = profiles(sample.loc[:,ranks.index.union([customer])],customer,take)
                    r = r.loc[ranks.index].rank(pct=True)
                    votes += blend(r).rank(pct=True) >= 0.90
                for name in estimates.index:
                    predictions.append(dict(customer=customer,supplier=name,score=estimates[name],
                                       rank=estimates.rank(ascending=False)[name],
                                       top_decile_frequency=votes[name]/80))
        if phase=="development":
            dev = pd.DataFrame(rows)
            gains = dev[dev.method.str.startswith("blend")].groupby(["method","customer"]).win.mean()
            selection = gains.groupby(level=0).mean().idxmax()
            (OUT/"replication_selection.json").write_text(json.dumps({"method":selection}))
    rows = pd.DataFrame(rows)
    rows.to_csv(OUT/"supplier_replication.csv",index=False)
    pd.DataFrame(predictions).to_csv(OUT/"replication_rankings.csv",index=False)
    print(selection,rows.groupby(["phase","method"]).win.count())
    print(rows.groupby(["phase","method","customer"]).win.mean().groupby(level=[0,1]).mean())


if __name__=="__main__":
    main()
