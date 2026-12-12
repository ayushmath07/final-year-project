# Does a departing stock reveal its buyer through price changes?

## Locked retrospective test

The [2022 holdings test](../distinct/RESULTS.md) used a mechanical consequence of stock consideration after closing. Here we ask whether **prices alone determine the ranking** before an index exit. In an idealized fixed deal the target value is a cash amount plus a fixed multiple of buyer value. If the remaining discount changes slowly, upward and downward moves over different spans should imply approximately the same exchange rate. A cash deal can instead make target prices nearly flat. Ordinary Pearson is a strong comparator when a deal dominates price movements.

Use the [local US historical snapshot](../large_network/DATA.md). Include all index membership intervals ending in 2015 or 2016. These years have 28 endings apiece. The previous aggregate availability check showed 18 and 20 complete target histories. No identity or transaction review was used to choose parameters. Older prices can have appeared in prior work. This is a new label exercise on an existing source. Index exit is known, deals may have been public, and historical price adjustments can be revised. The question is identification conditional on exit, with no claim about announcements or trading.

Use the last 61 SPY sessions strictly before each recorded end. Exclude nonpositive prices and all sources containing 'patch'. Require complete adjusted closes for each admitted name. The candidate set is all other complete members at the first window date, with membership start ≤ date ≤ end or open end. Do not require subsequent survival. No interpolation. Publish anonymous predictions before decoding the identifiers. Keep a coverage log of all exclusions. Neither names, membership duration, reasons for exit nor holdings enter the ranking.

## Estimator

Divide each price series by its first observation. For each of two disjoint 30-price blocks (indices 1–30 and 31–60) use all within-block changes at lags 1 and 5, split by positive or negative candidate move. For a trial slope b = 0.10, 0.11, …, 1.25 compute in each of the eight groups

    loss = sum |Δtarget − b Δcandidate| / sum (|Δtarget| + b |Δcandidate|).

A group with fewer than three moves gets loss 1. Ignore exact zero candidate moves in the grouped rule. Maximize one minus the worst group loss over the single shared slope, breaking ties toward smaller slopes. Use no correlation in that score. This is a normalized exposure measured against rebased prices, not a nominal exchange ratio. The pooled ablation combines all eight groups at the same slope. Compare absolute Pearson on daily log changes for the full 60 sessions, last 20 sessions, full period after separately regressing each return on SPY with intercept, and absolute Spearman over all 60. Give undefined correlations zero. All methods use identical candidate sets. Round scores to 12 decimals, then break ties by ascending SHA-256 of candidate ticker.

## Evaluation

* Primary budget is one guess per complete exit, including cash deals, identifier changes, non-deal removals and unverified cases. Also compare ten globally per year allowing repeated origins. Report tie extremes and which method the budget favors.
* Before inspecting leaders, classify every admitted exit with independent transaction records. A positive is a merger or acquisition paying a fixed positive number of listed buyer shares per target common share, possibly with cash, completed within 30 calendar days either side of removal. A fixed share alternative available by election counts if actually issued. Exclude pure reorganizations, variable ratios, pure cash, self replacements and counterparties absent from the candidate set. Show those categories explicitly. Check ticker continuity. A missing or uncertain label cannot certify a negative.
* Report every eligible link and rank, all controls, both years, maximum possible hits and pooled counts. A ratio with zero denominator is undefined. Compare any tenfold claim against the strongest comparator and the arithmetic ceiling. Publish negative outcomes and any deviations. Never interpret an acquisition as a verified supply relationship.
