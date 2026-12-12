"""Build price panels using dated fund identifiers, without fetching holdings."""
from pathlib import Path
import json
import time

import duckdb
import pandas as pd
import requests

from experiments.settlement_rank import ROOT, DATA, FILES, digest

OUT = ROOT/"reports/research/fund_recovery"
CACHE = ROOT/"reports/_build/fund_recovery"
BASE = ("https://huggingface.co/datasets/trader298/sec-nport/resolve/"
        "a9ace4083d364415e6e558c3514d9e6aa3519519/{}/year=2025/quarter=1/data.parquet")
QUOTE = "https://query1.finance.yahoo.com/v8/finance/chart/"
# Communications, discretionary, staples, energy, financials, health, industrials,
# materials, real estate, technology and utilities, in that order.
FAMILIES = {
    "SPDR": ("XLC XLY XLP XLE XLF XLV XLI XLB XLRE XLK XLU",
             [62095,6408,6409,6410,6411,6412,6413,6414,51152,6415,6416]),
    "Vanguard": ("VOX VCR VDC VDE VFH VHT VIS VAW VNQ VGT VPU",
                 [4443,4446,4447,4448,4449,4450,4451,4441,2924,4452,4445]),
    "iShares": ("IYZ IYC IYK IYE IYF IYH IYJ IYM IYR IYW IDU",
                [4333,4320,4431,4321,4323,4324,4325,4318,4328,4329,4332])
}


def fetch(filename, url):
    dest = CACHE/filename
    if not dest.exists():
        with requests.get(url,timeout=120,headers={"User-Agent":"Mozilla/5.0"}) as response:
            response.raise_for_status()
            if filename.endswith(".parquet"):
                if response.content[:4] != b"PAR1" or response.content[-4:] != b"PAR1":
                    raise ValueError("Incomplete archive")
            elif not response.json()["chart"]["result"][0]["indicators"].get("adjclose"):
                raise ValueError("No adjusted closes")
            dest.write_bytes(response.content)
            time.sleep(.35)
    return dict(file=filename,url=url,sha256=digest(dest),size=dest.stat().st_size)


def fund_roster():
    submissions = duckdb.read_parquet(str(CACHE/"submission5.parquet"))
    info = duckdb.read_parquet(str(CACHE/"info5.parquet"))
    reports = duckdb.sql("""SELECT SERIES_ID AS series, SERIES_NAME AS name,
        ACCESSION_NUMBER AS accession, REPORT_DATE AS date, FILING_DATE AS filed
        FROM info JOIN submissions USING (ACCESSION_NUMBER) WHERE SUB_TYPE='NPORT-P'
        AND REPORT_DATE BETWEEN '2024-11-01' AND '2025-01-31'""").df()
    chosen = pd.DataFrame([(s,f,"S"+str(code).zfill(9))
                           for f,(tickers,ids) in FAMILIES.items()
                           for s,code in zip(tickers.split(),ids,strict=True)],
                          columns=["fund","family","series"])
    result = chosen.merge(reports, on="series")
    if len(result)!=33 or result.fund.nunique()!=33 or result.accession.nunique()!=33:
        raise ValueError("Invalid series mapping")
    return result


def quotes(fund):
    chart = json.loads((CACHE/(fund+".json")).read_text())["chart"]["result"][0]
    if chart["meta"]["symbol"]!=fund or chart["meta"]["currency"]!="USD":
        raise ValueError("Symbol or currency mismatch")
    days = pd.to_datetime(chart["timestamp"],unit="s",utc=True).tz_convert(
        "America/New_York").tz_localize(None).normalize()
    return pd.Series(chart["indicators"]["adjclose"][0]["adjclose"],index=days)


def prepare():
    CACHE.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    records = [fetch("submission5.parquet",BASE.format("SUBMISSION")),
               fetch("info5.parquet",BASE.format("FUND_REPORTED_INFO"))]
    funds = fund_roster()
    for fund in funds.fund:
        url = QUOTE+fund+"?period1=1717200000&period2=1738454400&interval=1d"
        records.append(fetch(fund+".json",url))
        print(fund,len(quotes(fund)),flush=True)
    stocks = DATA/"prices.parquet"
    if digest(stocks)!=FILES["prices"]:
        raise ValueError("Historical stock archive mismatch")
    issuers = pd.read_csv(OUT.parent/"mandates/issuers.csv")
    issuers = issuers[issuers.eligible].sort_values("ticker").drop_duplicates("ticker")
    raw = duckdb.sql("""SELECT ticker,date,adj_close FROM read_parquet(?)
        WHERE date BETWEEN '2024-06-01' AND '2025-01-31'
        AND source NOT LIKE '%patch%' AND adj_close>0""",params=[str(stocks)]).df()
    p = raw.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    p = p.loc[p.SPY.notna()]
    panels = []
    for day,group in funds.groupby("date"):
        w = p.loc[:day].tail(85)
        if len(w)!=85 or w.index.min()<=pd.Timestamp("2024-06-28"):
            raise ValueError("Invalid dates")
        panel = w.reindex(columns=["SPY",*issuers.ticker]).dropna(axis=1)
        for f in group.fund:
            panel[f] = quotes(f).reindex(w.index)
        if panel.isna().any().any() or panel.min().min()<=0:
            raise ValueError("Incomplete quote coverage")
        returns = panel.pct_change(fill_method=None).iloc[1:]
        panels.append(returns.assign(date=returns.index,report=day))
        print(day,len(group),len(panel.columns)-len(group)-1,w.index.min(),w.index.max())
    manifest = OUT/"price_inputs.json"
    if manifest.exists() and records!=json.loads(manifest.read_text()):
        raise ValueError("Inputs drifted")
    manifest.write_text(json.dumps(records,indent=2)+"\n")
    funds.to_csv(OUT/"funds.csv",index=False,lineterminator="\n")
    pd.concat(panels).to_csv(OUT/"returns.csv.gz",index=False,lineterminator="\n",
                             compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    prepare()
