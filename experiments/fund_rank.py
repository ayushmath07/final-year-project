"""Rank all issuers for each fund without reading holdings."""
import json

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from experiments.fund_inputs import OUT, FAMILIES, digest
from experiments.settlement_rank import absolute
from src.fund_recovery import floors, least_squares

METHODS = ("floor","gap","lad","least_squares","pearson","adjusted","spearman","size","sector_size")
SECTORS = ["Communication Services","Consumer Discretionary","Consumer Staples","Energy",
           "Financials","Health Care","Industrials","Materials","Real Estate",
           "Information Technology","Utilities"]
SECTOR = {ticker:sector for funds,_ in FAMILIES.values()
          for ticker,sector in zip(funds.split(),SECTORS,strict=True)}


def panels():
    funds = pd.read_csv(OUT/"funds.csv")
    returns = pd.read_csv(OUT/"returns.csv.gz",float_precision="round_trip")
    roster = pd.read_csv(OUT.parent/"mandates/issuers.csv")
    size = roster[roster.eligible].groupby("ticker").weight_pct.sum()
    sectors = pd.read_csv(OUT.parent/"mandates/sectors.csv").set_index("ticker").sector
    for fund in funds.itertuples():
        data = returns[returns.report.eq(fund.date)].dropna(axis=1)
        tickers = sorted(set(data)&set(size.index))
        if (len(data)!=84 or data.date.max()>fund.date or data.date.min()<="2024-06-28"
                or not data.date.is_unique or len(tickers) not in (487,488)):
            raise ValueError("Incomplete panel")
        yield (fund, tickers, data[tickers].to_numpy()*1e4, data[fund.fund].to_numpy()*1e4,
               data.SPY.to_numpy()*1e4, size.loc[tickers].to_numpy(),sectors.loc[tickers].to_numpy())


def controls(x,y,spy,size,sector,symbol):
    market = np.column_stack((np.ones(len(y)),spy))
    all_prices = np.column_stack((x,y))
    resid = all_prices-market@np.linalg.lstsq(market,all_prices,rcond=None)[0]
    return dict(least_squares=least_squares(x,y),pearson=absolute(x,y),
                adjusted=absolute(resid[:,:-1],resid[:,-1]),
                spearman=absolute(rankdata(x,axis=0),rankdata(y)),size=size,
                sector_size=size+100*(sector==SECTOR[symbol]))


def rank():
    records, proofs = [], {}
    for fund,tickers,x,y,spy,size,sector in panels():
        scores,z,witnesses = floors(x,y)
        proofs[fund.fund] = z
        for j,vector in witnesses.items():
            proofs[fund.fund+"_"+tickers[j]] = vector
        scores.update(controls(x,y,spy,size,sector,fund.fund))
        rows = pd.DataFrame(dict(fund=fund.fund,family=fund.family,ticker=tickers,**scores))
        for method in METHODS:
            rows[method+"_rank"] = rows[method].round(10).rank(method="first",ascending=False).astype("int64")
        records.append(rows)
        print(fund.fund,len(rows),len(witnesses),"certificates",flush=True)
    data = pd.concat(records,ignore_index=True)
    np.savez_compressed(OUT/"proofs.npz",**proofs)
    data.to_csv(OUT/"ranks.csv.gz",index=False,lineterminator="\n",
                compression={"method":"gzip","mtime":0})
    names = ["funds.csv","returns.csv.gz","proofs.npz","ranks.csv.gz",
             "../mandates/issuers.csv","../mandates/sectors.csv"]
    meta = dict(pairs=len(data),files={name:digest(OUT/name) for name in names})
    (OUT/"freeze.json").write_text(json.dumps(meta,indent=2)+"\n")


if __name__=="__main__":
    rank()
