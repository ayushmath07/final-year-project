"""Long-only price replication with explicit separating portfolios of dates."""
import numpy as np
from scipy.optimize import linprog


def fit(x, y, omit=None):
    """Dual of absolute tracking on the simplex. The dual multipliers give weights."""
    t,n = x.shape
    if (y.shape != (t,) or not n or not t or
            not np.isfinite(x).all() or not np.isfinite(y).all()):
        raise ValueError("Expected finite price changes on aligned dates")
    use = np.arange(n)!=omit
    if not use.any():
        return np.zeros(n), np.sign(y), np.abs(y).mean()
    # Maximize y'z/t - h subject to x_i'z/t <= h for all admissible stocks.
    constraints = np.column_stack((x[:,use].T/t,-np.ones(use.sum())))
    result = linprog(np.r_[-y/t,1.],A_ub=constraints,b_ub=np.zeros(use.sum()),
                     bounds=[(-1,1)]*t+[(0,None)],method="highs-ds",
                     options={"dual_feasibility_tolerance":1e-9,
                              "primal_feasibility_tolerance":1e-9})
    if not result.success:
        raise ArithmeticError(result.message)
    w = np.zeros(n)
    w[use] = np.maximum(0.,-result.ineqlin.marginals)
    w /= max(1.,w.sum())
    z = np.clip(result.x[:-1],-1.,1.)
    upper = np.abs(y-x@w).mean()
    lower = y@z/t-max(0.,(x[:,use].T@z/t).max())
    if not -1e-8 <= upper-lower <= 1e-7:
        raise ArithmeticError("Primal and dual do not agree")
    return w,z,upper


def bound(x,y,j,z,budget):
    """A feasible witness proves a weight floor even if it is not optimal."""
    if not 0<=j<x.shape[1] or budget<0 or not np.isfinite(z).all() or np.max(abs(z))>1:
        raise ValueError("Invalid tolerance, stock or certificate")
    prices = x.T@z/len(y)
    stock = prices[j]
    prices[j] = 0.
    h = prices.max()
    gap = max(0.,y@z/len(y)-h-budget)
    margin = stock-h
    if gap <= 1e-7:
        return 0.,0.,0.
    if margin<gap-1e-7 or margin<=0:
        raise ArithmeticError("The proposed budget is infeasible")
    return min(1.,gap/margin),gap,margin


def floors(x,y):
    weights,base,loss = fit(x,y)
    values = np.zeros((3,x.shape[1]))
    witnesses = {}
    for j in np.flatnonzero(weights>0):
        _,z,upper = fit(x,y,j)
        floor,gap,margin = bound(x,y,j,z,loss)
        if abs(gap-(upper-loss))>2e-7 or floor>weights[j]+1e-7:
            raise ArithmeticError("Certificate is inconsistent with primal solution")
        if gap:
            witnesses[int(j)] = z
            values[:,j] = (floor,gap,margin)
    floor,gap,margin = values
    return dict(floor=floor,gap=gap,margin=margin,lad=weights,loss=loss),base,witnesses


def project(v):
    """Euclidean projection on the nonnegative unit l1 ball."""
    positive = v.clip(min=0)
    if positive.sum()<=1:
        return positive
    order = np.sort(positive)[::-1]
    thresholds = (order.cumsum()-1.)/np.arange(1,len(v)+1)
    return (positive-thresholds[order>thresholds][-1]).clip(min=0)


def least_squares(x,y,steps=2000):
    scale = np.linalg.norm(x,ord=2)**2
    w = u = np.zeros(x.shape[1])
    if not scale:
        return w
    t = 1.
    for _ in range(steps):
        v = project(u-x.T@(x@u-y)/scale)
        next_t = (1+np.sqrt(1+4*t*t))/2
        u = v+((t-1)/next_t)*(v-w)
        t,w = next_t,v
    return w
