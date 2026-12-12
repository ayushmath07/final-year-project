"""Independent audit of the support search using rational bands and maximal cliques."""
from fractions import Fraction
from itertools import combinations

import networkx as nx
import numpy as np
import pandas as pd

from experiments.distinct_rank import OUT, PERIODS, METHODS
from experiments.conversion_decode import frozen
from experiments.conversion_inputs import panel
from experiments.conversion_rank import holdings, cohort
from src.witness import GRID, CAP


def exact_conflict(u, v, excluded):
    mask = (u >= 20) & (v >= 20)
    mask[excluded] = False
    if mask.sum() < 25:
        return False
    ratios = sorted(Fraction(int(a), int(b)) for a,b in zip(u[mask],v[mask]))
    return any(1000*b <= 1001*a for a,b in zip(ratios,ratios[24:]))


def crosscheck(x, y, managers, controls, excluded, scan_tick):
    events = {}
    for a,b,m in zip(map(int,x),map(int,y),map(int,managers)):
        lo = -(-(b-1)*GRID//a)
        hi = min(CAP,(b+1)*GRID//a)
        if lo <= hi:
            events.setdefault(lo,[]).append((True,m))
            events.setdefault(hi+1,[]).append((False,m))
    active = set()
    peak = best = tick = full = 0
    conflicts = {}

    def independent(rows):
        if len(rows) < 2:
            return len(rows)
        graph = nx.Graph()
        graph.add_nodes_from(rows)
        for i,j in combinations(sorted(rows),2):
            if (i,j) not in conflicts:
                conflicts[i,j] = exact_conflict(controls[i],controls[j],excluded)
            if not conflicts[i,j]:
                graph.add_edge(i,j)
        return max(map(len,nx.find_cliques(graph)))

    for t, events_here in sorted(events.items()):
        for add, m in events_here:
            if add:
                active.add(m)
            else:
                active.remove(m)
        peak = max(peak, len(active))
        if len(active) >= 4 and len(active) > best:
            n = independent(active)
            if n >= 4 and n > best:
                best, tick, full = n, t, len(active)
    at_scan = 0
    if peak >= 4 and scan_tick:
        rows = [int(m) for a,b,m in zip(x,y,managers)
                if abs(int(a)*int(scan_tick)-int(b)*GRID) <= GRID]
        at_scan = independent(rows)
    return peak,best,tick,full,at_scan


def audit():
    summaries = []
    for label, dates in PERIODS.items():
        _, frame, cases = frozen(OUT/label,METHODS)
        managers, counts = panel(dates)
        _, universe = cohort(counts)
        ids = universe.append(pd.Index(cases.origin))
        start, end = [holdings(d,managers,ids).tocsr() for d in dates]
        for origin, group in frame.groupby("origin"):
            is_exit = group.kind.iloc[0] == "exit"
            focus = (start if is_exit else end)[:,ids.get_loc(origin)].toarray().ravel()
            keep = np.flatnonzero(focus >= 20)
            focus = focus[keep]
            controls = end[keep,:len(universe)].toarray()
            change = controls-start[keep,:len(universe)].toarray() if is_exit else controls
            for row in group.itertuples():
                j = universe.get_loc(row.candidate)
                active = np.flatnonzero(change[:,j] >= 20)
                x,y = focus[active], change[active,j]
                if not is_exit:
                    x,y = y,x
                checked = crosscheck(x,y,active,controls,j,row.estimated_tick)
                saved = (row.consensus,row.distinct,row.distinct_tick,row.witnesses,row.at_scan)
                if checked != saved:
                    raise ValueError((label,origin,row.candidate,checked,saved))
        summaries.append(dict(period=label,pairs=len(frame),raw_four=int(frame.consensus.ge(4).sum()),
                              distinct_four=int(frame.distinct.ge(4).sum()),disagreements=0))
        print(summaries[-1],flush=True)
    return pd.DataFrame(summaries)


if __name__ == "__main__":
    audit().to_csv(OUT/"crosscheck.csv",index=False,lineterminator="\n")
