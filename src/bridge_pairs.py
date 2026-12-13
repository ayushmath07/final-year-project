"""Count pairs of three-edge witnesses without shared interior vertices."""
from collections import Counter, defaultdict
import numpy as np
from scipy.sparse import csr_matrix


def bridge_counts(history):
    """Return path counts P and size-two matching counts D for a binary ledger.

    Interpret only missing (buyer, vendor) entries as hypotheses. The two
    sides of the graph are roles, so a common ID in opposite roles is allowed
    inside a path. Restricted to at most 1e8 ledger edges for int64 safety.
    """
    graph = csr_matrix(history)
    if min(graph.shape)<1 or graph.nnz>10**8 or not np.isin(graph.data,[0,1]).all():
        raise ValueError("Expected a nonempty binary incidence matrix")
    a = graph.astype(np.int64)
    left, right = a@a.T, a.T@a
    paths = (left@a).toarray()
    twice = paths*(paths+1)
    twice -= (left.power(2)@a).toarray()
    twice -= (a@right.power(2)).toarray()
    if (twice<0).any() or (twice%2).any():
        raise ArithmeticError("Invalid matching count")
    return paths, twice//2


def bridge_scores(history):
    """Only historical binary adjacency enters these scores."""
    graph = csr_matrix(history,dtype=float)
    paths, pairs = bridge_counts(graph)
    degree = np.asarray(graph.sum(1)) @ np.asarray(graph.sum(0))
    exposure = degree**.25
    return dict(bridge=exposure*np.log1p(paths+pairs),
                one_bridge=exposure*np.log1p(paths),
                no_exposure=(paths+pairs).astype(float),
                disjoint=pairs.astype(float))


def projected_counts(edges, buyer_labels, vendor_labels, valid):
    """Enumerate paths on exact IDs first, then count distinct group witnesses.

    Group labels are axis indices. Every ID edge must already be external to
    its own name group. The caller masks observed group pairs and self pairs.
    """
    edges = set(edges)
    incoming, outgoing = defaultdict(set),defaultdict(set)
    for b,u in edges:
        i,j = buyer_labels[b],vendor_labels[u]
        if not (0<=i<valid.shape[0] and 0<=j<valid.shape[1]):
            raise ValueError("Invalid group index")
        incoming[u].add(i)
        outgoing[b].add(j)
    witnesses = defaultdict(set)
    for b,u in edges:
        middle = (buyer_labels[b],vendor_labels[u])
        for i in incoming[u]:
            for j in outgoing[b]:
                if valid[i,j]:
                    witnesses[i,j].add(middle)
    paths = np.zeros(valid.shape,dtype=np.int64)
    paired = np.zeros_like(paths)
    for key, support in witnesses.items():
        n = len(support)
        paths[key] = n
        twice = n*(n-1)
        for axis in (0,1):
            counts = Counter(e[axis] for e in support)
            twice -= sum(x*(x-1) for x in counts.values())
        paired[key] = twice//2
    return paths,paired
