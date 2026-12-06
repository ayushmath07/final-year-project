"""Draw and freeze the two groups for a source-level audit of held-out links."""
import argparse
import hashlib

import pandas as pd

from experiments.large_network import DATA, OUT


def selection():
    evidence = pd.read_csv(OUT / "heldout_evidence.csv")
    columns = ["customer", "supplier", "rank", "reported_by", "fiscal_year", "share", "basis", "filing_url"]
    evidence = evidence[columns].sort_values(["rank", "customer", "supplier"])
    if len(evidence) != 79 or evidence.duplicated(["customer", "supplier"]).any():
        raise ValueError("the expected archive has 79 distinct customer–supplier pairs")
    head = evidence.head(8).assign(sample="top_eight")
    remaining = evidence.iloc[8:].copy()
    remaining["pair_hash"] = [
        hashlib.sha256(f"{customer}|{supplier}".encode("ascii")).hexdigest()
        for customer, supplier in remaining[["customer", "supplier"]].itertuples(index=False, name=None)
    ]
    other = remaining.sort_values("pair_hash").head(8).assign(sample="hash_sample")
    return pd.concat([head, other], ignore_index=True)[["sample", *columns]]


def summarize(sample):
    keys = ["customer", "supplier"]
    audit = pd.read_csv(DATA / "verified_fy2025_links.csv")
    merged = sample.merge(audit, on=[*keys, "fiscal_year"], validate="one_to_one", how="outer", indicator=True)
    if not merged["_merge"].eq("both").all() or not merged.filing_url.eq(merged.source).all():
        raise ValueError("verified audit differs from the frozen filing sample")
    pairs = pd.read_csv(OUT / "supplier_replication.csv")
    wins = pairs.loc[pairs.phase.eq("test")].pivot(index=keys, columns="method", values="win")
    methods = ["blend_0.1", "correlation"]
    merged = merged.join(wins[methods], on=keys)
    if merged[methods].isna().any().any():
        raise ValueError("missing archived comparisons")

    verified = merged[merged.status.isin(["confirmed", "confirmed_corrected"])]
    directional = verified[verified.relationship_type.ne("licensing_collaboration")]
    output = []
    for label, group in (
        ("all_verified", verified),
        ("verified_top_eight", verified[verified["sample"].eq("top_eight")]),
        ("verified_hash_sample", verified[verified["sample"].eq("hash_sample")]),
        ("verified_directional", directional),
        ("verified_directional_hash_sample", directional[directional["sample"].eq("hash_sample")]),
    ):
        scores = group.groupby("customer")[methods].mean().mean()
        output.append(dict(group=label, links=len(group), customers=group.customer.nunique(),
                           top_ten_links=int(group["rank"].le(10).sum()), blend_win=scores["blend_0.1"],
                           correlation_win=scores["correlation"]))
    stats = pd.DataFrame(output)
    stats.to_csv(OUT / "filing_label_audit_summary.csv", index=False)
    print(stats.to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summarize", action="store_true", help="summarize the manually verified rows")
    args = parser.parse_args()
    sample = selection()
    if args.summarize:
        frozen = pd.read_csv(OUT / "filing_label_audit_sample.csv")
        if not sample.equals(frozen):
            raise ValueError("the archived sample no longer reproduces the frozen rows")
        summarize(frozen)
    else:
        sample.to_csv(OUT / "filing_label_audit_sample.csv", index=False)
        print(sample.to_string(index=False))


if __name__ == "__main__":
    main()
