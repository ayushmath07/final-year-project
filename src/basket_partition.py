"""Jointly infer disjoint baskets from conservation of changes in invested value."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

TEMPERATURES = (.05, .01, .002)
SEED = 20251031


def discrepancies(stocks, funds, reference, lags=(1,5,15)):
    """Produce [fund, issuer, interval] contributions, excluding reset crossings."""
    x, y = np.asarray(stocks,dtype=float),np.asarray(funds,dtype=float)
    if (x.ndim!=2 or y.ndim!=2 or len(x)!=len(y) or not x.size or not y.size
            or not np.isfinite(x).all() or not np.isfinite(y).all()
            or x.min()<=0 or y.min()<=0):
        raise ValueError("Aligned positive total-return paths required")
    blocks = []
    for start, stop, ref in reference:
        if not 0<=ref<=start<stop<len(x):
            raise ValueError("Invalid reference or price interval")
        for lag in lags:
            if lag<=0 or stop-start<lag:
                raise ValueError("Invalid lag")
            left = np.arange(start,stop-lag+1)
            right = left + lag
            diff = x[right][None,:,:]-((y[right]/y[left]).T[:,:,None]*x[left])
            blocks.append((100/np.sqrt(lag)*diff/x[ref]).transpose(0,2,1))
    return np.ascontiguousarray(np.concatenate(blocks,axis=2))


def dual(tensor,z,temp):
    """Negative smoothed lower bound, gradient and implied fractional allocations."""
    k,n,t = tensor.shape
    prices = np.einsum("kit,kt->ki",tensor,z.reshape(k,t))/t
    value = logsumexp(-prices/temp,axis=0)
    soft = np.exp(-prices/temp-value)
    gradient = -np.einsum("kit,ki->kt",tensor,soft)/t
    return temp*value.sum(),gradient.ravel(),soft


def relaxation(tensor, temperatures=TEMPERATURES):
    k,_,t = tensor.shape
    z = np.zeros(k*t)
    log = []
    for tau in temperatures:
        if tau<=0:
            raise ValueError("Invalid temperature")
        result = minimize(lambda u:dual(tensor,u,tau)[:2],z,jac=True,method="L-BFGS-B",
                          bounds=[(-1.,1.)]*len(z),
                          options={"ftol":1e-12,"gtol":1e-8,"maxiter":600,"maxcor":12})
        if not np.isfinite(result.x).all() or result.status not in (0,1):
            raise ArithmeticError(result.message)
        z = result.x
        _,_,soft = dual(tensor,z,tau)
        log.append(dict(temperature=tau,iterations=int(result.nit),
                        converged=bool(result.success),smoothed_lower=float(-result.fun)))
    return soft,z.reshape(k,t),log


def objective(tensor,assignment):
    k,n,t = tensor.shape
    assignment = np.asarray(assignment,dtype=int)
    residual = np.zeros((k,t))
    np.add.at(residual,assignment,tensor[assignment,np.arange(n)])
    return float(np.abs(residual).sum()/t)


def assignment_bounds(tensor,z,reference,tol=1e-7):
    """Bound alternatives no worse than the reference, without trusting the optimizer.

    Returns the signed dual value, an outer set of possible labels per stock,
    and an upper bound on the Hamming distance to the supplied assignment.
    """
    k,n,t = tensor.shape
    z = np.asarray(z)
    ref = np.asarray(reference)
    if (z.shape!=(k,t) or not np.isfinite(z).all() or np.max(abs(z))>1 or
            not np.isfinite(tensor).all() or ref.shape!=(n,) or
            ref.dtype.kind not in "iu" or (ref<0).any() or (ref>=k).any() or
            not np.isfinite(tol) or tol<0):
        raise ValueError("Invalid witness, assignment or tolerance")
    prices = np.einsum("kit,kt->ki",tensor,z)/t
    lower = prices.min(0).sum()
    reduced = prices-prices.min(0)
    budget = objective(tensor,ref)-lower+tol
    possible = reduced<=budget
    if not possible[ref,np.arange(n)].all():
        raise ArithmeticError("Feasible assignment excluded")
    reduced[ref,np.arange(n)] = np.inf
    cumulative = np.sort(reduced.min(0)).cumsum()
    return float(lower),possible,int((cumulative<=budget).sum())


def descend(tensor,initial,rng,sweeps=50):
    k,n,t = tensor.shape
    choices = initial.copy()
    residual = np.zeros((k,t))
    np.add.at(residual,choices,tensor[choices,np.arange(n)])
    for step in range(sweeps):
        moves = 0
        for i in rng.permutation(n):
            current = choices[i]
            residual[current] -= tensor[current,i]
            delta = np.abs(residual+tensor[:,i]).sum(1)-np.abs(residual).sum(1)
            j = delta.argmin()
            if delta[j]<delta[current]-1e-9:
                choices[i] = j
                moves += 1
            residual[choices[i]] += tensor[choices[i],i]
        if not moves:
            break
    return choices,step+1


def recover(tensor, draws=12, seed=SEED):
    """Store both sides of a relaxation bound. No certified optimality assumed."""
    soft,z,log = relaxation(tensor)
    k,n,t = tensor.shape
    prices = np.einsum("kit,kt->ki",tensor,z)/t
    lower = max(0.,float(prices.min(0).sum()))
    rng = np.random.default_rng(seed)
    modal = soft.argmax(0)
    starts = [modal]
    for _ in range(draws):
        starts.append((rng.random(n)>soft.cumsum(0)[:-1]).sum(0))
    runs = []
    best = modal
    cost = objective(tensor,best)
    for start in starts:
        assignment,steps = descend(tensor,start,rng)
        value = objective(tensor,assignment)
        runs.append(dict(sweeps=steps,initial=objective(tensor,start),final=value))
        if value<cost:
            best,cost = assignment,value
    if cost < lower-1e-7:
        raise ArithmeticError("Invalid bound")
    report = dict(lower=lower,upper=cost,gap=cost-lower,entropy=log,runs=runs,
                  intervals=t,seed=seed)
    return best,soft,z,report
