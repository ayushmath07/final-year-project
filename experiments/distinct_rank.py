"""Freeze conflict-filtered and original rankings on the same anonymous pairs."""
import numpy as np

from experiments.distinct_inputs import OUT, PERIODS
from experiments.witness_rank import METHODS as BASE, rank_period
from src.distinct import robust_scan, shared_pattern

METHODS = ("distinct", *BASE)


def refine(ranks, ids, universe, before, after):
    """Pairs that never reach four raw hits cannot reach four independent hits."""
    grid = after[:,:len(universe)].tocsr()
    ranks[["distinct","distinct_tick","witnesses","at_scan"]] = 0
    subset = ranks[ranks.consensus>=4]
    print("Checking independence on",len(subset),"possible pairs",flush=True)
    for origin, group in subset.groupby("origin"):
        is_exit = group.kind.iloc[0]=="exit"
        x0 = (before if is_exit else after)[:,ids.get_loc(origin)].toarray().ravel()
        selected = np.flatnonzero(x0>=20)
        controls = grid[selected].toarray()
        for row in group.itertuples():
            j = ids.get_loc(row.candidate)
            delta = controls[:,j]
            if is_exit:
                delta = delta-before[:,j].toarray().ravel()[selected]
            use = np.flatnonzero(delta>=20)
            x,y = x0[selected[use]],delta[use]
            if not is_exit:
                x,y = y,x
            result = robust_scan(x,y,use,lambda a,b:shared_pattern(controls[a],controls[b],j),
                                 scan_tick=row.estimated_tick)
            if result.distinct>row.consensus or result.at_scan>row.supporting:
                raise ValueError("Filtered count exceeds raw count")
            ranks.loc[row.Index,["distinct","distinct_tick","witnesses","at_scan"]] = list(result)


if __name__=="__main__":
    for label,dates in PERIODS.items():
        rank_period(label,dates,out=OUT,methods=METHODS,refine=refine)
