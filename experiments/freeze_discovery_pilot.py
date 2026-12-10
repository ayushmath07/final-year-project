"""Freeze four daily screens and a uniform control before opening filings."""
from hashlib import sha256

import duckdb
import pandas as pd

from experiments.correlation_review import DEST, direct_scores, ordinal, split_blocks, digest
from experiments.large_network import DATA, OUT

PILOT = DEST.parent / "discovery_pilot"
PANEL_SHA = "b7991ab1bb259d813c3b91152d701d71cfcec36c66bd23136d6f703d66d02241"


def key(value):
    return sha256(("phase-b-discovery-v1|" + value).encode()).hexdigest()


def prior_participants():
    excluded = set("AAPL GM F STLA BA NVDA SIVB".split())
    ledgers = {
        DATA / "edgar_edges.csv": ("customer", "supplier"),
        DATA / "verified_fy2025_links.csv": ("customer", "supplier"),
        DATA / "merger_decisions.csv": ("acquirer", "target"),
        DATA / "recall_supplier_labels.csv": ("supplier",),
        DATA / "plant_disruption_events.csv": ("target", "supplier"),
        DATA / "nvidia_h100_network.csv": ("source", "target"),
        DATA / "uaw_supplier_exposures.csv": ("supplier",),
        DATA / "customer_earnings_2025.csv": ("customer",),
        OUT / "chronological_stability_audit.csv": ("origin", "candidate"),
        OUT / "shock_promoted_audit.csv": ("origin", "candidate"),
    }
    for name in ("boeing_grounding_fleets", "huawei_supplier_exposure",
                 "svb_2023_counterparties", "apple_fy2023_crosswalk", "gm_2022_award_crosswalk"):
        ledgers[DATA / f"{name}.csv"] = ("ticker",)
    ledgers[OUT / "huawei_policy_audit_shortlist.csv"] = ("ticker",)
    for path, cols in ledgers.items():
        excluded.update(pd.read_csv(path)[list(cols)].stack().dropna())
    return excluded


def main():
    path = DEST / "prepared_2025.parquet"
    if digest(path) != PANEL_SHA:
        raise ValueError("Unexpected residual panel")
    panel = duckdb.read_parquet(str(path)).df().set_index("date").sort_index()
    full = panel.loc["2025-07-01":"2025-12-31"]
    a, b = split_blocks(full)
    pool = sorted(panel.columns[(a.count() >= .90*len(a)) & (b.count() >= .90*len(b))
                                & (panel.loc["2024"].count() >= 230)])
    origins = set(pd.read_csv(OUT / "universe.csv").ticker).intersection(pool) - prior_participants()
    enrolled = sorted(origins, key=key)[:12]
    if len(enrolled) != 12:
        raise ValueError("Insufficient eligible origins")
    leads = []
    for origin in enrolled:
        scores = direct_scores(full[pool], origin)
        for method, values in scores.items():
            for candidate, rank in ordinal(values).nsmallest(10).items():
                leads.append((origin, candidate, method, rank))
        controls = sorted(scores.index, key=lambda c: key(f"control|{origin}|{c}"))[:10]
        leads.extend((origin, c, "uniform", i) for i, c in enumerate(controls, 1))
    frame = pd.DataFrame(leads, columns=["origin", "candidate", "method", "rank"])
    pairs = frame[["origin", "candidate"]].drop_duplicates().copy()
    pairs["case_id"] = [key(f"case|{o}|{c}")[:16] for o, c in pairs.itertuples(index=False)]
    assert pairs.case_id.is_unique
    PILOT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"candidate": pool}).to_csv(PILOT / "roster.csv", index=False)
    pd.DataFrame({"origin": sorted(origins, key=key), "enrolled": [True]*12
                  + [False]*(len(origins)-12)}).to_csv(PILOT / "enrollment.csv", index=False)
    pairs.sort_values("case_id").to_csv(PILOT / "blind_queue.csv", index=False)
    frame.to_csv(PILOT / "method_key.csv", index=False)
    print(f"{len(origins)} eligible origins, {len(pool)-1} candidates per origin, "
          f"{len(pairs)} unique reviews, {len(frame)} slots")


if __name__ == "__main__":
    main()
