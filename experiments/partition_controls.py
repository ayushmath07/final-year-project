"""Locked standalone controls using the same windows and issuer universe."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from experiments.partition_inputs import OUT, SECTORS
from experiments.settlement_rank import absolute
from src.fund_recovery import floors, least_squares


def inputs():
    paths = pd.read_csv(OUT/"paths.csv.gz",index_col="date",float_precision="round_trip")
    funds = pd.read_csv(OUT/"funds.csv")
    roster = pd.read_csv(OUT/"issuers.csv")
    covered = roster[roster.eligible].groupby("ticker").agg(
        sector=("sector","first"), size=("weight_pct","sum"))
    if (not paths.index.is_unique or not paths.index.is_monotonic_increasing
            or paths.index[-1]!="2025-10-31" or paths.index[-85]!="2025-07-03"
            or not np.isfinite(paths).all().all() or paths.min().min()<=0
            or set(covered.index)!=set(paths.columns)-set(funds.fund)-{"SPY"}
            or len(covered)!=491 or len(funds)!=22):
        raise ValueError("Price coverage")
    for family,group in funds.groupby("family"):
        if (group.sector.tolist()!=SECTORS or
                any(r.sector.replace("Information Technology","Technology") not in r.name
                    or family not in r.name for r in group.itertuples())):
            raise ValueError("Unexpected administrative mapping")
    return paths,funds,covered


def panels():
    paths,funds,covered = inputs()
    returns = paths.pct_change(fill_method=None).tail(84)*10000
    for r in funds.itertuples():
        yield r,covered.index.tolist(),returns[covered.index].to_numpy(),returns[r.fund].to_numpy(),returns.SPY.to_numpy()


def standalone():
    paths,funds,covered = inputs()
    frames,proofs = [],{}
    for r,tickers,x,y,spy in panels():
        data,base,witnesses = floors(x,y)
        proofs[r.fund] = base
        for j,z in witnesses.items():
            proofs[r.fund+"_"+tickers[j]] = z
        design = np.column_stack([np.ones(len(y)),spy])
        returns = np.column_stack([x,y])
        residual = returns-design@np.linalg.lstsq(design,returns,rcond=None)[0]
        sector = (covered.sector==r.sector).to_numpy()
        size = covered["size"].to_numpy()
        drift = (paths.loc["2025-10-31",tickers]/paths.loc["2025-09-10",tickers]).to_numpy()
        # Lexicographic priority to the dated public sector.
        weight = drift if r.family=="Invesco" else size
        data.update(least_squares=least_squares(x,y),pearson=absolute(x,y),
                    adjusted=absolute(residual[:,:-1],residual[:,-1]),
                    spearman=absolute(rankdata(x,axis=0),rankdata(y)),size=size,
                    sector_size=size+100*sector,sector_rule=weight+100*sector,
                    drift=drift)
        frames.append(pd.DataFrame(dict(fund=r.fund,ticker=tickers,family=r.family,**data)))
        print(r.fund,len(witnesses),flush=True)
    frame = pd.concat(frames,ignore_index=True)
    frame.to_csv(OUT/"controls.csv.gz",index=False,lineterminator="\n",
                 compression={"method":"gzip","mtime":0})
    np.savez_compressed(OUT/"proofs.npz",**proofs)


if __name__=="__main__":
    standalone()
