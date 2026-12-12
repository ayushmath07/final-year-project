"""Learn price dependence and cross-employer transfer before opening later Schedule A records."""
import hashlib
import json
from zipfile import ZipFile

import duckdb
import numpy as np
import pandas as pd

from experiments.correlation_review import digest
from experiments.large_network import DATA
from experiments.plan_inputs import CACHE, OUT
from src.link_screen import price_residuals

PRICE = ["code", "pearson"]
AUX = ["peers", "frequency", "repeat"]
TICKERS = pd.read_csv(OUT / "carriers.csv", dtype=str).provider.tolist()


def roster():
    filings = duckdb.read_parquet(str(CACHE / "2023q*.parquet")).df()
    filings = filings.loc[filings.form.isin(["10-K", "10-Q"]) & filings.filed.le("20231231")].copy()
    filings["ein"] = filings.ein.str.zfill(9)
    filings["CIK"] = filings.cik.astype(int)
    filings = filings[filings.ein.str.fullmatch("[0-9]{9}", na=False) & filings.ein.ne("000000000")]
    consistent = filings.groupby("CIK").ein.transform("nunique").eq(1)
    current = filings[consistent].sort_values(["filed", "adsh"]).drop_duplicates("CIK", keep="last")
    index = pd.read_csv(CACHE / "roster.csv").sort_values("Symbol").drop_duplicates("CIK")
    merged = index.merge(current, on="CIK", validate="one_to_one")
    merged["ticker"] = merged.Symbol.str.replace(".", "-", regex=False)
    merged["fold"] = [int(hashlib.sha256(str(i).encode()).hexdigest(), 16) % 5 for i in merged.CIK]
    merged = merged[~merged.ein.duplicated(keep=False)].set_index("ticker")
    return merged[["CIK", "name", "ein", "adsh", "filed", "fold"]].sort_index()


def prices(index):
    tickers = sorted(set(index.index) | {"SPY"})
    rows = duckdb.sql("""
        SELECT date,ticker,adj_close FROM read_parquet(?)
        WHERE date BETWEEN '2021-12-20' AND '2023-12-31' AND source <> 'carried-patch'
        AND ticker IN (SELECT unnest(?))
    """, params=[str(DATA / "prices.parquet"), tickers]).df()
    frame = rows.pivot(index="date", columns="ticker", values="adj_close").sort_index()
    frame = frame.loc[frame.SPY.notna()]
    z = price_residuals(frame, "SPY", "2023-01-01", "2023-12-31",
                        include_calibration=True).clip(-8, 8)
    train, test = z.loc["2022"], z.loc["2023"]
    keep = ((train.count() >= 230) & (test.count() >= .95 * len(test)) & (test.std() > 0))
    return train.loc[:, keep], test.loc[:, keep]


def contracts(year, issuers):
    fields = ["SCH_A_EIN", "ACK_ID", "FORM_ID", "INS_CARRIER_NAME", "INS_CARRIER_EIN",
              "INS_CARRIER_NAIC_CODE", "SCH_A_PLAN_YEAR_BEGIN_DATE", "SCH_A_PLAN_YEAR_END_DATE",
              "INS_POLICY_FROM_DATE", "INS_POLICY_TO_DATE"]
    with ZipFile(CACHE / f"plans_{year}.zip") as archive:
        name, = [n for n in archive.namelist() if n.lower().endswith(".csv")]
        with archive.open(name) as stream:
            raw = pd.read_csv(stream, usecols=fields, dtype=str, encoding="latin1")
    start, end = f"{year}-01-01", f"{year}-12-31"
    for field in ["INS_POLICY_FROM_DATE", "INS_POLICY_TO_DATE"]:
        raw[field] = pd.to_datetime(raw[field], format="%Y-%m-%d", errors="coerce")
    accepted = pd.to_datetime(raw.ACK_ID.str[:8], format="%Y%m%d", errors="coerce")
    ok = (raw.SCH_A_PLAN_YEAR_BEGIN_DATE.eq(start) & raw.SCH_A_PLAN_YEAR_END_DATE.eq(end)
          & raw.INS_POLICY_FROM_DATE.le(end) & raw.INS_POLICY_TO_DATE.ge(start)
          & raw.INS_POLICY_FROM_DATE.le(raw.INS_POLICY_TO_DATE)
          & accepted.between(start, f"{year+1}-12-31"))
    pool = raw.loc[ok].merge(issuers.reset_index()[["ticker", "ein"]], left_on="SCH_A_EIN",
                             right_on="ein", validate="many_to_one")
    pool = pool[~pool.ticker.isin(TICKERS)]
    carriers = pd.read_csv(OUT / "carriers.csv", dtype=str)
    identified = pool.merge(carriers, left_on=["INS_CARRIER_EIN", "INS_CARRIER_NAIC_CODE"],
                            right_on=["carrier_ein", "naic"], validate="many_to_one")
    valid = np.zeros(len(identified), dtype=bool)
    for row in carriers.itertuples():
        valid |= (identified.provider.eq(row.provider)
                  & identified.INS_CARRIER_NAME.str.upper().str.contains(row.name_pattern, na=False))
    detail = identified.loc[valid, ["ticker", "provider", "ACK_ID", "FORM_ID", "INS_CARRIER_NAME",
                                    "INS_POLICY_FROM_DATE", "INS_POLICY_TO_DATE"]]
    stats = dict(raw_rows=len(raw), calendar_overlap=int(ok.sum()), eligible_sponsor_rows=len(pool),
                 eligible_sponsors=pool.ticker.nunique(), identifier_matches=len(identified),
                 accepted_rows=len(detail), edges=len(detail.drop_duplicates(["ticker", "provider"])))
    detail.sort_values(["ticker", "provider", "ACK_ID", "FORM_ID"]).to_csv(
        OUT / f"records_{year}.csv.gz", index=False, lineterminator="\n",
        compression={"method": "gzip", "mtime": 0})
    (OUT / f"coverage_{year}.json").write_text(json.dumps(stats, indent=2)+"\n")
    return detail[["ticker", "provider"]].drop_duplicates()


def encode(prior, sample):
    cuts = np.nanquantile(prior, [.15, .5, .85], axis=0)
    return np.where(np.isfinite(sample), (sample[None, :, :] > cuts[:, None, :]).sum(0), -1)


def counts(code):
    # Each cell is an ordered pair of stock states on the same session.
    t, n = code.shape
    states = (code[:, :, None] == np.arange(4)).astype(float).reshape(t, -1)
    return (states.T @ states).reshape(n, 4, n, 4).transpose(0, 2, 1, 3)


def log_gain(train, check):
    # Smoothed joint table compared with the product of its own fitted margins.
    joint = (train + 2) / (train.sum(axis=(-1, -2), keepdims=True) + 32)
    independent = joint.sum(-1, keepdims=True) * joint.sum(-2, keepdims=True)
    return (check * np.log(joint / independent)).sum(axis=(-1, -2))


def evidence(code):
    left, right = [counts(z) for z in np.array_split(code, 2)]
    return (log_gain(left, right) + log_gain(right, left)) / (left + right).sum(axis=(-1, -2))


def transfer(score, folds, labels, neighbors=25):
    """Held-out sponsor profiles use prior labels only from the other four folds."""
    peers, freq = [], []
    for i, fold in enumerate(folds):
        outside = np.flatnonzero(folds != fold)
        if len(outside) < neighbors:
            raise ValueError("Too few disjoint sponsors")
        selected = outside[np.argsort(-score[i, outside], kind="stable")[:neighbors]]
        base = (labels[outside].sum(0) + 1) / (len(outside) + 2)
        peers.append((labels[selected].sum(0) + 10 * base) / (neighbors + 10))
        freq.append(base)
    return np.array(peers), np.array(freq)


def selections(scores, candidates, origins, method, pool, k):
    output = []
    for i, sponsor in enumerate(origins):
        order = np.argsort(-scores[i], kind="stable")
        top = [j for j in order if candidates[j] != sponsor][:k]
        output.extend((pool, method, sponsor, candidates[j], rank, scores[i, j])
                      for rank, j in enumerate(top, 1))
    return output


def run():
    issuers = roster()
    prior, sample = prices(issuers)
    names = list(sample.columns)
    if not set(TICKERS).issubset(names):
        raise ValueError("Incomplete carrier roster")
    issuers = issuers.loc[names]
    issuers.to_csv(OUT / "issuers.csv", lineterminator="\n")
    origin = [x for x in names if x not in TICKERS]
    ids = [names.index(x) for x in origin]
    cols = [names.index(x) for x in TICKERS]
    historical = contracts(2022, issuers)
    labels = pd.crosstab(historical.ticker, historical.provider).reindex(
        index=origin, columns=TICKERS, fill_value=0).to_numpy()
    code = evidence(encode(prior.to_numpy(), sample.to_numpy()))
    methods = dict(code=code, pearson=sample.corr().abs().to_numpy())
    selected = []
    for method, scores in methods.items():
        selected.extend(selections(scores[ids], names, origin, method, "market", 10))
        selected.extend(selections(scores[np.ix_(ids, cols)], TICKERS, origin, method, "carrier", 7))
    neighbors, base = transfer(code[np.ix_(ids, ids)], issuers.loc[origin, "fold"].to_numpy(), labels)
    for method, scores in zip(AUX, (neighbors, base, labels + base)):
        selected.extend(selections(scores, TICKERS, origin, method, "carrier", 7))
    result = pd.DataFrame(selected, columns="pool method ticker provider rank score".split())
    path = OUT / "ranks.csv.gz"
    result.to_csv(path, index=False, lineterminator="\n",
                  compression={"method": "gzip", "mtime": 0})
    meta = dict(issuers=len(names), sponsors=len(origin), carriers=TICKERS,
                sessions=len(sample), previous=int(labels.sum()), prices=digest(DATA / "prices.parquet"),
                rankings=digest(path))
    (OUT / "freeze.json").write_text(json.dumps(meta, indent=2)+"\n")
    print(meta)


if __name__ == "__main__":
    run()
