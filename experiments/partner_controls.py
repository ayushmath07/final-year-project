"""Historical graph controls for candidate pairs absent from the input year."""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix


def _binary(counts):
    graph = counts.copy()
    graph.data.fill(1.)
    return graph


def _opportunities(base, vendor, graph):
    """Each known supplier splits one vote among its peers per prime award.

    Award IDs are scoped to their reporting buyer. Repeated records of the same
    supplier on an award count once. No vote comes from a missing award ID or a
    singleton award. The caller excludes pairs already in the historical graph.
    """
    known = (base.award.notna() & base.award.ne("")).to_numpy(dtype=bool)
    if not known.any():
        return np.zeros(graph.shape)
    records = base.loc[known, ["buyer", "award"]]
    group, names = pd.factorize(pd.MultiIndex.from_frame(records), sort=False)
    membership = _binary(csr_matrix(
        (np.ones(len(group)), (group, vendor[known])),
        shape=(len(names), graph.shape[1]),
    ))
    peers = np.diff(membership.indptr) - 1
    weights = np.divide(1., peers, out=np.zeros(len(peers)), where=peers > 0)
    shared = graph @ membership.T
    return (shared.multiply(weights[None, :]) @ membership).toarray()


def controls(base, buyers, vendors, x, y):
    """Yield (name, score) in the supplied axis order, before caller exclusions.

    Only the historical rows supply features. The two daily panels fix the
    expected dimensions. For an eligible pair (b, v), a three-step path goes
    through a supplier u of b and another buyer i of u who also contracted v.
    """
    shape = (len(buyers), len(vendors))
    if x.ndim != 2 or y.ndim != 2 or (len(x), len(y)) != shape or x.shape[1] != y.shape[1]:
        raise ValueError("Axes must agree with the daily panels")
    b = pd.Index(buyers).get_indexer(base.buyer)
    v = pd.Index(vendors).get_indexer(base.vendor)
    if (b < 0).any() or (v < 0).any() or base.buyer.eq(base.vendor).any():
        raise ValueError("Expected historical nonself pairs on the supplied axes")

    counts = csr_matrix((np.ones(len(base)), (b, v)), shape=shape)
    graph = _binary(counts)
    db = np.diff(graph.indptr).astype(float)
    dv = np.bincount(graph.indices, minlength=shape[1]).astype(float)
    yield "degree", db[:, None] * dv[None, :]

    overlap = graph @ graph.T
    yield "paths", (overlap @ graph).toarray()

    # Give each path weight 1 / (degree of u times degree of i).
    through_vendor = graph.multiply(1. / np.maximum(dv, 1)[None, :]) @ graph.T
    through_buyer = graph.multiply(1. / np.maximum(db, 1)[:, None])
    yield "resource", (through_vendor @ through_buyer).toarray()

    # Sum buyer-neighbor similarities for all previous buyers of the candidate.
    similarity = overlap.tocoo()
    union = db[similarity.row] + db[similarity.col] - similarity.data
    similarity.data /= union
    yield "jaccard", (similarity @ graph).toarray()
    yield "count_paths", ((counts @ counts.T) @ counts).toarray()
    yield "award_paths", _opportunities(base, v, graph)
