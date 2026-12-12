"""Freeze joint price-only assignments and matched structural controls."""
import hashlib
import json
import numpy as np
import pandas as pd

from experiments.partition_inputs import OUT, digest
from experiments.partition_controls import inputs
from src.basket_partition import discrepancies, recover, objective
from src.fund_recovery import fit

METHODS = ("joint","soft_mode","pearson_group","floor","gap","lad","least_squares",
           "pearson","adjusted","spearman","size","drift","sector_size","sector_rule")


def lock_digest(path):
    """Restore the original Windows lock's line endings after Git text checkout."""
    if path.suffix not in (".csv",".json"):
        return digest(path)
    content = path.read_bytes().replace(b"\r\n",b"\n")
    if path.suffix==".json":
        content = content.replace(b"\n",b"\r\n")
    return hashlib.sha256(content).hexdigest()


def tensor(paths,invesco,tickers):
    start,change,end,first,second = [paths.index.get_loc(day) for day in
        ("2025-07-03","2025-09-19","2025-10-31","2025-06-11","2025-09-10")]
    return discrepancies(paths[tickers].to_numpy(),paths[invesco].to_numpy(),
                         [(start,change,first),(change,end,second)])


def stage_two(assignment,returns,tickers,drift,group,family,symbol):
    inside = assignment==group
    if family=="Invesco":
        return (inside.astype(float)+drift/(1+drift))
    values = inside.astype(float)
    if inside.any():
        x = returns[tickers].to_numpy()[:,inside]
        y = returns[symbol].to_numpy()
        values[inside] += fit(x,y)[0]
    return values


def solve():
    paths,funds,issuers = inputs()
    tickers = issuers.index.tolist()
    invesco = funds[funds.family=="Invesco"].fund.tolist()
    returns = paths.pct_change(fill_method=None).tail(84)*10000
    drift = (paths.loc["2025-10-31",tickers]/paths.loc["2025-09-10",tickers]).to_numpy()
    control = pd.read_csv(OUT/"controls.csv.gz",float_precision="round_trip")
    costs = tensor(paths,invesco,tickers)
    best,soft,z,report = recover(costs)
    pearson = control.pivot(index="fund",columns="ticker",values="pearson").loc[invesco,tickers]
    assignments = dict(joint=best,soft_mode=soft.argmax(0),pearson_group=pearson.to_numpy().argmax(0))
    output = []
    for family,block in funds.groupby("family",sort=False):
        for group,row in enumerate(block.itertuples()):
            frame = control[control.fund==row.fund].copy()
            if frame.ticker.tolist()!=tickers:
                raise ValueError("Changed issuer order")
            for rule,assignment in assignments.items():
                frame[rule] = stage_two(assignment,returns,tickers,drift,group,family,row.fund)
                frame[rule+"_member"] = assignment==group
            frame["soft_mass"] = soft[group]
            for method in METHODS:
                frame[method+"_rank"] = frame[method].round(10).rank(
                    method="first",ascending=False).astype("int64")
            output.append(frame)
    return pd.concat(output,ignore_index=True),report,z


def freeze():
    data,report,z = solve()
    np.save(OUT/"witness.npy",z,allow_pickle=False)
    (OUT/"search.json").write_text(json.dumps(report,indent=2)+"\n")
    data.to_csv(OUT/"ranks.csv.gz",index=False,lineterminator="\n",
                compression={"method":"gzip","mtime":0})
    files = ("inputs.json","paths.csv.gz","funds.csv","issuers.csv","witness.npy",
             "controls.csv.gz","proofs.npz","search.json","ranks.csv.gz")
    lock = dict(pairs=len(data),files={s:lock_digest(OUT/s) for s in files})
    (OUT/"freeze.json").write_text(json.dumps(lock,indent=2)+"\n")
    print("Frozen",len(data),"pairs.",report["lower"],report["upper"])


def replay():
    a = pd.read_csv(OUT/"ranks.csv.gz",float_precision="round_trip")
    paths,funds,issuers = inputs()
    inv = funds[funds.family=="Invesco"].fund.tolist()
    costs = tensor(paths,inv,issuers.index.tolist())
    z = np.load(OUT/"witness.npy",allow_pickle=False)
    p = np.einsum("kit,kt->ki",costs,z)/costs.shape[2]
    lower = max(0.,p.min(0).sum())
    m = a.pivot(index="fund",columns="ticker",values="joint_member").loc[inv,issuers.index].to_numpy()
    upper = objective(costs,m.argmax(0))
    report = json.loads((OUT/"search.json").read_text())
    if (not (m.sum(0)==1).all() or np.abs(z).max()>1 or lower>upper+1e-8
            or not np.allclose([lower,upper],[report["lower"],report["upper"]],atol=1e-8,rtol=0)):
        raise ValueError("Wrong certificate")
    print("Verified bracket",lower,upper)


if __name__=="__main__":
    import sys
    if "--freeze" in sys.argv:
        freeze()
    replay()
