"""Independent miniature disclosure and ranking fixtures, with no archive access."""
import numpy as np
import pandas as pd
import pytest

from experiments import echo_validation as ev


METHODS = ("echo", "pearson")


def predictions():
    # Every row omits exactly one possible partner. The two lists omit opposites.
    n = ev.DEPTH + 2
    ids = [f"{i:06d}" for i in range(1, n + 1)]
    row = np.arange(n)[:, None]
    step = np.arange(1, ev.DEPTH + 1)
    return ids, {"echo": (row + step) % n, "pearson": (row - step) % n}


def disclosures(records):
    return pd.DataFrame(records, columns=["year", "s_stkcd", "b_stkcd"])


@pytest.mark.parametrize("defect", [
    "self", "duplicate", "negative", "past_end", "float", "short", "missing_method",
    "duplicate_id", "missing_id", "bad_id", "zero_id", "small_universe",
])
def test_validate_checks_last_year_before_disclosure(monkeypatch, defect):
    monkeypatch.setattr(ev, "YEARS", (2001, 2002))
    monkeypatch.setattr(ev, "read_labels", lambda: pytest.fail("Outcome accessed before validation"))

    def locked(year):
        ids, methods = predictions()
        if year == 2001:
            return ids, methods
        p = methods["echo"]
        if defect == "self":
            p[0, 0] = 0
        elif defect == "duplicate":
            p[-1, -1] = p[-1, 0]
        elif defect == "negative":
            p[0, 0] = -1
        elif defect == "past_end":
            p[0, 0] = len(ids)
        elif defect == "float":
            methods["echo"] = p.astype(float)
        elif defect == "short":
            methods["echo"] = p[:, :-1]
        elif defect == "missing_method":
            del methods["echo"]
        elif defect == "duplicate_id":
            ids[0] = ids[-1]
        elif defect == "missing_id":
            ids[0] = None
        elif defect == "bad_id":
            ids[0] = "00123X"
        elif defect == "zero_id":
            ids[0] = "000000"
        elif defect == "small_universe":
            ids = ids[:ev.DEPTH]
        return ids, methods

    with pytest.raises(ValueError, match="2002"):
        ev.validate(locked, METHODS)


@pytest.mark.parametrize("years,methods", [
    ((), METHODS), ((2001, 2001), METHODS), ((2001,), ("echo",)),
    ((2001,), ("echo", "pearson", "echo")),
])
def test_empty_duplicate_or_unmatched_panels(monkeypatch, years, methods):
    monkeypatch.setattr(ev, "YEARS", years)
    with pytest.raises(ValueError):
        ev.frozen_predictions(lambda year: predictions(), methods)


def test_row_accounting_and_ordered_deduplication():
    raw = disclosures([
        (2001, " 000001 ", 2), (2001, 1, "000002.00"), (2001, 2.0, 1),
        (2001, 2, "002"), (2001, 0, 1), (2001, 1.5, 2), (2001, None, 3),
        (2001, 1000000, 2), (2001, 1, 77), (2001, 78, 2), (2001, 78, 77),
    ])
    ids = pd.Index(["000001", "000002", "000003"])
    counts, pairs = ev.eligible_pairs(2001, raw, ids)
    assert list(pairs.itertuples(index=False, name=None)) == [
        ("000001", "000002"), ("000002", "000001")]
    assert counts["source_rows"] == 11
    assert counts["invalid_codes"] == 4
    assert counts["self_rows"] == counts["duplicate_rows"] == 1
    assert counts["supplier_only"] == counts["buyer_only"] == counts["neither"] == 1
    assert counts["possible_directed_pairs"] == 6
    assert counts["eligible_fraction"] == pytest.approx(2 / 5)
    with pytest.raises(ValueError, match="endpoint"):
        ev.edge_ranks(2001, pairs, ids[:1], {}, "supplier_to_buyer")


def test_pooled_counts_budget_reset_rank_censoring_and_direction(monkeypatch):
    monkeypatch.setattr(ev, "YEARS", (2001, 2002, 2003))
    rows = [(2001, 1, j) for j in range(2, 13)]
    rows += [(2001, 1, 2), (2001, 2, 1), (2001, 3, 2),
             (2002, 1, 2), (2002, 2, 1), (2003, 1, 1000), (2004, 4, 5)]
    calls = []

    def locked(year):
        calls.append(year)
        return predictions()

    def labels():
        assert calls == [2001, 2002, 2003]
        return disclosures(rows)

    monkeypatch.setattr(ev, "read_labels", labels)
    coverage, ranks, summary = ev.validate(locked, METHODS)
    assert coverage.eligible_edges.tolist() == [13, 2, 0]
    assert len(ranks) == 30
    assert not ranks.duplicated(["year", "direction", "supplier", "buyer"]).any()
    edge = ranks[(ranks.supplier == "000001") & (ranks.buyer == "000002")]
    assert edge.loc[edge.direction == "supplier_to_buyer", "echo"].tolist() == [1, 1]
    assert edge.loc[edge.direction == "buyer_to_supplier", "echo"].tolist() == [ev.DEPTH + 1] * 2

    table = summary.set_index(["year", "direction", "k", "method"])
    forward = "supplier_to_buyer"
    for _, group in summary.groupby(["year", "direction", "k"]):
        assert group.investigations.nunique() == group.oracle_hits.nunique() == 1
        assert group.hits.le(group.oracle_hits).all()
        assert group.oracle_hits.le(group.investigations).all()
    first = table.loc[("pooled", forward, 1, "echo")]
    assert (first.queries, first.hits, first.distinct_hits) == (5, 2, 1)
    assert (first.pearson_hits, first.oracle_hits) == (3, 5)
    ten = table.loc[("pooled", forward, 10, "echo")]
    # Annual eligible out-degrees [11, 1, 1], [1, 1], [] consume five lists.
    assert (ten.investigations, ten.eligible_edges, ten.distinct_pairs) == (50, 15, 13)
    assert (ten.hits, ten.distinct_hits, ten.queries_with_hit) == (11, 10, 2)
    assert ten.oracle_hits == 14
    assert ten.precision == pytest.approx(11 / 50)
    assert ten.recall == pytest.approx(11 / 15)
    assert ten.ratio == pytest.approx(11 / 3)
    assert ten.ceiling == pytest.approx(14 / 3)
    reverse = table.loc[("pooled", "buyer_to_supplier", 10, "echo")]
    assert (reverse.queries, reverse.oracle_hits, reverse.hits) == (14, 15, 3)
    empty = table.loc[(2003, forward, 10, "echo")]
    assert empty.investigations == empty.hits == empty.oracle_hits == 0
    assert pd.isna(empty.precision) and pd.isna(empty.recall)


def test_no_finite_multiplier_when_baseline_misses(monkeypatch):
    monkeypatch.setattr(ev, "YEARS", (2001,))
    monkeypatch.setattr(ev, "read_labels", lambda: disclosures([(2001, 1, 2)]))
    _, _, results = ev.validate(lambda year: predictions(), METHODS)
    top = results[(results.direction == "supplier_to_buyer") & (results.method == "echo")]
    assert top.hits.eq(1).all() and top.pearson_hits.eq(0).all()
    assert top.ratio.isna().all() and top.ceiling.isna().all()
