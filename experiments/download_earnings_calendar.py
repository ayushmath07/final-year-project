"""Cache Nasdaq's reported earnings on 2025 trading sessions for evaluated origins."""
import json
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from experiments.large_network import DATA, OUT


def download(day):
    path = DATA/"nasdaq_calendar_cache"/f"{day}.json"
    if not path.exists():
        with requests.Session() as session:
            retry = Retry(total=3,backoff_factor=1,status_forcelist=[429,500,502,503,504])
            session.mount("https://",HTTPAdapter(max_retries=retry))
            response = session.get("https://api.nasdaq.com/api/calendar/earnings",
                                   params={"date":day},headers={"User-Agent":"Mozilla/5.0","Accept":"application/json"},timeout=30)
            response.raise_for_status()
            data = response.json()["data"]
            if not isinstance(data,dict) or pd.Timestamp(data["asOf"]).date().isoformat()!=day:
                raise ValueError(f"unexpected calendar date: {day}")
            if "rows" not in data:
                raise ValueError(f"missing rows: {day}")
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data),encoding="utf8")
            tmp.replace(path)
    return json.loads(path.read_text(encoding="utf8"))["rows"] or []


def main():
    (DATA/"nasdaq_calendar_cache").mkdir(exist_ok=True)
    index = pd.read_csv(OUT/"pair_results.csv")
    origins = set(index.loc[index.phase=="test","customer"]) | set(pd.read_csv(OUT/"heldout_evidence.csv").customer)
    prices = pd.read_csv(DATA/"counterparty_test_prices.csv",usecols=["Date","SPY"])
    days = prices.loc[prices.Date.str.startswith("2025") & prices.SPY.notna(),"Date"].str[:10]
    events = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for day,rows in zip(days,pool.map(download,days)):
            for row in rows:
                if row["symbol"] in origins:
                    events.append(dict(customer=row["symbol"],date=day,eps=row.get("eps"),surprise=row.get("surprise"),
                                       fiscal_quarter=row.get("fiscalQuarterEnding"),timing=row.get("time")))
    pd.DataFrame(events).to_csv(DATA/"nasdaq_origin_earnings_2025.csv",index=False)
    print(len(days),"sessions;",len(events),"rows for",len(origins),"eligible origins")


if __name__=="__main__":
    main()
