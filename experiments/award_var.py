"""Retrospective buyer-to-candidate VAR(2) and same-universe award retrieval."""
import numpy as np
import pandas as pd

from experiments.flow_rank import score
from experiments.state_blocks import rank
from experiments.state_paths import OUT

DEST = OUT.parent / "award_var"


def accelerated(z, w, penalty=.06, tol=1e-6):
    """Solve the group_var objective using observation-space products and restart.

    Return all outgoing norms and a bound on the maximum group KKT residual.
    """
    w = w / w.sum()
    x = np.column_stack([z[1:-1], z[:-2]])
    y = z[2:]
    x = (x - w @ x) * np.sqrt(w[:, None])
    y = (y - w @ y) * np.sqrt(w[:, None])
    n = y.shape[1]
    lip = np.linalg.eigvalsh(x @ x.T)[-1]
    if lip <= 0:
        raise ValueError("no variation in lags")
    remaining = np.arange(n)
    norms = np.zeros((n, n))
    worst = 0.
    b = v = np.zeros((2*n, n))
    for it in range(1, 30001):
        g = x.T @ (x @ v - y)
        new = v - g / lip
        norm = np.sqrt(new[:n]**2 + new[n:]**2)
        scale = np.maximum(0, 1 - (penalty/lip)/np.maximum(norm, 1e-100))
        scale[remaining, np.arange(len(remaining))] = 1.
        new[:n] *= scale
        new[n:] *= scale
        if it % 25 == 0:
            # The prox update supplies a penalty subgradient at new.
            delta = new-v
            residual = x.T @ (x @ delta) - lip*delta
            err = np.sqrt(residual[:n]**2 + residual[n:]**2).max(axis=0)
            done = err <= tol
            if done.any():
                worst = max(worst, err[done].max())
                norms[:, remaining[done]] = np.sqrt(new[:n, done]**2 + new[n:, done]**2)
                if done.all():
                    return norms, worst, it
                remaining = remaining[~done]
                y, b, new = y[:, ~done], b[:, ~done], new[:, ~done]
        k = (it-1) % 400
        v = new + (k/(k+3))*(new-b)
        b = new
    raise RuntimeError(f"VAR did not converge, residual {err}")


def windows(events):
    return events[1:-1] | events[:-2]


def prepare(r):
    stocks = r.drop(columns="SPY")
    design = np.column_stack([np.ones(len(r)), r.SPY])
    u = stocks - design @ np.linalg.lstsq(design, stocks.values, rcond=None)[0]
    return u/u.std()


def labels():
    f = pd.concat([pd.read_csv(OUT / f"{p}.csv") for p in ("early", "awards", "later")])
    return f.loc[~f.source.isin([4, 16])]


def run():
    DEST.mkdir(exist_ok=True)
    details, fits, coverage = [], [], []
    for year, group in labels().groupby('year'):
        r = pd.read_csv(OUT / f"returns_{year}.csv.gz")
        z = prepare(r)
        h = windows(np.abs(z.values) >= 2)
        pooled = h.any(axis=1)
        coverage.append(dict(year=year, stocks=len(z.columns), rows=len(h),
                             active=pooled.sum(), minimum=h.sum(axis=0).min(),
                             median=np.median(h.sum(axis=0)), maximum=h.sum(axis=0).max()))

        def solve(method, active, source="all"):
            weights = 1. + 5.*active
            norm, err, it = accelerated(z.values, weights)
            fits.append(dict(year=year, origin=source, method=method,
                             active=active.sum(), rows=len(active), iterations=it,
                             residual=err))
            print(year, source, method, it, flush=True)
            return norm

        uniform = solve("uniform", np.zeros_like(pooled))
        global_var = solve("global", pooled)
        excess = r.drop(columns="SPY").sub(r.SPY, axis=0)
        excess = excess / excess.std()
        shocks = excess.abs().where(excess.abs() >= 2, 0).T.values
        for origin, g in group.groupby("origin"):
            i = z.columns.get_loc(origin)
            active = h[:, i]
            by_source = solve("buyer", active, origin)
            placebo = solve("shift", np.roll(active, len(active)//2), origin)
            ranks = rank(r, origin, "mixture")
            assert ranks.index.is_monotonic_increasing
            values = pd.DataFrame(dict(uniform=uniform[i], pooled=global_var[i],
                                       buyer=by_source[i], shift=placebo[i],
                                       repeat=score(shocks[[i]], shocks)["repeat"][0]),
                                  index=z.columns).loc[ranks.index].round(10)
            ranks[values.columns] = values.rank(ascending=False, method="first")
            assert set(g.candidate) <= set(ranks.index)
            for method in ranks:
                cut = ranks[method]
                for k in (10, 25):
                    selected = set(cut.index[cut <= k])
                    names = sorted(selected.intersection(g.candidate))
                    details.append(dict(year=year, origin=origin, candidates=len(cut),
                                        labels=len(g), method=method, budget=k,
                                        hits=len(names), found=" ".join(names),
                                        positive_scores=(values[method] > 0).sum()
                                        if method in values else None))
    for name, rows in [("coverage", coverage), ("fits", fits), ("results", details)]:
        pd.DataFrame(rows).to_csv(DEST / f"{name}.csv", index=False)
    print(pd.DataFrame(details).groupby(["method", "budget"]).hits.sum().unstack())


if __name__ == "__main__":
    run()
