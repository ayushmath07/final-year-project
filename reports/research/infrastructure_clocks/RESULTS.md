# Do two dated outage announcements reveal the exposed companies?

The market-adjusted score put none of three documented exposures in the first ten names per outage. An analysis of the individual losses shows why reweighting the dates cannot rescue this approach. For BP alone, 95 other stocks had larger adjusted losses on both dates. These findings apply to the fixed windows and measured exposures in this small retrospective study.

## What the market revealed

We saved the [protocol and labels](https://github.com/ayushmath07/final-year-project/commit/6caafd5) before calculating the equity rankings. We selected the two episodes with knowledge of their commercial links and included the two foreign energy companies in a common 14-security extension. This is a diagnostic with known labels. A genuinely unseen market test would have to enroll cases and securities independently of those labels.

| Outage | Documented exposure | Candidates | First loss rank | Mean loss rank | Calibrated rank | Prior sector correlation rank | Earlier calendars as good or better |
|---|---|---:|---:|---:|---:|---:|---:|
| Freeport LNG | BP | 514 | 264 | 208 | 297 | 17 | 55/103 |
| Freeport LNG | TotalEnergies | 514 | 336 | 340 | 385 | 25 | 64/103 |
| Lila Canyon | Berkshire Hathaway | 513 | 388 | 467 | 497 | 277 | 153/157 |

The [operator filing](https://www.energy.gov/documents/flex-doe-semi-annual-report-october-2022-rb-so-ms-002pdf#page=2) documents the two liquefaction customers. The [Lila Canyon report](https://coalzoom.com/article.cfm?articleid=30097) already named PacifiCorp. Only dates entered the event calculation. The mine exposure is downstream through an operating subsidiary. Counting it does not assert a direct contract between the listed parent and the mine.

Freeport's market-only sample retained 514 of 518 enrolled securities. Lila Canyon retained 513 of 519. Before the incident we fit the market model in the first half of 2021 and calibrated against 64 disjoint two-session windows in the second half. For each announcement the signed loss is minus the sum of the day's and next session's residual log returns. BP lost roughly 0.48 and 1.55 log percentage points relative to the fitted model. TotalEnergies gained 0.30 then lost 0.44. Berkshire gained 0.74 then 2.06. None stood out consistently in the predicted direction.

All four approaches found zero covered exposures in 20 reviews apiece. Sector removal and additional Henry Hub adjustment at Freeport left this result unchanged. Sector correlation measures association with XLE or XLU. Neither private facility has a source stock, so no direct Pearson multiple can be estimated. The comparison calendars preserve the distance between the dates and use the fraction of candidates ranked at least as highly as the documented company. The windows overlap and the eligible roster is fixed from the actual case. These descriptive counts supply no independent replications. [All scores](ranks.csv) · [Covered companies](covered.csv) · [Hit counts](summary.csv) · [Earlier calendar ranks](placebos.csv.gz)

## Combining dates without choosing a winner

Let $L$ denote a loss and $L_1,\ldots,L_n$ its calibration values. Define

$$
p=\frac{1+\sum_i 1\{L_i\ge L\}}{n+1},\qquad E(p)=\frac{1}{2\sqrt{p}},\qquad S=\frac{E(p_1)+E(p_2)}{2}.
$$

Under a null in which the test and calibration windows are exchangeable conditional on the fitted model, selection and valid observations, breaking ties uniformly gives a uniform test rank on $1,\ldots,n+1$. Counting every tie against the observation can only increase the upper-tail rank. Since the calibrator decreases, the expected calibrated value is bounded above by the right-endpoint average for the uniform ranks, which is at most $\int_0^1 (2\sqrt u)^{-1}\,du=1$. Linearity gives the same bound for a fixed average even when dates share calibration data. This uses a standard rank argument. Volatility shifts, dependence and event selection can violate the assumption. We use the score for ranking only.

With 64 calibration windows the score saturates at $\sqrt{65}/2$. Ten Freeport candidates hit this maximum on both dates. The sector and gas sensitivities produced 11 and 13 joint leaders respectively. Alphabetical ordering resolves ties. None of the known exposures belonged to these groups.

## What even the best reweighting can achieve

We derived the following diagnostic after observing the misses. It gives an exact limit for a specified class of scores on a finite panel. It is independent of any probabilistic calibration assumption.

Let $x_i$ contain a candidate's loss on each date. Allow any scoring function strictly increasing in each coordinate, including positive weighted sums and nonlinear interactions that preserve this ordering. With favorable tie breaking, the best rank attainable for one specified target $t$ is

$$
r^*_t=1+\#\{i:x_i\ge x_t\ \text{componentwise and}\ x_i\ne x_t\}.
$$

Every counted candidate must precede the target. For attainability, consider the function $1\{x\ge x_t\}+\delta\sum_{j=1}^d\arctan(x_j)$ for $0<\delta<1/(d\pi)$. It is strictly increasing in each coordinate. The indicator ensures every incomparable or inferior vector falls below the target. Identical vectors may tie. This construction uses the target only to certify the limit. Different targets can need different maximizing rules.

For multiple targets, each chosen target forces inclusion of all its strict dominators. In a finite panel, a set of targets can all fit within $K$ under an ordering respecting dominance if and only if the union of those targets and their dominators has size at most $K$. Necessity follows by inclusion. Sufficiency follows by listing that upward-closed union in dominance order before its complement, then filling any remaining slots in dominance order. Equal vectors can be ordered favorably. This is a joint feasibility statement for dominance-respecting orders.

| Exposure | Best rank from losses | Best rank from calibrated evidence | Top-ten perturbation radius in loss units |
|---|---:|---:|---:|
| BP | 96 | 132 | 1.059 log percentage points |
| TotalEnergies | 187 | 199 | 1.567 log percentage points |
| Berkshire Hathaway | 325 | 410 | 2.590 log percentage points |

For a sensitivity check, allow each candidate's loss on each date to change independently by up to $\epsilon$ in either direction. Let $m_i=\min_j(x_{ij}-x_{tj})$ and let $m_{(K)}$ be the $K$th largest value, including the target's zero. The infimum disturbance permitting some admissible top-$K$ placement is $\max(0,m_{(K)})/2$. Below a positive radius, at least $K$ competitors still exceed the target in every coordinate because gaps shrink by at most $2\epsilon$. Above the radius, increase every target coordinate by $\epsilon$ and decrease every other coordinate by $\epsilon$. Fewer than $K$ competitors can still dominate. The best-rank formula finishes the proof. Equality at the boundary can depend on ties. This radius concerns the derived features, not sampling uncertainty in prices.

These limits rule out a change of strictly positive weights as a remedy in these two cases. They leave open models of offsetting gains, different information dates, additional evidence on contract size and substitution, and methods that use other observables. Generalizing to all companies or all market signals would exceed the evidence.

## Reproduce

Install the [research dependencies](../../../requirements-research.txt). Run the following from the repository root to recompute all tables and limits from the archived ranks without downloading prices.

~~~sh
python -m experiments.infrastructure_clocks evaluate
python -m pytest -q tests/test_infrastructure_clocks.py
~~~

To build the rankings, acquire the [historical S&P files](../large_network/DATA.md), then run the commands below. The additional [Yahoo Finance](https://finance.yahoo.com/) charts and [Henry Hub data](https://fred.stlouisfed.org/series/DHHNGSP) stay in the local cache. Compare [snapshot hashes](inputs.json) before replacing the archived outputs. Refreshed sources, including chart metadata, may differ. The historical data reflect a later vendor snapshot and can contain retrospective revisions.

~~~sh
python -m experiments.infrastructure_clocks download
python -m experiments.infrastructure_clocks rank
python -m experiments.infrastructure_clocks evaluate
~~~
