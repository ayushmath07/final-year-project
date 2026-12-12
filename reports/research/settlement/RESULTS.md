# Do prices identify the buyer near a stock merger?

**Yes in seven eligible deals, with a complete tie against ordinary correlation.** Among 38 index exits the proposed rule and full-window Pearson each put the documented partner first in all seven qualifying deals. The other 31 slots had no eligible verified hit. All seven had transaction records predating the scoring window. The evidence supports identification of an already announced relationship given an exit. A new deal forecast would require a different test.

[Study rules](PROTOCOL.md) · [38 classifications and sources](evidence.csv) · [Transaction dates](dates.csv) · [All verified ranks](links.csv) · [Results](results.csv) · [Review lists](leaders.csv)

## Timing and scope

We fixed the [design](https://github.com/ayushmath07/final-year-project/commit/4da01bf), [published scores with hashed identifiers](https://github.com/ayushmath07/final-year-project/commit/98639ce), and [recorded eligible transactions](https://github.com/ayushmath07/final-year-project/commit/5ec890f) before inspecting leaders. Hashed identifiers help separate work stages but are reversible by dictionary lookup. Both years used an existing historical archive. No market or company is presumed independent of previous studies. The paired labels were collected for this test. A single review used company filings and index notices. Index notices document removal or reassignment and cannot exclude every other business relationship.

Of 56 membership intervals ending in 2015 or 2016, 38 had 61 unpatched adjusted closes strictly before removal, 18 in 2015 and 20 in 2016. Each competed against 482–502 other complete members from the window start, 18,892 pairs in total. The [coverage log](coverage.csv) includes all 18 exclusions. These results are sensitive to complete-history selection and to retrospective ticker mapping. Legacy Johnson Controls is the exiting JCI-201609 series. The continuing JCI series represents the Tyco side after a ticker change and share consolidation. The AVGO series continues Avago through the Broadcom combination. The MDT series continues Medtronic through its new parent. The two election cases are also reported separately from the five fixed deals.

| Target → partner and source | Share consideration per old share, plus cash if shown | Absolute Pearson | Proposed rank | Pearson rank |
| --- | --- | ---: | ---: | ---: |
| [Covidien → Medtronic](https://www.sec.gov/Archives/edgar/data/64670/000006467015000005/mdt-2015q3x10q.htm) | 0.956 + $35.19 | 0.906 | 1 | 1 |
| [Lorillard → Reynolds American](https://www.sec.gov/Archives/edgar/data/1275283/000119312515221972/d941569dex991.htm) | 0.2909 + $50.50 | 0.809 | 1 | 1 |
| [Broadcom → Avago successor](https://www.sec.gov/Archives/edgar/data/1649338/000119312516446865/d47106dex992.htm) | 0.4378 on stock election | 0.912 | 1 | 1 |
| [Plum Creek → Weyerhaeuser](https://www.sec.gov/Archives/edgar/data/849213/000119312516470147/d131792d8k.htm) | 1.60 | 0.991 | 1 | 1 |
| [Cameron → Schlumberger](https://www.sec.gov/Archives/edgar/data/941548/000110465916109460/a16-6473_2ex99d1.htm) | 0.716 + $14.44 | 0.995 | 1 | 1 |
| [Johnson Controls → Tyco successor](https://www.sec.gov/Archives/edgar/data/833444/000083344416000216/jciplc201610-k.htm) | 0.8357 + $5.7293 on stock election | 0.972 | 1 | 1 |
| [Starwood → Marriott](https://www.sec.gov/Archives/edgar/data/1048286/000162828017001506/mar-q42016x10k.htm) | 0.80 + $21 | 0.982 | 1 | 1 |

The other cases comprised 18 index changes, seven cash deals, five combinations without an eligible separate buyer series and one reclassification. Cash alone need not expose a buyer's price movements. The fitted slope in the [rank file](links.csv) measures relative price exposure after rescaling both prices to one. It is not the nominal number of shares in the table.

## Equal budgets

| Ranker | One per 2015 exit, 18 | One per 2016 exit, 20 | Total / 38 | Top ten per year, pooled / 20 |
| --- | ---: | ---: | ---: | ---: |
| Worst-group price fit | 2 | 5 | 7 | 7 |
| Pooled price fit | 2 | 5 | 7 | 7 |
| Absolute daily Pearson | 2 | 5 | 7 | 7 |
| Last 20 returns Pearson | 2 | 4 | 6 | 5 |
| Market-adjusted Pearson | 2 | 5 | 7 | 7 |
| Spearman | 2 | 5 | 7 | 7 |

All reported cutoff tie extrema equal the observed counts. All five nonelection links were ranked first by all methods at one per exit. Confirmations per check were 7/38 (18.4%) for the primary proposed rule and 7/20 (35%) under the second budget. If H is the number of eligible verified links, k the budget and C the comparator's hits, any method has at most min(H,k)/C times as many hits when C is positive. With H = C = 7 the ceiling is exactly 1× for either comparison with full-window Pearson. This constraint is specific to the verified roster and budgets.

## How early does the signal appear?

Two checks were added after evaluation. Four scoring windows included the actual closing date even though all ended before index removal. We therefore moved each full window back [five trading sessions](before_close.csv) and held the available names fixed across the two windows. All 38 exits remained. Both Pearson variants recovered seven. Our rule recovered six. Medtronic had only two falling five-session intervals in the first block. The three-move minimum forced its score to zero and put it at rank 236 under the tie rule. This shows the cost of a hard support requirement.

For the [longer time shifts](timing.csv) we restricted each slate to the intersection with complete histories 252 and 504 sessions earlier. [Five targets](omitted.csv) dropped out, including Starwood. Among the remaining 33 exits there were six eligible transfers. Earlier comparison dates preceded the cited agreement or announcement dates for all six.

| Sessions earlier | Proposed | Pearson | Adjusted Pearson |
| --- | ---: | ---: | ---: |
| 504 | 1 | 1 | 0 |
| 252 | 1 | 1 | 2 |
| 0 | 6 | 6 | 6 |

The earlier hits differ. At 504 sessions our score found Broadcom and Pearson found Plum Creek. At 252 sessions our score found Cameron and Pearson found Lorillard. Knowing which targets eventually exited and using a common later roster prevents a forecasting interpretation. Six cases cannot isolate the causal effect of the announcement.

## Why this signal can be easy

Suppose target price Y equals a constant cash payment plus r times buyer price X plus a changing discount or error. With no error, differencing removes cash and gives ΔY = r ΔX. After rebasing, the slope becomes b = r X₀/Y₀. The [estimator](../../../src/settlement.py) fits one b to two periods, two lag lengths and both signs of buyer moves. Each group's loss divides total absolute deviation by the sum of absolute target moves and scaled absolute buyer moves. The score is one minus the smallest possible worst loss on the trial grid.

For a supported group with vector of buyer moves x, target moves y and trial slope b, let A = ‖y‖₁ and B = b‖x‖₁. The reverse triangle inequality gives loss at least |A−B|/(A+B). Consequently loss at most ε < 1 requires

    (1−ε)/(1+ε) ≤ B/A ≤ (1+ε)/(1−ε).

Thus each group bounds the common slope. For any group with A = 0, loss is one. Otherwise the acceptable slopes form an interval, possibly empty, because ‖y−bx‖₁ − ε(A+b‖x‖₁) is convex in b. The full score reaches 1−ε or higher exactly when every group has sufficient support and these intervals share a grid point. The pooled version drops the group constraints.

If a true price law has error vector e per group, its grid slope b earns at least 1−ε whenever all groups have enough moves and ‖e‖₁ ≤ ε(A+B) in each. A competitor lacking a common feasible slope cannot tie that bound. This is conditional separation. In the pure-stock error-free case Y = rX, log returns coincide and conventional correlation is already one for nonconstant returns. Identical price laws can also arise from common exposures. Neither approach by itself verifies the contract or establishes direction.

## Reproduction

Install research requirements and run from the root. Offline evaluation reads rebased data, without requiring any current download.

```sh
python -m experiments.settlement_rank
python -m experiments.settlement_evidence
python -m experiments.settlement_history
python -m pytest -q tests/test_settlement.py
```

To rebuild from the [original data](../large_network/DATA.md), use a separate checkout and the exact [snapshot hashes](freeze.json). Run the ranking command with `--freeze` and the history command with `--build`. The historical vendor source can change. Published timing inputs were generated after unblinding and are excluded from the original lock.
