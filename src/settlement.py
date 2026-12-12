"""Test whether a single positive exposure explains moves across directions and spans."""
import numpy as np


def exposure(x, y, grid=None):
    """x is a 61 by N rebased candidate matrix, y one 61-vector of target prices."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if (x.ndim != 2 or len(x) != 61 or y.shape != (61,) or
            not np.isfinite(x).all() or not np.isfinite(y).all() or
            (x <= 0).any() or (y <= 0).any()):
        raise ValueError("Expected 61 positive finite prices per series")
    slopes = np.arange(10,126)/100 if grid is None else np.asarray(grid,dtype=float)
    if (slopes.ndim != 1 or not len(slopes) or not np.isfinite(slopes).all()
            or np.any(slopes <= 0) or np.any(np.diff(slopes) <= 0)):
        raise ValueError("Use a strictly increasing positive grid")
    shape = len(slopes),x.shape[1]
    worst = np.zeros(shape)
    total, mass = np.zeros(shape),np.zeros(shape)
    for start in (1,31):
        for lag in (1,5):
            a = x[start+lag:start+30]-x[start:start+30-lag]
            b = y[start+lag:start+30,None]-y[start:start+30-lag,None]
            for sign in (-1,1):
                mask = sign*a > 0
                norm = np.abs(b*mask).sum(0)+slopes[:,None]*np.abs(a*mask).sum(0)
                loss = np.empty(shape)
                for index, slope in enumerate(slopes):
                    loss[index] = (np.abs(b-slope*a)*mask).sum(0)
                total += loss
                mass += norm
                valid = (mask.sum(0)>=3) & (norm>0)
                ratios = np.divide(loss,norm,out=np.ones_like(norm),where=valid)
                np.maximum(worst,ratios,out=worst)
    best = worst.argmin(axis=0)
    pooled = np.divide(total,mass,out=np.ones_like(mass),where=mass>0)
    return dict(balanced=1-worst.min(axis=0), slope=slopes[best],
                pooled=1-pooled.min(axis=0))
