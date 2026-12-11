"""Market-adjusted event and correlation profiles for counterparty screening."""
import numpy as np
import pandas as pd


def profiles(sample, origin, take=None):
    z = sample.clip(-8,8)
    x = z[origin]
    shock = x.where(x.abs()>=2).apply(np.sign)
    take = np.arange(len(z)) if take is None else take
    sampled = z.iloc[take]
    contemporaneous = sampled.corrwith(x.iloc[take]).abs()
    def response(tag, delay):
        product = sampled.mul(tag.shift(delay).iloc[take],axis=0)
        return product.sum().abs() / (5 + product.count())
    shifted = pd.Series(np.roll(shock.to_numpy(),len(z)//2),index=z.index)
    return pd.DataFrame({"corr":contemporaneous,"instant":response(shock,0),
                         "lag":response(shock,1),"placebo":response(shifted,0)})


def rank_candidates(sample, origin, method="blend"):
    """Rank a user-supplied universe of standardized market residuals."""
    sample = sample.loc[:, sample.count() >= .90 * len(sample)]
    if origin not in sample or sample[origin].nunique() < 2:
        raise ValueError("origin needs varying returns and at least 90% evaluation coverage")
    result = profiles(sample, origin).drop(index=origin, columns="placebo").dropna()
    if result.empty:
        raise ValueError("no eligible candidates")
    pct = result.rank(pct=True)
    event = (pct.instant + pct.lag) / 2
    if method == "pearson":
        result["score"] = result["corr"]
    elif method == "spearman":
        clipped = sample.clip(-8, 8)
        result["score"] = clipped[result.index].corrwith(clipped[origin], method="spearman").abs()
    elif method == "event":
        result["score"] = event
    elif method == "blend":
        result["score"] = .90 * pct["corr"] + .10 * event
    else:
        raise ValueError("method must be 'pearson', 'spearman', 'event' or 'blend'")
    if method in ("pearson", "spearman"):
        result = result.sort_index()
        result["rank"] = result.score.rank(ascending=False, method="first")
    else:
        result["rank"] = result.score.rank(ascending=False)
    result["origin_shocks"] = int((sample[origin].abs() >= 2).sum())
    return result.sort_values("rank",kind="stable").rename_axis("candidate")


def price_residuals(prices, benchmark, start, end, sector_etfs=(), *, include_calibration=False):
    """Fit the market model on the calendar year preceding the evaluation year."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    if end < start or prices.index.has_duplicates or not prices.index.is_monotonic_increasing:
        raise ValueError("provide ordered dates, unique sessions and a valid evaluation window")
    if benchmark not in prices or prices.columns.has_duplicates:
        raise ValueError("provide unique ticker columns including the benchmark")
    p = prices.loc[:end].where(prices.loc[:end] > 0)
    returns = np.log(p).diff()
    history = returns.index.year == start.year - 1
    if not history.any() or len(returns.loc[start:end]) < 3:
        raise ValueError("missing calibration or evaluation sessions")
    market = returns[benchmark]
    x = np.column_stack([np.ones(len(market)),market])
    result = {}
    sector_etfs = list(sector_etfs)
    if not set(sector_etfs) <= set(prices.columns) or benchmark in sector_etfs:
        raise ValueError("sector ETF columns must exist and differ from the market benchmark")
    calibration = returns.loc[history]
    for ticker in returns.columns.drop([benchmark,*sector_etfs]):
        y = returns[ticker].to_numpy()
        design = x
        if sector_etfs:
            correlations = calibration[sector_etfs].corrwith(calibration[ticker]).dropna()
            if correlations.empty:
                continue
            design = np.column_stack([x,returns[correlations.idxmax()]])
        use = history & np.isfinite(y) & np.isfinite(design).all(axis=1)
        if use.sum() < 230 or market[use].nunique() < 2:
            continue
        residual = y - design @ np.linalg.lstsq(design[use], y[use], rcond=None)[0]
        scale = residual[use].std()
        if scale > 0:
            result[ticker] = residual / scale
    residuals = pd.DataFrame(result, index=prices.loc[:end].index)
    if include_calibration:
        return residuals.loc[history | (residuals.index >= start)]
    return residuals.loc[start:end]
