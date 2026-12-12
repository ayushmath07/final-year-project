"""Replay the frozen stand-alone LAD certificates without fitting or reading holdings.

For each omitted issuer the stored dual proves a lower bound on tracking loss.
It need not attain that restricted optimum. The unrestricted fit has both a
primal and a dual certificate. The joint partition bracket is a separate test
in experiments.partition_rank.replay.
"""
import json

import numpy as np
import pandas as pd

from experiments.partition_controls import panels
from experiments.partition_inputs import FAMILIES, OUT
from experiments.partition_rank import lock_digest


def _vector(proof, key, days):
    if key not in proof:
        raise ValueError("Missing witness "+key)
    z = proof[key]
    if (z.shape != (days,) or z.dtype.kind != "f" or
            not np.isfinite(z).all() or np.max(np.abs(z)) > 1):
        raise ValueError("Invalid dual vector "+key)
    return z


def _check_fund(g, fund, tickers, x, y, proof):
    if (g.ticker.tolist() != tickers or not g.family.eq(fund.family).all()
            or x.shape != (84, len(tickers)) or y.shape != (84,)
            or not np.isfinite(x).all() or not np.isfinite(y).all()):
        raise ValueError("Invalid panel or issuer order for "+fund.fund)
    values = g[["lad", "loss", "floor", "gap", "margin"]].to_numpy()
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Invalid control values for "+fund.fund)

    w = g.lad.to_numpy()
    loss = np.abs(y-x@w).mean()
    z = _vector(proof, fund.fund, len(y))
    lower = y@z/len(y)-max(0., (x.T@z/len(y)).max())
    if (w.sum() > 1+1e-12 or not np.allclose(loss, g.loss, atol=1e-9, rtol=0)
            or not -1e-8 <= loss-lower <= 1e-7):
        raise ValueError("Invalid unrestricted fit for "+fund.fund)

    positive = g.floor.to_numpy() > 0
    active = np.flatnonzero(positive)
    keys = [fund.fund+"_"+tickers[j] for j in active]
    if (g.floor.gt(1).any() or g.floor.gt(g.lad+1e-7).any()
            or (g.loc[~positive, ["gap", "margin"]].to_numpy() != 0).any()):
        raise ValueError("Inconsistent floor or inactive row for "+fund.fund)
    if keys:
        witnesses = np.stack([_vector(proof, key, len(y)) for key in keys])
        prices = witnesses@x/len(y)
        own = np.arange(len(active)), active
        slopes = prices[own].copy()
        # Substituting zero for the target includes the uninvested cash option.
        prices[own] = 0.
        h = prices.max(axis=1)
        gaps = witnesses@y/len(y)-h-loss
        margins = slopes-h
        rows = g.iloc[active]
        if (not (gaps > 1e-7).all() or not (margins > 0).all()
                or (gaps > margins+1e-7).any()
                or not np.allclose(gaps, rows.gap, atol=1e-9, rtol=0)
                or not np.allclose(margins, rows.margin, atol=1e-9, rtol=0)
                or not np.allclose(np.minimum(1., gaps/margins), rows.floor,
                                   atol=1e-9, rtol=0)):
            raise ValueError("Invalid separation witness for "+fund.fund)
    summary = dict(fund=fund.fund, loss=loss, duality_error=abs(loss-lower),
                   represented_mass=w.sum(), required_mass=g.floor.sum(), active=len(keys))
    return summary, [fund.fund, *keys]


def verify():
    """Check every frozen input, every candidate pair and every archived vector."""
    lock = json.loads((OUT/"freeze.json").read_text())
    files = {"inputs.json", "paths.csv.gz", "funds.csv", "issuers.csv",
             "controls.csv.gz", "proofs.npz", "witness.npy", "search.json", "ranks.csv.gz"}
    if set(lock["files"]) != files:
        raise ValueError("Incomplete or unexpected freeze manifest")
    for name, sha in lock["files"].items():
        if lock_digest(OUT/name) != sha:
            raise ValueError("Changed frozen file "+name)
    frame = pd.read_csv(OUT/"controls.csv.gz", float_precision="round_trip")
    expected = {s: family for family, (symbols, _) in FAMILIES.items() for s in symbols.split()}
    if (len(frame) != lock["pairs"] or len(frame) != 22*491
            or frame.duplicated(["fund", "ticker"]).any() or set(frame.fund) != set(expected)
            or not frame.family.eq(frame.fund.map(expected)).all()):
        raise ValueError("Invalid fund or issuer coverage")
    summaries, keys = [], []
    with np.load(OUT/"proofs.npz", allow_pickle=False) as proof:
        for fund, tickers, x, y, _ in panels():
            summary, names = _check_fund(frame[frame.fund == fund.fund],
                                         fund, tickers, x, y, proof)
            summaries.append(summary)
            keys.extend(names)
        if sorted(proof.files) != sorted(keys):
            raise ValueError("Duplicate or unexpected archived witnesses")
    summary = pd.DataFrame(summaries)
    if (sorted(summary.fund) != sorted(expected)
            or summary.active.sum() != frame.floor.gt(0).sum()
            or len(keys) != len(expected)+summary.active.sum()):
        raise ValueError("Incomplete certificate coverage")
    return frame, summary


if __name__ == "__main__":
    controls, report = verify()
    print(len(report), "funds,", len(controls), "pairs,", report.active.sum(),
          "positive floors, maximum duality error", report.duality_error.max(), "bp")
