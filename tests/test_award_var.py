import numpy as np
import pandas as pd

from experiments.award_var import accelerated, windows, labels, DEST
from src.group_var import fit_group_var


def test_direction_weights_and_stationarity():
    rng = np.random.default_rng(123)
    z = rng.normal(size=(160, 7))
    z[2:, 4] -= 1.1*z[:-2, 1]
    w = 1. + 5.*windows(abs(z[:, 1]) >= 1.7)
    _, ref = fit_group_var(z, 2, .06, w)
    norm, residual, _ = accelerated(z, w, tol=1e-8)
    np.testing.assert_allclose(norm, np.linalg.norm(ref, axis=0).T, atol=1e-6)
    assert norm[1, 4] > norm[4, 1] and residual <= 1e-8
    equal, *_ = accelerated(z, np.ones(len(w)))
    constant, *_ = accelerated(z, 6*np.ones(len(w)))
    np.testing.assert_allclose(equal, constant, atol=1e-9)


def test_weights_exclude_today_and_future():
    event = np.array([True, False, False, True, False, False, False, True])
    assert windows(event).tolist() == [True, False, True, True, False, False]


def test_reported_awards_and_constant_calendars():
    truth = labels()
    rows = pd.read_csv(DEST / 'results.csv', keep_default_na=False)
    assert not rows.duplicated(['origin', 'year', 'method', 'budget']).any()
    assert len(rows) == 200
    for (origin, year), group in truth.groupby(['origin', 'year']):
        panel = rows[(rows.origin == origin) & (rows.year == year)]
        assert len(panel) == 20 and panel.candidates.nunique() == 1
        for row in panel.itertuples():
            found = set(row.found.split())
            assert found <= set(group.candidate)
            assert len(found) == row.hits and len(group) == row.labels
    hits = rows.groupby(['method', 'budget']).hits.sum().unstack()
    assert hits.loc['pearson'].tolist() == [7, 12]
    assert hits.loc['mixture'].tolist() == [5, 8]
    assert hits.loc['pooled'].tolist() == hits.loc['uniform'].tolist() == [1, 2]
    assert hits.loc['buyer'].tolist() == [0, 3]
    fits = pd.read_csv(DEST / 'fits.csv')
    assert len(fits) == 32 and fits.residual.max() <= 1e-6
    coverage = pd.read_csv(DEST / 'coverage.csv')
    assert coverage.active.sum() == 1487 and coverage.rows.sum() == 1492
    sweep = pd.read_csv(DEST / 'sweep.csv')
    ap = sweep.pivot(index='seed', columns='extra', values='ap')
    assert ap.shape == (50, 8)
    np.testing.assert_allclose(ap[-1], ap[500], atol=1e-10)
