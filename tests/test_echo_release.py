"""Check the full price-only release offline, without either source download."""
import numpy as np

from experiments.echo_rank import METHODS, YEARS, archive, locked
from experiments.echo_validation import frozen_predictions


def test_frozen_archives_shapes_order_and_tie_membership():
    released = frozen_predictions(locked, METHODS)
    assert tuple(released) == YEARS
    assert [len(ids) for ids, _ in released.values()] == [1819, 3014, 3733, 4537]
    for year, (ids, methods) in released.items():
        with archive(year) as saved:
            for method, order in methods.items():
                scores = saved[method+"_values"]
                assert scores.shape == order.shape and np.isfinite(scores).all()
                assert (np.diff(scores, axis=1) <= 0).all()
                tied = np.unpackbits(saved[method+"_boundary"], axis=1)
                assert tied.shape[0] == len(ids) and not tied[:, len(ids):].any()
                assert not np.diag(tied).any()
                actual = tied[np.arange(len(ids))[:, None], order]
                np.testing.assert_array_equal(actual, scores == scores[:, -1:])
                assert ((scores[:, :-1] != scores[:, 1:]) |
                        (order[:, :-1] < order[:, 1:])).all()
