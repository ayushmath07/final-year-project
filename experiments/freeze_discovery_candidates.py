"""Select an auditable shortlist from existing ranks without inspecting new evidence."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"reports/research/large_network"


def main():
    ranks = pd.read_csv(OUT/"replication_rankings.csv")
    edges = pd.read_csv(ROOT/"data/real/edgar_edges.csv")
    cloud = pd.read_csv(ROOT/"data/real/nvidia_h100_network.csv")
    known = {frozenset(pair) for pair in edges[["supplier","customer"]].itertuples(index=False,name=None)}
    known.update(frozenset(pair) for pair in cloud[["source","target"]].itertuples(index=False,name=None))
    origins = sorted(ranks.customer.unique())[:6]
    rows = []
    for origin in origins:
        ordered = ranks[ranks.customer==origin].sort_values(["rank","supplier"])
        rows.append(next(row for row in ordered.itertuples(index=False)
                         if frozenset([origin,row.supplier]) not in known))
    pd.DataFrame(rows).to_csv(OUT/"discovery_shortlist.csv",index=False)


if __name__=="__main__":
    main()
