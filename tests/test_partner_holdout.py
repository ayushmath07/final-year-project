from experiments.check_partner_holdout import recount


def test_equal_budget_holdouts():
    for year in (2020, 2022):
        assert recount(year) == 85
