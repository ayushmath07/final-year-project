"""Check frozen lists against later public subawards, once per ordered pair and year."""
import hashlib

import numpy as np
import pandas as pd

from experiments.partner_rank import OUT, locked

YEARS = (2017, 2019)
BUDGETS = (50, 100, 250, 500)
KEY = ["buyer", "vendor"]
BASELINE = "pearson"


def _records(frame, year, last_month):
    dates = pd.to_datetime(frame.date, errors="raise")
    if (frame.empty or dates.isna().any() or not dates.dt.year.eq(year).all()
            or set(dates.dt.month) != set(range(1, last_month+1))
            or frame[KEY].isna().any().any() or frame.buyer.eq(frame.vendor).any()
            or not (np.isfinite(frame.amount) & frame.amount.gt(0)).all()):
        raise ValueError("Invalid award dates, parties or amounts")


def _evidence(year, base, future, buyers, vendors):
    _records(base, year, 12)
    _records(future, year+1, 6)
    left, right = set(buyers), set(vendors)
    if (len(buyers) != len(left) or len(vendors) != len(right)
            or left != set(base.buyer) or right != set(base.vendor)):
        raise ValueError("Unexpected activity roster")
    past = pd.MultiIndex.from_frame(base[KEY].drop_duplicates())
    candidates = len(left)*len(right)-len(left & right)-len(past)
    # Sort before merging. Multiple later contracts between the same parties
    # carry one credit and the first documented record is retained for review.
    use = future.buyer.isin(left) & future.vendor.isin(right)
    rows = future[use].copy()
    rows = rows[~pd.MultiIndex.from_frame(rows[KEY]).isin(past)]
    rows = rows.sort_values(["date", "award", "sub", "internal_id"], kind="stable")
    first = rows.drop_duplicates(KEY).set_index(KEY)
    first["occurrences"] = rows.groupby(KEY).size()
    first["url"] = "https://www.usaspending.gov/award/" + first.award
    return past, candidates, first


def _cutoff(g, k):
    """Bounds and expectation under uniformly random ordering inside the cutoff tie."""
    threshold = g.score.iloc[k-1]
    fixed = g.score.gt(threshold)
    tied = g.score.eq(threshold)
    n, slots = int(tied.sum()), k-int(fixed.sum())
    sure, good = int(g.hit[fixed].sum()), int(g.hit[tied].sum())
    return dict(cutoff=threshold, tie_size=n, tie_slots=slots, tie_hits=good,
                tie_min=sure+max(0, slots+good-n), tie_max=sure+min(slots, good),
                tie_mean=sure+slots*good/n)


def _contrast(chosen, reference):
    """Pair lists within year. Rank-by-rank wins are descriptive, not independent trials."""
    ordered = ["year", "rank"]
    a, b = [part.sort_values(ordered) for part in (chosen, reference)]
    if not a[ordered].reset_index(drop=True).equals(b[ordered].reset_index(drop=True)):
        raise ValueError("Unequal review slots")
    common = pd.MultiIndex.from_frame(a[["year", *KEY]]).isin(
        pd.MultiIndex.from_frame(b[["year", *KEY]]))
    ha, hb = a.hit.to_numpy(), b.hit.to_numpy()
    shared_hits = int(ha[common].sum())
    hits, pearson = int(ha.sum()), int(hb.sum())
    confirmed = a[a.hit]
    row = dict(slots=len(a), hits=hits, pearson_hits=pearson,
               ratio=hits/pearson if pearson else np.nan, minus_ten=hits-10*pearson,
               rank_wins=int((ha & ~hb).sum()), rank_losses=int((hb & ~ha).sum()),
               overlap=int(common.sum()), overlap_hits=shared_hits,
               method_only_hits=hits-shared_hits, pearson_only_hits=pearson-shared_hits,
               distinct_hits=len(confirmed.drop_duplicates(KEY)))
    for field in KEY:
        counts = confirmed.groupby(field).size()
        row[field+"s_with_hits"] = len(counts)
        row["max_"+field+"_hits"] = int(counts.max()) if len(counts) else 0
    return row


def score_records(year, base, leaders, buyers, vendors, future):
    past, candidates, evidence = _evidence(year, base, future, buyers, vendors)
    if (leaders.empty or leaders.method.isna().any() or BASELINE not in set(leaders.method)
            or not leaders.year.eq(year).all() or not leaders.candidates.eq(candidates).all()
            or not np.isfinite(leaders.score).all() or leaders.score.lt(0).any()
            or leaders.buyer.eq(leaders.vendor).any()
            or not leaders.buyer.isin(buyers).all() or not leaders.vendor.isin(vendors).all()
            or leaders.duplicated(["method", *KEY]).any()):
        raise ValueError("Invalid locked prediction cohort")
    pairs = pd.MultiIndex.from_frame(leaders[KEY])
    if pairs.isin(past).any():
        raise ValueError("Previously observed pair was ranked")
    ranked = leaders.assign(hit=pairs.isin(evidence.index)).sort_values(["method", "rank"])
    selected = ranked[ranked["rank"] <= max(BUDGETS)]
    fields = ["date", "award", "sub", "internal_id", "pname", "sname", "amount",
              "occurrences", "url"]
    checks = selected.join(evidence[fields], on=KEY, validate="m:1").reset_index(drop=True)
    if not checks.hit.equals(checks.date.notna()):
        raise ValueError("Evidence join disagrees with eligibility")
    # Distinguish the activity-year names of all investigated entities from the
    # two spellings supplied on a later supporting record (pname and sname).
    for field, other, name in (("buyer", "vendor", "pname"), ("vendor", "buyer", "sname")):
        latest = base.sort_values("date", kind="stable").drop_duplicates(field, keep="last")
        checks[field+"_name"] = checks[field].map(latest.set_index(field)[name])
        # Check all activity-year spellings, not just the displayed last name.
        # No candidate is a known pair, so any overlap involves a different ID.
        labels = base[name].fillna("").str.upper().str.split().str.join(" ")
        known = base[KEY].assign(label=labels).loc[labels.ne("")]
        own = known.groupby(field).label.agg(set).to_dict()
        seen = known.groupby(other).label.agg(set).to_dict()
        checks[field+"_name_seen"] = [
            not own.get(i, set()).isdisjoint(seen.get(j, set()))
            for i, j in zip(checks[field], checks[other])]
    checks["alias"] = checks.buyer_name_seen | checks.vendor_name_seen
    reference = checks[checks.method.eq(BASELINE)]
    rows = []
    for method, group in ranked.groupby("method"):
        if (len(group) < max(BUDGETS) or not group.score.is_monotonic_decreasing
                or not np.array_equal(group["rank"], np.arange(1, len(group)+1))
                or group.score.iloc[-1] != group.score.iloc[max(BUDGETS)-1]):
            raise ValueError("Invalid rank, ordering or 500th-place tie for "+method)
        for k in BUDGETS:
            row = dict(year=year, method=method, k=k, candidates=candidates,
                       eligible_hits=len(evidence), future_records=len(future),
                       **_cutoff(group, k), **_contrast(group.iloc[:k], reference.iloc[:k]))
            if not row["tie_min"] <= row["hits"] <= row["tie_max"]:
                raise ValueError("Hit count outside tie bounds")
            rows.append(row)
    return pd.DataFrame(rows), checks


def _read(year, snapshot):
    path = OUT/f"flows_{year+1}_6.csv.gz"
    future = pd.read_csv(path, dtype={s:str for s in [*KEY, "award", "sub", "internal_id"]})
    results, checks = score_records(year, *snapshot, future)
    results["outcome_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    return results, checks


def evaluate(year):
    return _read(year, locked(year))


def pooled(results, checks):
    """Sum per-year slots and targets, reporting repeated hits separately."""
    rows = []
    for (method, k), g in results.groupby(["method", "k"]):
        if g.year.duplicated().any() or set(g.year) != set(results.year):
            raise ValueError("Missing or duplicate cohort")
        top = checks[checks["rank"] <= k]
        counts = _contrast(top[top.method.eq(method)], top[top.method.eq(BASELINE)])
        if counts["hits"] != g.hits.sum() or counts["slots"] != k*len(g):
            raise ValueError("Pooled checks disagree with cohort counts")
        fields = ("candidates", "eligible_hits", "tie_min", "tie_max", "tie_mean")
        rows.append(dict(method=method, k=k, **counts, **{s:g[s].sum() for s in fields},
                         cohort_wins=g.hits.gt(g.pearson_hits).sum(),
                         cohort_losses=g.hits.lt(g.pearson_hits).sum()))
    return pd.DataFrame(rows)


def main():
    # Validate both prediction files before opening either period of outcomes.
    snapshots = {year:locked(year) for year in YEARS}
    tables = [_read(year, snapshot) for year, snapshot in snapshots.items()]
    results, checks = (pd.concat(parts, ignore_index=True) for parts in zip(*tables))
    total = pooled(results, checks)
    results.to_csv(OUT/"results.csv", index=False, lineterminator="\n")
    checks.to_csv(OUT/"checks.csv.gz", index=False, lineterminator="\n",
                  compression={"method":"gzip", "mtime":0})
    total.to_csv(OUT/"pooled.csv", index=False, lineterminator="\n")
    print(results.pivot(index="method", columns=["year", "k"], values="hits").to_string())
    print(total[total.k.eq(100)].to_string(index=False))


if __name__ == "__main__":
    main()
