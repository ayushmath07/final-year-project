"""Post hoc stress test of exact identification against the balanced failure."""
import numpy as np
import pandas as pd
from experiments.state_paths import OUT, symbols
from experiments.orbit_paths import exact_orbits
from experiments.blind_paths import blind


def run():
    rows = []
    for seed in range(20):
        rng = np.random.default_rng(1700 + seed)
        x = rng.integers(3, size=(64, 249))
        dx = np.stack([rng.permutation(np.arange(249) % 3) for _ in range(63)])
        x[1:] = (x[0] + dx.cumsum(axis=0)) % 3
        r = rng.integers(3, size=(64, 1))
        parent = rng.permutation(249)
        y = (x[:, parent] + r + rng.integers(3, size=249)) % 3
        assert not blind(x, y)[1].any()
        shifts, ids = exact_orbits(x, y)
        assert all(i in group for i, group in zip(parent, ids))
        rows.append(dict(panel='balanced', seed=seed, lag=0, sources=249,
                         shifts=len(shifts), identified=sum(len(g)==1 for g in ids)))
    # Necessary test under equal fanout for disjoint, alphabetically alternating roles.
    for year in range(2019, 2025):
        data = pd.read_csv(OUT / f'returns_{year}.csv.gz')
        spy = data.pop('SPY')
        z = symbols(data.sub(spy, axis=0)).values
        n = z.shape[1] // 2
        for h in range(3):
            x, y = z[:len(z)-h, :2*n:2], z[h:, 1:2*n:2]
            # A shift feasible for all dates must work on the first 8.
            shifts, ids = exact_orbits(x[:8], y[:8])
            if shifts:
                shifts, ids = exact_orbits(x, y)
            rows.append(dict(panel=str(year), seed=-1, lag=h, sources=n,
                             shifts=len(shifts), identified=sum(len(g)==1 for g in ids)))
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / 'orbits.csv', index=False)
    print(frame.groupby('panel')[['shifts','identified']].agg(['min','max']))


if __name__ == '__main__':
    run()
