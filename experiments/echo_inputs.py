"""Reconstruct adjusted A-share returns without reading customer records."""
import hashlib
from pathlib import Path
import re
import tarfile

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT/"reports/_build/exposure_paths"
OUT = ROOT/"reports/research/echo"
YEARS = (2017,2019,2021,2023)
ARCHIVE = "https://github.com/noblechang/a-share-data/releases/download/FREE_DATA_v0/a-share-raw-v0.tar"
EXPECTED = "9e5d9d7386f695f5b255b4d44adb435aec410c5df4276f8db44be111deed0d35"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def unpack():
    import requests
    CACHE.mkdir(parents=True,exist_ok=True)
    path = CACHE/"daily.tar"
    if not path.exists():
        tmp = CACHE/"daily.part"
        with requests.get(ARCHIVE,stream=True,timeout=150) as r, tmp.open("wb") as handle:
            r.raise_for_status()
            for chunk in r.iter_content(1024*1024):
                handle.write(chunk)
        if digest(tmp)!=EXPECTED:
            raise ValueError("Unexpected archive")
        tmp.rename(path)
    if digest(path)!=EXPECTED:
        raise ValueError("Price archive checksum")
    use = re.compile(r"raw/(?:(?:bars_daily|adj_factors)/CN_(?:SSE|SZSE)_[0-9]{6}|"
                     r"trade_calendar/trade_calendar|industry_snapshots/industry_monthly)\.parquet")
    seen = set()
    with tarfile.open(path,"r:") as archive:
        for m in archive:
            if not m.isfile() or not use.fullmatch(m.name):
                continue
            if m.name in seen:
                raise ValueError("Duplicate file")
            dest = CACHE/m.name
            dest.parent.mkdir(parents=True,exist_ok=True)
            payload = archive.extractfile(m).read()
            if not dest.exists() or dest.read_bytes()!=payload:
                dest.write_bytes(payload)
            seen.add(m.name)
    print("Unpacked",len(seen),flush=True)
    if len(seen)!=2*5559+2:
        raise ValueError("Unexpected exchange coverage")


def prepare():
    unpack()
    con = duckdb.connect(config={"threads":4,"memory_limit":"2GB"})
    con.from_parquet(str(CACHE/"raw/bars_daily/*.parquet")).create_view("bars")
    con.from_parquet(str(CACHE/"raw/adj_factors/*.parquet")).create_view("factors")
    con.from_parquet(str(CACHE/"raw/trade_calendar/trade_calendar.parquet")).create_view("calendar")
    print(con.sql("SELECT count(*),count(distinct code) FROM bars").fetchall(),flush=True)
    con.sql("""CREATE TEMP TABLE actions AS
        SELECT code,CAST(dividOperateDate AS DATE) AS dt,CAST(backAdjustFactor AS DOUBLE) AS mult
        FROM factors""")
    if con.sql("""SELECT 1 FROM actions GROUP BY code,dt
                  HAVING count(*)>1 OR min(mult)<=0 LIMIT 1""").fetchall():
        raise ValueError("Ambiguous adjustment")
    # Keep all actions including pre-sample adjustments. The ASOF join never
    # applies an action whose effective date is later than the price date.
    dest = CACHE/"bars.parquet"
    for year in YEARS:
        print("Panel",year,flush=True)
        con.execute("""COPY (
            WITH valid AS (
                SELECT code,CAST(date AS DATE) AS dt,TRY_CAST(close AS DOUBLE) AS raw,
                    TRY_CAST(preclose AS DOUBLE) AS reference, TRY_CAST(open AS DOUBLE) AS start
                FROM bars
                WHERE substr(date,1,4) IN (?,?) AND tradestatus='1' AND TRY_CAST(volume AS DOUBLE)>0
                AND TRY_CAST(close AS DOUBLE)>0 AND TRY_CAST(open AS DOUBLE)>0)
            SELECT v.*,coalesce(a.mult,1.) AS factor
            FROM valid v ASOF LEFT JOIN actions a ON v.code=a.code AND v.dt>=a.dt
        ) TO ? (FORMAT PARQUET)""",[str(year-1),str(year),str(dest)])
        d = con.from_parquet(str(dest)).df()
        days = con.sql("""SELECT calendar_date FROM calendar WHERE is_trading_day='1'
                            ORDER BY calendar_date""").df()
        days = pd.DatetimeIndex(days.calendar_date)
        days = days[days.year.isin([year-1,year])]
        d["symbol"] = d.code.str[-6:]
        if d.code.nunique()!=d.symbol.nunique() or not d.dt.isin(days).all():
            raise ValueError("Ambiguous symbol or trading calendar")
        def wide(field):
            return d.pivot(index="dt",columns="symbol",values=field).reindex(days)
        adj = wide("raw")*wide("factor")
        adj_return = np.log(adj).diff()
        quoted = np.log(wide("raw")/wide("reference").where(lambda v:v>0))
        diff = (adj_return-quoted).abs()
        use = adj_return[days.year==year]
        print("Discrepancies over 0.1%, 1%, max",int((diff>.001).sum().sum()),
              int((diff>.01).sum().sum()),diff.max().max(),flush=True)
        print("Observed",len(use),use.shape[1],use.min().min(),use.max().max(),flush=True)
        np.savez_compressed(CACHE/f"panel{year}.npz",symbols=np.array(adj.columns.tolist(),dtype="U6"),
                            dates=days.to_numpy(dtype='datetime64[D]'),returns=adj_return.to_numpy(),
                            discrepancy=diff.to_numpy(),intraday=np.log(wide("raw")/wide("start")).to_numpy())
    con.close()


if __name__=="__main__":
    prepare()
