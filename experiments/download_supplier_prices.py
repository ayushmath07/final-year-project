"""Cache public daily chart responses for filing-network endpoints outside the index."""
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/real"


def main():
    edges = pd.read_csv(DATA / "edgar_edges.csv")
    universe = pd.read_csv(ROOT / "reports/research/large_network/universe.csv")
    names = sorted((set(edges.customer) | set(edges.supplier)) - set(universe.ticker))
    dest = DATA / "supplier_charts"
    dest.mkdir(exist_ok=True)
    failures = []
    for name in names:
        path = dest / f"{name}.json"
        if path.exists():
            continue
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{name.replace('.', '-')}"
        try:
            response = requests.get(url,params={"period1":1704067200,"period2":1793491200,"interval":"1d"},
                                    headers={"User-Agent":"Mozilla/5.0"},timeout=15)
            response.raise_for_status()
            chart = response.json()["chart"]["result"][0]
            if not chart.get("timestamp") or not chart["indicators"].get("adjclose"):
                raise ValueError("missing adjusted prices")
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(chart))
            tmp.replace(path)
        except (requests.RequestException,ValueError,KeyError,IndexError,TypeError) as error:
            failures.append((name,str(error)))
            if isinstance(error, requests.HTTPError) and error.response.status_code == 429:
                break
        time.sleep(0.2)
    pd.DataFrame(failures,columns=["ticker","error"]).to_csv(dest/"failures.csv",index=False)
    print(len(list(dest.glob("*.json"))),"cached charts for",len(names),"requested tickers")


if __name__ == "__main__":
    main()
