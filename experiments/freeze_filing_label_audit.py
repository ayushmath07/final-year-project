"""Draw and freeze the two groups for a source-level audit of held-out links."""
import hashlib

import pandas as pd

from experiments.large_network import OUT


def main():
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
    selection = pd.concat([head, other], ignore_index=True)[["sample", *columns]]
    selection.to_csv(OUT / "filing_label_audit_sample.csv", index=False)
    print(selection.to_string(index=False))


if __name__ == "__main__":
    main()
