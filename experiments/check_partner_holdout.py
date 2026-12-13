"""Recount the coded first- and second-half tables without access to ranker internals."""
import csv
import gzip
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "reports/research/partner_holdout"


def read(name, year):
    with gzip.open(DATA / f"{name}_{year}.csv.gz", "rt", newline="") as stream:
        return list(csv.DictReader(stream))


def recount(year):
    def pair(row):
        return row["buyer"], row["vendor"]

    past = set(map(pair, read("first", year)))
    future = set(map(pair, read("second", year)))
    buyers, vendors = map(set, zip(*past))
    eligible = {(i, j) for i, j in future - past if i in buyers and j in vendors and i != j}
    size = len(buyers)*len(vendors) - len(buyers & vendors) - len(past)
    orders = {}
    for row in read("rankings", year):
        i, j = pair(row)
        assert i in buyers and j in vendors and i != j and (i, j) not in past
        order = orders.setdefault(row["method"], [])
        assert int(row["rank"]) == len(order) + 1
        order.append((i, j))
    assert all(len(order) == len(set(order)) == 1000 for order in orders.values())
    with (DATA / "budgets.csv").open(newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if int(r["year"]) == year]
    assert len(rows) == 5*len(orders)
    assert {(r["method"], int(r["k"])) for r in rows} == {
        (m, k) for m in orders for k in (50, 100, 250, 500, 1000)
    }
    for row in rows:
        assert int(row["candidates"]) == size
        assert int(row["positives"]) == len(eligible)
        observed = len(eligible.intersection(orders[row["method"]][:int(row["k"])]))
        assert observed == int(row["hits"])
        assert int(row["low"]) <= observed <= int(row["high"])
    return len(rows)


if __name__ == "__main__":
    print("Verified budget rows", sum(recount(y) for y in (2020, 2022)))
