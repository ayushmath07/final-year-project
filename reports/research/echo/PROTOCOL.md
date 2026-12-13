# China A-share prediction protocol

## Primary comparison

Freeze all 50 choices for every stock and method in all four years before opening the supplier and customer rows. The disclosure archive was already downloaded, its checksum and field names inspected. The ranking module reads price panels only. The study reconstructs historical relationships. We have no evidence that individual events correspond to direct transmission.

**One test determines the headline.** Count disclosed customer matches among the first ten choices for each eligible supplier-year. Compare the pooled number for **echo** with the corresponding total for **absolute Pearson on signed daily log returns**, using the same supplier-years, alternatives and depth. A tenfold result requires at least ten times as many matches, with a positive denominator. A zero baseline gives an undefined ratio. Do not select the strongest year, rule, cutoff or direction after opening the outcomes.

## Price-only inputs

Each column is a six-digit stock code, with no exchange collisions in the source panels. For each test year the preceding year is used for coverage and the peer control. No segment overlaps another two-year block. Require trading status, positive volume, open and close. The first session of the preceding year has no prior close in the panel. Take consecutive-session log differences after applying the latest backward adjustment factor effective on or before each date. Use a multiplier of one before the first available adjustment.

Treat a difference as missing if it is nonfinite, its absolute value reaches 0.27, or the log return implied by close and reported reference price is unavailable or differs by over 0.001. Do not carry prices forward. Require at least 220 valid returns separately in each year. These are retrospective coverage screens and can exclude recent listings or companies with long suspensions.

| Test year | Sessions | Stocks | Missing test returns after screens | Possible ordered pairs |
|---|---:|---:|---:|---:|
| 2017 | 244 | 1,819 | 3,455 | 3,306,942 |
| 2019 | 244 | 3,014 | 2,178 | 9,081,182 |
| 2021 | 243 | 3,733 | 2,002 | 13,931,556 |
| 2023 | 242 | 4,537 | 1,096 | 20,579,832 |

## The fixed score

Each day subtract the median return of all eligible stocks with observations. Divide by the daily median absolute residual. Divide the test sessions into two consecutive halves, with the extra session in the first half when needed. For each stock and half retain the 12 largest absolute surprises as target dates with their original signs. Separately select the ten largest absolute source surprises greedily, skipping the last two sessions and any date within two sessions of a previous choice. Break equal magnitudes by earlier date. Absent observations cannot become events.

The query firm supplies the source dates. A candidate customer supplies target events. The three allowed delays are zero, one and two trading days. No window crosses a half boundary. The [conditional likelihood](THEORY.md) assigns at most one generated response to each selected source event. In half $b$ with $T_b$ sessions use the count mixture

$$
F_b(p)=\frac14\sum_{j=0}^3
\frac{\binom{T_b}j}{\binom{12}j\binom{10}j}\,e_j(a_b(p)).
$$

With weights $(0.7,0.2,0.1)$ and $e_0=1$, rank by

$$
S=\frac{1}{3}\sum_{p\in\{0,1/2,1\}}F_1(p)F_2(p).
$$

A single sign tendency applies across halves, while each half can have a different response count. The implementation uses exact small integer power sums before scaling. A missing target day cannot contribute to a window. The normalization uses the full session count, including missing dates. Missing data, common news and market clustering can invalidate the idealized uniform background. We use these scores for ordering only. The theoretical six-response example has different assumptions.

## Frozen controls

| Column | Definition |
|---|---|
| echo | Primary score above |
| timing | Fix $p=1/2$ in both halves |
| delayed | Replace the delay weights by $(0,0.7,0.3)$ |
| occupied | Count distinct source windows with at least one target event across the two halves |
| same_day | Count shared dates in the two firms' unconstrained 12-event calendars in each half and sum |
| shifted | Roll the candidate calendar forward 37 sessions within each half, wrapping at the end, then use the primary score |
| peer_echo | Remove a preceding-year peer group's common movement and apply the same calendar rule |
| l1 | Rank by increasing Manhattan distance between normalized test-year market residuals |
| pearson | Absolute Pearson coefficient on raw signed returns, using jointly observed sessions |
| residual_pearson | As above after daily median removal |
| magnitude_pearson | As above on absolute raw returns |

For each Manhattan distance normalize a firm's residual vector by the sum of its absolute entries and put zero at missing coordinates for this distance only. Select the 15 nearest other firms on the preceding year. For the peer rule divide each test-year market residual by that firm's preceding-year mean absolute residual and subtract the session median of the similarly scaled peers. Apply daily median absolute scaling to these differences. The three Pearson comparisons are separate from the proposed score.

## Ranking, ties and validation

Permute the lexicographically ordered eligible codes by NumPy's default generator seeded with 731608 plus year. Use this order to break peer-distance ties and ties after rounding final scores to ten decimal places. Exclude the query itself. The archives contain zero-based indices into the stored symbol list, sorted scores and a packed binary mask identifying every company tied with position 50. The same ordered rows support every budget. A manifest identifies the archive bytes by SHA-256.

Use valid nonzero six-digit codes and year in the independent study. Remove self-pairs, collapse duplicate ordered pairs within a year and require both endpoints to pass the price screens. Score a query only if it has at least one such documented partner, keeping **every other eligible stock** as a possible choice. We condition on knowledge that a supplier has coverage. The tests cannot estimate precision for an arbitrary listed company. Repeat appearances of the same relationship can count in different years. Also report unique commercial pairs.

For query $i$ with $d_i$ eligible partners the best possible outcome at budget $k$ is $\min(k,d_i)$. Sum these values for the oracle and divide by Pearson hits if positive. A uniformly random ordering gives expected hits $kd_i/(N_i-1)$ for $N_i$ firms including the origin. For ties with $s$ slots left among $t$ candidates containing $h$ true partners, additional hits range from $\max(0,s+h-t)$ to $\min(s,h)$ with uniform mean $sh/t$. Report these bounds per query summed across queries. They allow distinct tie choices for each query.

Report secondary budgets 1, 5, 25, 50 and reverse queries starting at the buyer. At ten checks, report overlap and the central 95% range of the paired difference from 10,000 bootstrap resamples of origin firms, keeping each firm's years together. Common customers and market exposures may still connect firms. This range describes sensitivity to the observed mix of origins. Also count primary matches among eligible pairs with absolute Pearson at most 0.05 as a descriptive check. A small sample coefficient cannot establish population independence.
