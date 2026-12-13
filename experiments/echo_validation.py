"""Evaluate frozen per-firm predictions against dated supplier -> buyer records.

Each query is a firm-year with at least one disclosed counterpart in that
year's price universe. All other firms in that universe remain candidates.
The pooled oracle resets the investigation budget every year. Distinct hits
count an ordered commercial pair once if it was found in any eligible year.
"""
import argparse
from hashlib import sha256
from io import BytesIO

import numpy as np
import pandas as pd

from experiments.echo_inputs import CACHE, OUT, YEARS


LABEL_SHA256 = "e8107e09c89c77d05eb9821ebb34e184754c32f7b61ef2aafdb223896a61abd5"
EXTRACT_SHA256 = "801fb130252e894191f94ac80288ae14cd113939fde83c083285032bf1834c8b"
BUDGETS = (1, 5, 10, 25, 50)
PRIMARY_K = 10
DEPTH = max(BUDGETS)
DIRECTIONS = {
    "supplier_to_buyer": ("supplier", "buyer"),
    "buyer_to_supplier": ("buyer", "supplier"),
}


def frozen_predictions(locked, methods):
    """Require complete, valid rankings across *all* years before reading labels."""
    if "pearson" not in methods or len(set(methods)) != len(methods):
        raise ValueError("Expected distinct methods including pearson")
    frozen = {}
    for year in YEARS:
        tickers, predictions = locked(year)
        ids = pd.Index(tickers)
        n = len(ids)
        if (n <= DEPTH or not ids.is_unique or ids.hasnans or ids.inferred_type != "string"
                or "000000" in ids
                or not ids.str.fullmatch(r"[0-9]{6}", na=False).all()):
            raise ValueError(f"Invalid candidate universe for {year}")
        if int(year) in frozen or set(predictions) != set(methods):
            raise ValueError(f"Repeated year or unexpected method set for {year}")
        for method, p in predictions.items():
            if (not isinstance(p, np.ndarray) or p.shape != (n, DEPTH) or p.dtype.kind not in "iu"
                    or p.min() < 0 or p.max() >= n
                    or (p == np.arange(n)[:, None]).any()
                    or (np.diff(np.sort(p, axis=1), axis=1) == 0).any()):
                raise ValueError(f"Invalid ranking for {year} {method}")
        frozen[int(year)] = ids, predictions
    if not frozen:
        raise ValueError("No frozen years")
    return frozen


def read_labels():
    data = (CACHE / "baseline.dta").read_bytes()
    if sha256(data).hexdigest() != LABEL_SHA256:
        raise ValueError("Unexpected baseline.dta digest")
    frame = pd.read_stata(BytesIO(data), columns=["year", "s_stkcd", "b_stkcd"],
                          convert_categoricals=False)
    years = pd.to_numeric(frame["year"], errors="raise")
    if not years.between(1000, 9999).all() or not (years % 1 == 0).all():
        raise ValueError("Missing or malformed disclosure year")
    frame["year"] = years.astype(int)
    return frame


def stock_codes(values):
    """Accept zero-padded text or integer-valued numeric codes, never round."""
    text = values.astype("string").str.strip()
    digits = text.str.extract(r"^0*([0-9]{1,6})(?:\.0+)?$", expand=False)
    return digits.str.zfill(6).replace("000000", pd.NA)


def eligible_pairs(year, raw, ids):
    """Account for every source row before conditioning on price coverage."""
    pairs = pd.DataFrame({"supplier": stock_codes(raw.s_stkcd),
                          "buyer": stock_codes(raw.b_stkcd)})
    valid = pairs.dropna()
    external = valid[valid.supplier != valid.buyer]
    edges = external.drop_duplicates().sort_values(["supplier", "buyer"])
    s, b = edges.supplier.isin(ids), edges.buyer.isin(ids)
    eligible = edges[s & b].reset_index(drop=True)
    coverage = dict(
        year=year, firms=len(ids), candidates_per_query=len(ids)-1,
        possible_directed_pairs=len(ids)*(len(ids)-1), source_rows=len(raw),
        invalid_codes=len(raw)-len(valid), self_rows=len(valid)-len(external),
        duplicate_rows=len(external)-len(edges), distinct_pairs=len(edges),
        suppliers=edges.supplier.nunique(), buyers=edges.buyer.nunique(),
        covered_suppliers=edges.loc[s, "supplier"].nunique(),
        covered_buyers=edges.loc[b, "buyer"].nunique(),
        supplier_only=(s & ~b).sum(), buyer_only=(b & ~s).sum(),
        neither=(~s & ~b).sum(), eligible_edges=len(eligible),
        eligible_suppliers=eligible.supplier.nunique(), eligible_buyers=eligible.buyer.nunique(),
        eligible_fraction=len(eligible)/len(edges) if len(edges) else np.nan,
    )
    return coverage, eligible


def edge_ranks(year, pairs, ids, predictions, direction):
    """Look up both directions in the same frozen lists. 51 means rank > 50."""
    origin, target = DIRECTIONS[direction]
    source = ids.get_indexer(pairs[origin])
    destination = ids.get_indexer(pairs[target])
    if (source < 0).any() or (destination < 0).any():
        raise ValueError("Ineligible endpoint")
    rows = pairs.assign(year=year, direction=direction,
                        origin=pairs[origin], target=pairs[target])
    for method in predictions:
        found = predictions[method][source] == destination[:, None]
        rows[method] = np.where(found.any(axis=1), found.argmax(axis=1)+1, DEPTH+1)
    return rows


def summarize(rows, year, direction, methods):
    counts = rows.groupby(["year", "origin"]).size()
    distinct = len(rows.drop_duplicates(["supplier", "buyer"]))
    for k in BUDGETS:
        investigations = k * len(counts)
        oracle = int(counts.clip(upper=k).sum())
        pearson = int(rows.pearson.le(k).sum())
        for method in methods:
            found = rows[rows[method].le(k)]
            hits = len(found)
            yield dict(
                year=year, direction=direction, k=k, method=method,
                queries=len(counts), investigations=investigations,
                eligible_edges=len(rows), hits=hits,
                queries_with_hit=len(found.drop_duplicates(["year", "origin"])),
                distinct_pairs=distinct,
                distinct_hits=len(found.drop_duplicates(["supplier", "buyer"])),
                oracle_hits=oracle, pearson_hits=pearson,
                ratio=hits/pearson if pearson else np.nan,
                ceiling=oracle/pearson if pearson else np.nan,
                precision=hits/investigations if investigations else np.nan,
                recall=hits/len(rows) if len(rows) else np.nan,
            )


def published_labels():
    data = (OUT / "disclosures.csv").read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != EXTRACT_SHA256:
        raise ValueError("Published disclosure extract differs from the original study years")
    return pd.read_csv(BytesIO(data), dtype={"s_stkcd": str, "b_stkcd": str})


def extracted_labels(frame):
    result = frame.loc[frame.year.isin(YEARS), ["year", "s_stkcd", "b_stkcd"]].copy()
    for col in ("s_stkcd", "b_stkcd"):
        result[col] = stock_codes(result[col])
    return result.sort_values(["year", "s_stkcd", "b_stkcd"]).reset_index(drop=True)


def validate(locked, methods, *, published=False):
    frozen = frozen_predictions(locked, methods)
    labels = published_labels() if published else read_labels()
    coverage, ranks, results = [], [], []
    for year, (ids, predictions) in frozen.items():
        record, pairs = eligible_pairs(year, labels[labels.year == year], ids)
        coverage.append(record)
        for direction in DIRECTIONS:
            rows = edge_ranks(year, pairs, ids, predictions, direction)
            ranks.append(rows)
            results.extend(summarize(rows, year, direction, methods))
    ranks = pd.concat(ranks, ignore_index=True)
    for direction in DIRECTIONS:
        results.extend(summarize(ranks[ranks.direction == direction], "pooled", direction, methods))
    return pd.DataFrame(coverage), ranks, pd.DataFrame(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published", action="store_true", help="Use the verified three-column extract")
    args = parser.parse_args()
    if not (OUT / "freeze.json").is_file():
        raise SystemExit("Evaluation requires a published prediction lock for every year.")
    from experiments.echo_rank import METHODS, locked
    coverage, ranks, results = validate(locked, METHODS, published=args.published)
    if not args.published:
        pd.testing.assert_frame_equal(extracted_labels(read_labels()), published_labels(), check_dtype=False)
    for name, frame in (("coverage", coverage), ("edge_ranks", ranks), ("results", results)):
        frame.to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n")
    print(coverage.to_string(index=False))
    print(results[(results.k == PRIMARY_K) & (results.year == "pooled")].to_string(index=False))
