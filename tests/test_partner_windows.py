from experiments.check_partner_windows import audit


def test_ranked_windows():
    result = audit()
    assert len(result) == 29
    assert all(len(counts) == 4 and counts == sorted(counts) for counts in result.values())
