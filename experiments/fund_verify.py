"""Check price certificates from the published numbers without optimizing again."""
import json
import numpy as np
import pandas as pd
from experiments.fund_rank import OUT, METHODS, panels, digest


def verify():
    meta = json.loads((OUT/"freeze.json").read_text())
    for name, value in meta["files"].items():
        if digest(OUT/name)!=value:
            raise ValueError("Changed file "+name)
    frame = pd.read_csv(OUT/"ranks.csv.gz",float_precision="round_trip")
    if len(frame)!=meta["pairs"] or frame.duplicated(["fund","ticker"]).any():
        raise ValueError("Invalid pair coverage")
    summaries = []
    with np.load(OUT/"proofs.npz",allow_pickle=False) as proof:
        for fund,tickers,x,y,*_ in panels():
            g = frame[frame.fund==fund.fund]
            if g.ticker.tolist()!=tickers:
                raise ValueError("Incorrect order")
            for method in METHODS:
                if not g[method].round(10).rank(method="first",ascending=False).eq(g[method+"_rank"]).all():
                    raise ValueError("Reordered predictions")
            w = g.lad.to_numpy()
            error = np.mean(abs(y-x@w))
            z = proof[fund.fund]
            lower = np.mean(y*z)-max(0.,np.mean(x*z[:,None],axis=0).max())
            if (np.abs(z).max()>1 or w.min()<0 or w.sum()>1+1e-12 or
                    not np.allclose(error,g.loss,atol=1e-8,rtol=0) or abs(error-lower)>1e-7):
                raise ValueError("Base certificate failed")
            active = np.flatnonzero(g.floor.to_numpy()>0)
            witnesses = np.array([proof[fund.fund+"_"+tickers[j]] for j in active])
            if len(active):
                if np.max(abs(witnesses))>1:
                    raise ValueError("Dual vector out of range")
                prices = witnesses@x/len(y)
                mask = np.arange(len(active)),active
                own = prices[mask].copy()
                prices[mask] = 0.
                h = prices.max(axis=1)
                gaps = witnesses@y/len(y)-h-error
                margins = own-h
                rows = g.iloc[active]
                if (not (margins>0).all() or not (gaps>0).all() or
                        not np.allclose(gaps,rows.gap,atol=1e-8,rtol=0) or
                        not np.allclose(margins,rows.margin,atol=1e-8,rtol=0) or
                        not np.allclose(gaps/margins,rows.floor,atol=1e-8,rtol=0) or
                        not (rows.floor<=rows.lad+1e-7).all()):
                    raise ValueError("Separation failed")
            summaries.append(dict(fund=fund.fund,loss=error,duality_error=abs(error-lower),
                                  represented_mass=w.sum(),required_mass=g.floor.sum(),
                                  active=len(active)))
    if len(summaries)!=33 or frame.fund.nunique()!=33:
        raise ValueError("Fund coverage")
    return frame,pd.DataFrame(summaries)


if __name__=="__main__":
    _, summary = verify()
    summary.to_csv(OUT/"certificates.csv",index=False,lineterminator="\n")
    print(len(summary),summary.active.sum(),summary.duality_error.max())
