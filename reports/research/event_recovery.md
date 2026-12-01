# Does knowing when a shock occurred help recover a directed network?

## Research question and prior work

Given the same multivariate return history, lag order and regularization strength, does emphasizing observations immediately after a shock improve the ranking of directed edges? Grouping the lag coefficients for a candidate edge already has a published precedent. The experimental variable here is the timing of the observation weights. A systematic review is still needed to assess novelty. [Lozano et al., 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2687953/)

Weighted group penalties and time-varying VAR estimation also have precedents. The comparison of interest for this project is whether externally dated firm events carry incremental information about the timing of propagation. [Time-varying Group Lasso Granger Causality Graph, 2022](https://www.sciencedirect.com/science/article/abs/pii/S0031320322002709)

## Synthetic design

Each seed draws eight signed edges in an eight-firm acyclic graph. Every edge has coefficient ±0.45 and delay one or two. Each firm has persistence 0.2 and independent unit Gaussian innovations. At each of 400 time steps an event occurs with probability 0.08 and adds a signed shock of magnitude three to one randomly chosen firm. The simulator starts from its first two innovation rows. Each paired regime uses identical graph, events and innovations.

In the localized regime all cross-firm coefficients switch on during the two observations following any event. In the constant regime they operate throughout. The acyclic ordering and diagonal persistence keep the constant system stable. The estimator searches all 56 ordered cross-firm pairs without access to the ordering. Its inputs represent idealized company-specific residuals. Common factors and uncertainty about event times are outside this pilot.

For each response row, fit a VAR(2) with an intercept. Minimize the sum of weighted squared residual norms divided by twice the sum of weights, plus 0.06 times the sum of cross-firm group norms. Each group contains the two lag coefficients for one ordered pair. Own lags and intercepts are unpenalized. The aligned fit gives post-event observations weight six and all others weight one. The shifted control circularly rotates that same weight sequence by a random offset between one-quarter and three-quarters of its length. The uniform control uses weight one throughout.

Rank all ordered pairs by fitted group norm and compute average precision. Each seed contributes one paired difference per comparison. Percentile intervals resample the 30 seed-level differences 10,000 times. The penalty and weight multiplier were fixed for this pilot. The experiment fits and evaluates network structure on each simulated series using its planted graph as the answer key.

## Results

| Propagation regime | Uniform AP | Aligned AP | Shifted AP | Aligned minus uniform, mean [95% bootstrap interval] |
|---|---:|---:|---:|---:|
| Two steps following any event | 0.524 | 0.924 | 0.365 | +0.400 [0.355, 0.443] |
| Constant throughout | 1.000 | 1.000 | 1.000 | 0.000 [0.000, 0.000] |

Correct timing improved recovery in the regime constructed to favor it. Moving the same weights away from the event windows reduced average precision. Constant propagation produced perfect rankings for all three fits, so this setting gives no estimate of the cost of weighting under weaker constant signals. These intervals describe simulation variability within this design. A ranking score of one can coexist with nonzero fitted coefficients on absent edges.

## Next experiment for the paper

Freeze a development-only choice of penalty and event window, then evaluate on fresh seeds across weaker signals, noisy event dates and source-specific propagation. Source-specific gating matters because this pilot activates the entire graph after a shock to any one firm. Add an observed common factor and compare raw and factor-adjusted series before interpreting results from market data. The main open question is how much of the aligned advantage survives when the analyst only partially observes the true propagation window.

## Reproduction

From the repository root, run `python -m experiments.event_recovery_pilot`. The run reads `configs/event_recovery_pilot.json`, prints paired intervals and writes `reports/research/event_recovery_pilot.csv` with all seed-level scores. Run `python -m pytest -q` to check the estimator against weighted least squares and the penalized objective's optimality conditions.
