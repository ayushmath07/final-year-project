"""Calendar-aligned later study. Only administrative data and prices before locking."""
import json
import duckdb
import numpy as np
import pandas as pd
import requests

from experiments.fund_inputs import OUT as PRIOR, CACHE, DATA, FILES, BASE, QUOTE, fetch, quotes, digest
from experiments.mandate_inputs import SP
from experiments.paired_exposure import universe, digest_key
from experiments.fund_rank import SECTORS

OUT = PRIOR.parent/"partition"
ENDPOINT = BASE.replace("quarter=1","quarter=4")
FAMILIES = {
    "Invesco": ("RSPC RSPD RSPS RSPG RSPF RSPH RSPN RSPM RSPR RSPT RSPU",
                [63395,60798,60809,60811,60813,60814,60815,60816,60788,60789,60790]),
    "Fidelity": ("FCOM FDIS FSTA FENY FNCL FHLC FIDU FMAT FREL FTEC FUTY",
                 [42579,42570,42572,42573,42574,42575,42576,42578,47984,42577,42571])
}
DAY = "2025-10-31"


def metadata():
    submissions = duckdb.read_parquet(str(CACHE/"sub2025q4.parquet"))
    info = duckdb.read_parquet(str(CACHE/"info2025q4.parquet"))
    reports = duckdb.sql("""SELECT SERIES_ID AS series, SERIES_NAME AS name,
        ACCESSION_NUMBER AS accession, REPORT_DATE AS date, FILING_DATE AS filed
        FROM info JOIN submissions USING (ACCESSION_NUMBER) WHERE SUB_TYPE='NPORT-P'
        AND REPORT_DATE='2025-10-31'""").df()
    chosen = pd.DataFrame([(s,f,"S"+str(code).zfill(9),sector)
                           for f,(tickers,ids) in FAMILIES.items()
                           for s,code,sector in zip(tickers.split(),ids,SECTORS,strict=True)],
                          columns=["fund","family","series","sector"])
    result = chosen.merge(reports,on="series")
    if len(result)!=22 or result.fund.nunique()!=22 or result.accession.nunique()!=22:
        raise ValueError("Series match")
    for r in result.itertuples():
        sector = r.sector.replace("Information Technology","Technology")
        if sector not in r.name or r.family not in r.name:
            raise ValueError("Fund name does not match sector")
    return result


def roster(records):
    dest = CACHE/"partition"
    dest.mkdir(exist_ok=True,parents=True)
    for stem in ("ishares","wikipedia","tidyquant"):
        url = SP.format(stem).replace("20240628","20250630")
        path = dest/(stem+".csv")
        if not path.exists():
            response = requests.get(url,timeout=60)
            response.raise_for_status()
            path.write_bytes(response.content)
        records.append(dict(file="partition/"+path.name,url=url,sha256=digest(path),size=path.stat().st_size))
    issuers = universe(dest)
    dated = pd.read_csv(dest/"ishares.csv")
    dated.symbol = dated.symbol.replace({"BRKB":"BRK-B","BFB":"BF-B"})
    isin = dated.set_index("symbol").ISIN.loc[issuers.symbol]
    if not isin.is_unique or not isin.str.fullmatch("[A-Z0-9]{12}").all():
        raise ValueError("Unusable international security identifiers")
    issuers["isin_hash"] = [digest_key(s) for s in isin]
    wiki = pd.read_csv(dest/"wikipedia.csv")
    sector = dict(zip(wiki.Symbol.str.replace(".","-",regex=False),wiki["GICS Sector"]))
    issuers["sector"] = issuers.symbol.map(sector)
    if (issuers.sector.isna().any() or issuers.groupby("ticker").sector.nunique().max()>1
            or issuers.ticker.nunique()!=500):
        raise ValueError("Sector or grouping")
    return issuers


def prepare():
    CACHE.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    records = [fetch("sub2025q4.parquet",ENDPOINT.format("SUBMISSION")),
               fetch("info2025q4.parquet",ENDPOINT.format("FUND_REPORTED_INFO"))]
    funds,issuers = metadata(),roster(records)
    stocks = DATA/"prices.parquet"
    if digest(stocks)!=FILES["prices"]:
        raise ValueError("Stock price archive changed")
    raw = duckdb.sql("""SELECT date,ticker,adj_close FROM read_parquet(?)
        WHERE date BETWEEN '2025-06-11' AND '2025-10-31'
        AND adj_close>0 AND source NOT LIKE '%patch%'""",params=[str(stocks)]).df()
    prices = raw.pivot(index="date",columns="ticker",values="adj_close").sort_index()
    prices = prices[prices.SPY.notna()]
    panel = prices.reindex(columns=["SPY",*sorted(set(issuers.ticker))]).dropna(axis=1)
    issuers["eligible"] = issuers.ticker.isin(panel.columns)
    if set(panel.columns)&set(funds.fund):
        raise ValueError("Ticker collision")
    for fund in funds.fund:
        url = QUOTE+fund+"?period1=1748736000&period2=1762041600&interval=1d"
        records.append(fetch(fund+".json",url))
        panel[fund] = quotes(fund).reindex(panel.index)
        print(fund,int(panel[fund].isna().sum()),flush=True)
    if (panel.isna().any().any() or panel.min().min()<=0 or not np.isfinite(panel).all().all()
            or panel.tail(85).index[0]<=pd.Timestamp("2025-06-30")
            or panel.index[-1]!=pd.Timestamp(DAY)):
        raise ValueError("Invalid price history")
    manifest = OUT/"inputs.json"
    if manifest.exists() and records!=json.loads(manifest.read_text()):
        raise ValueError("Inputs revised")
    manifest.write_text(json.dumps(records,indent=2)+"\n")
    funds.to_csv(OUT/"funds.csv",index=False,lineterminator="\n")
    issuers.to_csv(OUT/"issuers.csv",index=False,lineterminator="\n")
    (panel/panel.iloc[0]).to_csv(OUT/"paths.csv.gz",lineterminator="\n",
                                 compression={"method":"gzip","mtime":0})
    print(len(panel),panel.index[-85],panel.shape[1]-23,"eligible issuers")


if __name__=="__main__":
    prepare()
