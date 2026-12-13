# Why a market-wide shock calendar loses contrast

In ten historical buyer-years, **five of 1,492 response days** across the six distinct panels escaped extra weight. A grouped lag model emphasizing every firm’s shocks retrieved one supplier award in 100 checks, the same count as a uniform fit. Emphasizing only the buyer's shocks retrieved zero. The three-state mixture retrieved five and raw Pearson retrieved seven. These are retrospective award matches. The same pair can recur across years.

[Mathematical bound](THEORY.md) · [Calendar coverage](coverage.csv) · [Solver diagnostics](fits.csv) · [All lists and matched names](results.csv) · [Seed results](sweep.csv) · [Intervals](summary.csv)

## Controlled test of the mechanism

We reuse the localized [eight-firm simulator](../event_recovery.md) with 50 further seeds, 1000–1049. The planted graph, returns, true event dates and fitting problem stay fixed within each seed. Only the calendar changes. Each added stream flags a session independently with probability .02, regardless of returns. A response day receives weight six if any event occurred in the prior two sessions and one otherwise. We fit the same normalized group VAR(2) in each case. The added streams are irrelevant calendars, never additional predictors. This isolates the effect of timing alone.

| Additional calendars | Days flagged | Directed average precision | Gain over uniform, paired 95% interval |
|---:|---:|---:|---:|
| Uniform reference | 0% | .622 | — |
| 0 | 15.6% | .944 | +.322 [.284, .361] |
| 5 | 30.4% | .858 | +.236 [.202, .272] |
| 20 | 62.6% | .730 | +.108 [.082, .133] |
| 50 | 88.9% | .658 | +.036 [.019, .054] |
| 100 | 98.6% | .628 | +.007 [−.002, .015] |
| 200 | 99.98% | .622 | −.0001 [−.0006, .0003] |
| 500 | 100% | .622 | 0 [0, 0] |

Intervals use 10,000 paired bootstrap samples of seeds. When every day gets six times the weight, normalization cancels the factor exactly. All 50 runs reached that point with 500 added streams. This demonstrates one failure mechanism under the simulator. It cannot establish why any particular stock pair ranks poorly.

## Historical test on 2019–24 stock returns

We reuse the [archived panels, buyer selections and award crosswalks](../state_paths/README.md), omitting supplemental source IDs 4 and 16. Ten lists cover 4,970 candidate slots and 30 award labels representing 21 distinct pairs. Each method gets 493–499 candidates per list and ten or 25 reviews. Scores are sorted descending with ticker order breaking ties. VAR and repeat scores use ten decimal places and the pre-existing block comparisons use twelve. One repeat list (LDOS 2023) had 17 positive scores, so eight zero scores filled the secondary budget and contributed no hits. Every VAR list had over 25 positive scores.

| Ranking | 100 checks | 250 checks |
|---|---:|---:|
| Group VAR, uniform | 1 | 2 |
| Group VAR, any stock | 1 | 2 |
| Group VAR, buyer only | 0 | 3 |
| Group VAR, buyer calendar shifted half a sample | 1 | 2 |
| Repeated price shocks | 2 | 4 |
| Three-state likelihood mixture | 5 | 8 |
| Legacy shock score | 1 | 1 |
| Historical 90/10 blend | 5 | 8 |
| Absolute Pearson, market-adjusted | 6 | 8 |
| Absolute Pearson, raw | 7 | 12 |

The seven raw and five mixture top-ten matches each reduce to the same four distinct pairs across years. Six of the seven raw matches came from Intel. The only uniform and market-wide VAR top-ten match was Intel–Keysight, which the raw top ten missed. A unique hit motivates a follow-up, but adding an extra list would spend extra slots.

We regress each stock on SPY and an intercept and scale residuals by their sample standard deviations within the year. An absolute standardized residual of at least two marks a shock. Buyer windows cover only 12–29 response dates per list. Each lagged model fits all stocks jointly as predictors with unpenalized own lags and intercepts. The loss is half the weighted mean squared error plus .06 times the sum of cross-stock lag-group norms, following the existing pilot. We rank outgoing buyer coefficients by their Euclidean norm. The accelerated solver uses a gradient step with the top weighted design eigenvalue, group shrinkage and restart every 400 iterations. It stops each target at maximum group stationarity residual at most 1e−6. Tests compare the resulting orientation and values against the original solver. The group fit only uses lags one and two. Other screens can exploit same-day movement. Comparisons between VAR variants isolate weighting.

The [three-state mixture](../../../experiments/state_mixture.py) uses ternary ranks of market-excess returns and market state. The [repeat screen](../../../experiments/flow_stock.py) uses concurrent extremes of excess returns, discounts congested dates and removes the strongest coincidence. Neither score incorporates the Pearson rankings. The other controls use the [existing comparison](../../../experiments/state_blocks.py).

These historical samples have been examined before. Full-year transformations, complete-case membership, repeated buyers, buyer-years selected for available labels and incomplete award coverage preclude a prospective performance claim. A supplier award verifies a documented connection, leaving causal transmission unsettled. Missing names remain unresolved. At ten checks per list, even an oracle could obtain at most 30/7 times the raw count here. This ceiling applies only to these labels and this budget.

## Reproduce

From the repository root with research requirements installed, run

```sh
python -m experiments.calendar_saturation
python -m experiments.award_var
python -m pytest -q tests/test_award_var.py tests/test_group_var.py
```

Inputs are committed. No new labels or network access are required. The two experiments write the five CSV files in this directory. Iteration counts and residuals can vary with numerical libraries.
