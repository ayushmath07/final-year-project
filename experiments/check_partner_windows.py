"""Audit fixed-budget results and perform the longer exclusion check on public coded files."""
from pathlib import Path
import csv
import gzip

ROOT = Path(__file__).resolve().parents[1] / "reports/research/partner_windows"
KEY = ("buyer", "vendor")


def read(name):
    with gzip.open(ROOT / (name + ".csv.gz"), "rt", newline="") as stream:
        yield from csv.DictReader(stream)


def pair(row):
    return tuple(row[k] for k in KEY)


def audit():
    history = list(read("history"))
    assert {int(r["age"]) for r in history} == set(range(6))
    buyers, vendors = map(set, zip(*(pair(r) for r in history if r["age"] == "0")))
    def allowed(p):
        i, j = p
        return i != j and i in buyers and j in vendors
    before = {p for p in map(pair, history) if allowed(p)}
    past = {p for p in map(pair, read("older")) if allowed(p)} - before
    hits = {p for p in map(pair, read("quarter")) if allowed(p)} - before
    size = len(buyers)*len(vendors) - len(buyers & vendors) - len(before)
    order = {}
    for row in read("orders"):
        p = pair(row)
        assert allowed(p) and p not in before
        sequence = order.setdefault(row["method"], [])
        assert int(row["rank"]) == len(sequence)+1
        sequence.append(p)
    assert all(len(z) == len(set(z)) == 2000 for z in order.values())
    with (ROOT / "results.csv").open() as stream:
        checks = list(csv.DictReader(stream))
    assert len(checks) == len(order)*5
    assert {(r["method"], int(r["k"])) for r in checks} == {
        (m, k) for m in order for k in (100, 250, 500, 1000, 2000)}
    for row in checks:
        selected = set(order[row["method"]][:int(row["k"])])
        found = hits & selected
        assert (size,len(hits)) == (int(row["pairs"]),int(row["positives"]))
        assert len(found) == int(row["hits"])
        assert len(found & past) == int(row["old_hits"])
        assert len(selected & past) == int(row["old_slots"])
        assert int(row["lo"]) <= len(found) <= int(row["hi"])
        for key, field in enumerate(("buyers","vendors")):
            assert len({p[key] for p in found}) == int(row[field])
    with (ROOT / "confirmations.csv").open() as stream:
        confirmed = list(csv.DictReader(stream))
    assert [int(r["rank"]) for r in confirmed] == [
        i for i,p in enumerate(order["turnover"][:250],1) if p in hits]
    assert all(r["date"][:7] in ("2026-07","2026-08","2026-09") for r in confirmed)
    print("Verified",len(checks),"rows,",len(buyers),"buyers,",len(vendors),"vendors")
    print("Older pairs",len(past),"including",len(hits & past),"hits")
    refilled = {}
    for method, sequence in order.items():
        clean = [p for p in sequence if p not in past]
        assert len(clean) >= 1000
        refilled[method] = [len(hits.intersection(clean[:k])) for k in (100,250,500,1000)]
    return refilled


if __name__ == "__main__":
    for m,z in sorted(audit().items()):
        print(m,*z)
