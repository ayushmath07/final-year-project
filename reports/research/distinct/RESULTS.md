# Discounting repeated portfolios in the 2022 transfers

**Ten documented transfers in 20 checks.** The filtered count recovered all ten eligible transfers. Counting every manager found nine, the best correlation control seven, and ordinary Pearson zero. The gain over the strongest correlation comparison was 10/7, or 1.43×. A zero denominator gives no finite multiplier. The other ten checks did not yield eligible transfers.

[Locked protocol](PROTOCOL.md) · [Mathematics and limits](THEORY.md) · [Results](results.csv) · [All top tens](leaders.csv) · [Documented rates](terms.csv) · [Alerts](alerts.csv)

## What changed

Some managers report hundreds of other securities in nearly identical proportions. Counting them separately created a cluster of unsupported matches in the [earlier study](../witnesses/RESULTS.md). For each possible conversion rate we now find the largest group of supporting managers that share no such repeated pattern with one another. We exclude the proposed partner from the similarity test. The score uses only the number of shares. No market prices, issuer names, deal terms or correlations enter it.

We published [both sets of anonymous rankings](https://github.com/ayushmath07/final-year-project/commit/712a7d3) before decoding names and [all 49 event classifications](https://github.com/ayushmath07/final-year-project/commit/aebd278) before inspecting leaders. These 2022 periods share no quarter with the 2025–26 development studies. They are historical holdouts in the same SEC reporting system with potentially recurring managers. Company records supply separate event evidence. The manual review had one reviewer. This is neither a prospective trial nor an independent market.

| Transition | Matched managers | Cases | Continuing keys | Pairs | Eligible transfers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec 2021 → Mar 2022 | 6,551 | 21 | 3,597 | 75,537 | 9 |
| Jun 2022 → Sep 2022 | 6,631 | 28 | 3,566 | 99,848 | 1 |

The [March](march/adjudication.csv) and [September](september/adjudication.csv) case files link to evidence for 10 transfers, 14 cash outcomes, 21 replacements or reorganizations and four transfers outside the continuing universe. These are security cases. Two cases can describe the same deal. For example, GSK distributed Haleon and consolidated its own shares. Neither GSK identifier met the 100-holder requirement on both dates. September had room for just one documented hit in ten slots. We did not reassign unused capacity across periods.

## Matched budgets

All primary rankings allow repeated origins. The final column is an additional diagnostic after seeing the results. It uses ten checks per transition with at most one candidate per origin.

| Method | March / 10 | September / 10 | Pooled / 20 | One for each / 49 | Capped / 20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Filtered count (primary) | 9 | 1 | 10 | 10 | 10 |
| Unfiltered count | 8 | 1 | 9 | 10 | 10 |
| Conditional surprise | 8 | 0 | 8 | 10 | 8 |
| Absolute Pearson | 0 | 0 | 0 | 7 | 6 |
| Signed log Pearson | 2 | 0 | 2 | 8 | 6 |
| Positive log Pearson | 7 | 0 | 7 | 8 | 8 |
| Absolute Spearman | 3 | 0 | 3 | 8 | 6 |
| Jaccard | 8 | 0 | 8 | 8 | 8 |

Every method's primary tie minimum, maximum and uniform expectation equal the displayed hit count. Four September origins had only zero scores for the filtered scan. Their forced first choices are retained. Counting [BHP's 1:1 unification](https://www.sec.gov/Archives/edgar/data/811809/000119312522022277/d307001d6k.htm) as a separate transfer raises the primary count to 11 and the unfiltered count to ten, with seven for positive log Pearson. The main definition excludes that within-group restructuring.

One slot explains the gain over the unfiltered score. Ten managers supported Constellation–Dollar Tree, but only six survived the filter. That opened a slot for CIT–First Citizens with nine. The comparison with raw Pearson also depends heavily on allocation. All ten March Pearson slots involved SL Green and nine September slots involved Annaly. Capping guesses at one per origin raised Pearson to six. The filtered and unfiltered counts then tied.

## Checking the terms

The arrows point from the old or distributing security to the shares received. The final column counts mutually nonconflicting supporters at the fitted rate. Entegris also paid $133 cash per CMC Materials share. All ten fitted stock rates were within 0.1% **relative error** of published terms. These values are the first maximizing grid points. Several nearby rates can fit the same rounded holdings.

| Transaction and source | Documented | Fitted | Support |
| --- | ---: | ---: | ---: |
| [Xilinx → AMD](https://www.sec.gov/Archives/edgar/data/743988/000110465922021762/tm226258d1_8k.htm) | 1.7234 | 1.723056 | 23 |
| [First Midwest → Old National](https://www.sec.gov/Archives/edgar/data/707179/000114036122005787/ny20002365x21_8k.htm) | 1.1336 | 1.133577 | 17 |
| [CIT → First Citizens Class A](https://www.sec.gov/Archives/edgar/data/1171825/000114036122000350/brhc10032348_8k.htm) | 0.062 | 0.061999 | 9 |
| [Kirkland Lake → Agnico Eagle](https://www.sec.gov/Archives/edgar/data/2809/000110465922019441/tm225210d3_ex99-1.htm) | 0.7935 | 0.793244 | 23 |
| [Sterling → Webster](https://www.sec.gov/Archives/edgar/data/1070154/000156761922002151/ny20002371x4_8k.htm) | 0.463 | 0.462995 | 26 |
| [IHS Markit → S&P Global](https://www.sec.gov/Archives/edgar/data/64040/000110465923035863/tm231918d3_ars.pdf#page=62) | 0.2838 | 0.283530 | 21 |
| [Zimmer Biomet → ZimVie](https://www.sec.gov/Archives/edgar/data/1136869/000119312522061356/d650132d8k.htm) | 1/10 | 0.099983 | 47 |
| [Post → BellRing](https://www.postholdings.com/investors/bellring-spinoff/) | 1.267788 | 1.267785 | 29 |
| [Exelon → Constellation](https://www.sec.gov/Archives/edgar/data/1868275/000110465922010603/tm224960d4_8k.htm) | 1/3 | 0.333330 | 85 |
| [CMC Materials → Entegris](https://www.sec.gov/Archives/edgar/data/1101302/000114036122025275/ny20004647x3_8k.htm) | 0.4506 | 0.450589 | 11 |

## Allowing the method to abstain

| Rule | Pairs flagged | Verified | Unsupported |
| --- | ---: | ---: | ---: |
| Six managers | 463 | 10 | 453 |
| Six after filtering | 27 | 10 | 17 |
| Prior surprise cutoff | 40 | 8 | 32 |
| Same cutoff plus six after filtering at that rate | 10 | 8 | 2 |

The first filter removed 436 of 453 unsupported alerts (96.2%) while keeping all ten verified transfers. Jacobs Solutions alone accounted for 370 unsupported six-manager alerts before filtering and none after. The surprise filter removed all 30 September alerts, which also involved Jacobs Solutions. Thresholds were fixed from development data. These comparisons have unequal review budgets. An unsupported alert means the documented event did not verify the proposed transfer. It does not rule out another relationship. See the [review rows](audit.csv).

## Reproduction

A second event sweep with exact rational band comparisons and maximal cliques [agreed on all 175,385 pairs](crosscheck.csv). The 2,796 pairs with at least four raw supporters fell to 1,324 with at least four mutually nonconflicting supporters.

Install the repository research requirements. For an offline check of the already frozen rankings, run `python -m experiments.distinct_evidence` and `python -m pytest -q tests/test_distinct.py`. The evidence script checks both compressed-file digests and replays ordering, identities and budgets. For a complete replay, use a separate checkout to avoid rewriting the evidence files.

```sh
python -m experiments.distinct_inputs
python -m experiments.distinct_rank
python -m experiments.distinct_evidence --decode
python -m experiments.distinct_evidence
python -m experiments.distinct_evidence --terms
python -m experiments.distinct_check
```

The [manifest](inputs.json) pins the eight source files by SHA-256. The [March](march/freeze.json) and [September](september/freeze.json) hashes identify the original rankings. Compare parsed ranks and scores if numerical libraries or compression versions differ. The term audit retrieves the underlying manager counts again. The [second implementation](../../../experiments/distinct_check.py) rechecks raw support, filtered support, fitted tick, raw count at that tick and filtered support at the prior scan tick. Both implementations share extraction code. Neither check validates the manual classifications independently.
