"""Rank counterparties using returns alone. This module has no disclosure inputs."""
import argparse
import json
from math import comb

import numpy as np
from scipy.sparse import csr_matrix
from scipy.spatial.distance import cdist

from experiments.echo_inputs import CACHE, EXPECTED, OUT, YEARS, digest


METHODS = ("echo", "timing", "delayed", "occupied", "same_day", "shifted",
           "peer_echo", "l1", "pearson", "residual_pearson", "magnitude_pearson")
PRIMARY = "echo"
DEPTH = 50
M, Q = 10, 12
BLOCK = 128
SEED = 731608
LOCK = OUT / "freeze.json"


def panel(year):
    with np.load(CACHE / f"panel{year}.npz") as data:
        x = data["returns"]
        dates = data["dates"]
        symbols = data["symbols"]
        keep = (data["discrepancy"] <= .001) & (np.abs(x) < .27) & np.isfinite(x)
    current = dates.astype("datetime64[Y]").astype(int) + 1970 == year
    eligible = (keep[current].sum(0) >= 220) & (keep[~current].sum(0) >= 220)
    ids = np.random.default_rng(SEED + year).permutation(np.flatnonzero(eligible))
    x[~keep] = np.nan
    return symbols[ids], x[~current][:, ids], x[current][:, ids]


def excess(x):
    # The first calibration session lacks the previous close for every firm.
    observed = np.isfinite(x).any(axis=1)
    center = np.full((len(x), 1), np.nan)
    center[observed] = np.nanmedian(x[observed], axis=1, keepdims=True)
    return x - center


def surprises(x):
    scale = np.nanmedian(np.abs(x), axis=1, keepdims=True)
    if not np.all(np.isfinite(scale) & (scale > 0)):
        raise ValueError("Session has no robust scale")
    return x / scale


def events(x):
    """Use disjoint three-session source windows. Targets have no spacing constraint."""
    t, n = x.shape
    priority = np.argsort(-np.abs(x), axis=0, kind="stable")
    source = np.zeros((t-2, n), dtype=np.int8)
    target = np.zeros((t, n), dtype=np.int8)
    for col, order in enumerate(priority.T):
        unavailable = np.zeros(t, dtype=bool)
        unavailable[-2:] = True
        dates = order[:Q]
        if not np.all(np.isfinite(x[dates, col]) & (x[dates, col] != 0)):
            raise ValueError("Too few marked target days")
        target[dates, col] = np.sign(x[dates, col])
        count = 0
        for d in order:
            if unavailable[d]:
                continue
            if not np.isfinite(x[d, col]) or x[d, col] == 0:
                break
            source[d, col] = np.sign(x[d, col])
            unavailable[max(0, d-2):d+3] = True
            count += 1
            if count == M:
                break
        if count != M:
            raise ValueError("Too few disjoint source windows")
    return source, target


def windows(target, weights):
    return sum(w * (target[h:h+len(target)-2] > 0).astype(np.float64)
               for h, w in enumerate(weights))


def likelihood(pos, neg, plus, minus, t, m=M, q=Q):
    """Partial mixture for counts 0..3. Input weights are integer tenths."""
    a, b, c = (pos @ (plus ** r) + neg @ (minus ** r) for r in (1, 2, 3))
    elementary = (a / 10, (a*a-b) / 200, (a*a*a-3*a*b+2*c) / 6000)
    return (1 + sum(e * (comb(t, j) / (comb(q, j)*comb(m, j)))
                    for j, e in enumerate(elementary, 1))) / 4


def calendar_scores(calendars, method, chunk):
    """Keep polarity fixed across halves. Each half draws its own response count."""
    total = 0
    products = [1., 1., 1.]
    for source, target in calendars:
        if method == "shifted":
            target = np.roll(target, 37, axis=0)
        if method == "same_day":
            total += np.abs(target[:, chunk]).T.astype(float) @ np.abs(target)
            continue
        weights = (0, 7, 3) if method == "delayed" else (7, 2, 1)
        plus, minus = windows(target, weights), windows(-target, weights)
        pos = csr_matrix((source[:, chunk].T > 0).astype(float))
        neg = csr_matrix((source[:, chunk].T < 0).astype(float))
        if method == "occupied":
            total += (pos + neg) @ ((plus+minus) > 0)
            continue
        products[0] = products[0] * likelihood(pos, neg, plus+minus, plus+minus, len(target))
        if method != "timing":
            products[1] = products[1] * likelihood(pos, neg, 2*plus, 2*minus, len(target))
            products[2] = products[2] * likelihood(pos, neg, 2*minus, 2*plus, len(target))
    if method in ("same_day", "occupied"):
        return total
    return products[0] if method == "timing" else sum(products)/3


def pearson(x, chunk):
    """Absolute Pearson correlation on the intersection of the two observed histories."""
    valid = np.isfinite(x).astype(float)
    data = np.where(valid, x, 0.)
    a, b = data[:, chunk].T, valid[:, chunk].T
    n = b @ valid
    sx, sy = a @ valid, b @ data
    xx = (a*a) @ valid - sx*sx/n
    yy = b @ (data*data) - sy*sy/n
    return np.abs(a @ data - sx*sy/n) / np.sqrt(xx*yy)


def normalize(x):
    values = np.nan_to_num(x.T, nan=0.)
    return values / np.abs(values).sum(1, keepdims=True)


def blocks(n):
    for start in range(0, n, BLOCK):
        yield slice(start, min(n, start+BLOCK))


def peer_residual(train, test):
    """Subtract a 15-neighbour median. Selection uses the preceding year only."""
    train = excess(train)
    z = normalize(train)
    scaled = test / np.nanmean(np.abs(train), axis=0)
    residual = np.empty_like(scaled)
    for chunk in blocks(len(z)):
        dist = cdist(z[chunk], z, metric="cityblock")
        dist[np.arange(len(dist)), np.arange(len(z))[chunk]] = np.inf
        peers = np.argsort(dist, axis=1, kind="stable")[:, :15]
        residual[:, chunk] = scaled[:, chunk] - np.nanmedian(scaled[:, peers], axis=2)
    return residual


def shortlist(scores, origins):
    scores = np.round(scores, 10)
    if not np.isfinite(scores).all():
        raise ValueError("Nonfinite score")
    row = np.arange(len(origins))
    scores[row, origins] = -np.inf
    order = np.argsort(-scores, axis=1, kind="stable")[:, :DEPTH]
    values = scores[row[:, None], order]
    boundary = np.packbits(scores == values[:, -1:], axis=1)
    return order.astype(np.uint16), values, boundary


def rank(year):
    symbols, train, raw = panel(year)
    n = len(symbols)
    if not DEPTH < n < 65536:
        raise ValueError("Universe cannot be encoded")
    market = excess(raw)
    norm = normalize(market)
    base, peer = ([events(x) for x in np.array_split(surprises(z), 2)]
                  for z in (market, peer_residual(train, market)))
    series = {"pearson": raw, "residual_pearson": market, "magnitude_pearson": np.abs(raw)}
    result = {"symbols": symbols}
    for method in METHODS:
        print(year, n, method, flush=True)
        groups = []
        for chunk in blocks(n):
            if method in series:
                scores = pearson(series[method], chunk)
            elif method == "l1":
                scores = -cdist(norm[chunk], norm, metric="cityblock")
            else:
                scores = calendar_scores(peer if method == "peer_echo" else base, method, chunk)
            groups.append(shortlist(scores, np.arange(n)[chunk]))
        for name, pieces in zip((method, method+"_values", method+"_boundary"), zip(*groups)):
            result[name] = np.vstack(pieces)
    return result


def path_for(year):
    return OUT / f"ranks_{year}.npz"


def archive(year):
    meta = json.loads(LOCK.read_text(encoding="utf-8"))
    path = path_for(year)
    if (meta["years"] != list(YEARS) or meta["methods"] != list(METHODS)
            or meta["primary"] != PRIMARY or meta["archive_sha256"] != EXPECTED
            or digest(path) != meta["sha256"][path.name]):
        raise ValueError("Prediction lock mismatch")
    return np.load(path, allow_pickle=False)


def locked(year):
    with archive(year) as data:
        return data["symbols"], {m: data[m] for m in METHODS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", action="store_true", help="First publication only")
    args = parser.parse_args()
    if args.freeze == LOCK.exists():
        raise SystemExit("Pass --freeze only for the original prediction lock. Omit it to replay.")
    hashes = {}
    for year in YEARS:
        result = rank(year)
        path = path_for(year)
        if args.freeze:
            np.savez_compressed(path, **result)
            hashes[path.name] = digest(path)
        else:
            with archive(year) as saved:
                for key, values in result.items():
                    if key.endswith("_values"):
                        np.testing.assert_allclose(values, saved[key], atol=1.1e-10, rtol=0)
                    else:
                        np.testing.assert_array_equal(values, saved[key])
            print("Reproduced", year, flush=True)
    if args.freeze:
        with LOCK.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(dict(years=YEARS, archive_sha256=EXPECTED, methods=METHODS, primary=PRIMARY,
                           sha256=hashes), handle, indent=2)
            handle.write("\n")


if __name__ == "__main__":
    main()
