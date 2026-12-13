# Comparing the two research branches on the same records

**The earlier binary method recovered 73 partners in 500 checks. The open route method recovered 65.** The strongest alternative in the published panel recovered 74. The open method's apparent advantage over correlation changed from 10.83× to 4.06× when we changed which side of the graph supplied the correlations. The standard stock-return comparison is a separate task.

The [contract-validation branch](https://github.com/ayushmath07/final-year-project/commit/a565aa34af6fb91ae544c3d100ae686cd0466f1c) and [open route score](https://github.com/ayushmath07/final-year-project/commit/453da81) were developed separately. We ran this comparison after the archived outcomes were public. All new results here are retrospective. We retained the existing route formula and tested the group's published period-specific populations. The coded networks use normalized entity names. The original registration paths needed for the later identity correction are unavailable in these coded files.

## What could be checked

* The [two half-year studies](../partner_holdout/README.md) supply 34,000 ordered slots. We recomputed 170 budget rows from the published rankings and graphs.
* The [three-year exclusion test](../partner_windows/README.md) supplies another 58,000 slots. We recomputed 145 budget rows and checked the older-pair exclusions.
* The binary, matching and turnover scoring code is private. A recount can verify the number of matches for a published list. It cannot reproduce those rankings from raw data or verify the private mapping of name aliases. The new [open implementation](../../../experiments/partner_transfer.py) independently computes all eight of its own rankings.
* The [earlier 2019 study](../contract_validation/README.md) and our [2019 activity test](RESULTS.md) use the same periods. Both report 6,893 input records, 4,323 verification records and 344 eligible verification pairs. The compressed-file hashes differ. Exact file identity remains unverified. We found **all ten** listed confirmations in our independently downloaded records by buyer, vendor, date, award and subaward. None of these pairs appeared in our input sample. Five also appear in our first 250 predictions, which found seven matches. [Record check](overlap.csv). The two 2019 comparisons cannot count as independent replications. The first half of 2020 also supplies input to the next test.

## Matched comparison

Let A be the binary buyer-by-vendor matrix during the latest six months. For a candidate pair absent from A, our rule counts length-three paths and disjoint pairs of paths and rescales by endpoint degree. It has no correlation term. See the [mathematical derivation](THEORY.md).

The buyer comparison sums the absolute Pearson correlations between the candidate buyer's row and the rows of all buyers that used the candidate vendor. The vendor comparison reverses roles, summing absolute correlations of vendor columns over the candidate buyer's existing suppliers. Both use the same graph as the route rule. The vendor comparison was added after observing the buyer result as a symmetry check. These are neighborhood methods using binary profiles. Daily spending series and stock returns cannot be reconstructed from these coded inputs.

We use every eligible pair, permute the two sorted coded rosters independently using NumPy seed 83017, round to ten decimal places and break ties in row-major order. The numerical codes can induce a different order from a pre-coding shuffle. The minimum, maximum and uniform tie expectation of the plain path control match the archived tables at all 15 cohort budgets. We retain both observed counts when the tie order differs.

| Method | H2 2020 / 250 | H2 2022 / 250 | Pooled / 500 | Q3 2026 / 250 |
|---|---:|---:|---:|---:|
| Open route score | 18 | 47 | 65 | 6 |
| Same formula with single routes | 16 | 37 | 53 | 5 |
| Routes plus disjoint pairs, no degree factor | 22 | 47 | 69 | 5 |
| Disjoint pairs alone | 21 | 47 | 68 | 5 |
| Buyer Pearson | 3 | 3 | 6 | 3 |
| Vendor Pearson | 10 | 6 | 16 | 1 |
| Plain paths in coded order | 14 | 10 | 24 | 4 |
| Degree product in coded order | 13 | 35 | 48 | 2 |
| Published plain paths | 14 | 12 | 26 | 4 |
| Published latest-half binary | 27 | 46 | 73 | 11 |

In the two second-half tests, the open rule admits 64–65 hits under alternative cutoff ties. Buyer Pearson stays at six. Vendor Pearson permits 9–16. Thus the pooled ratio against buyer Pearson exceeds ten even with unfavorable ties, while the ratio against vendor Pearson cannot reach ten even with favorable ties. The two buyer comparisons by year are 6.0× and 15.67×. Pooled counts for the open rule at 50, 100, 250, 500 and 1,000 reviews **per year** were 20, 38, 65, 99 and 146, versus one, one, six, 17 and 27 for buyer Pearson. Varying the review budget materially changes the ratio.

For Q3 2026, all scores exclude the preceding three years of recorded links and use the most recent six months for ranking. The 294 later matches among 1,654,265 eligible pairs yielded six open-rule matches. The published turnover and binary methods each found 11, while two matching methods found 12. This is a separate window with a different exclusion rule. It is not pooled with the earlier tests.

## Reproduce

Run these commands from the repository root with the research requirements installed. [Detailed counts and tie intervals](transfer.csv) · [Coded review lists](transfer_checks.csv.gz)

```sh
python -m experiments.check_partner_holdout
python -m experiments.check_partner_windows
python -m experiments.partner_transfer
python -m pytest -q tests/test_partner_prediction.py
```

The [market-wide event test](../award_var/README.md) also reproduced its 400 simulation rows and eight summary rows on a separate run. The public [Indian price comparison](../contract_validation/INDIA.md) is a small targeted audit of three supplier relationships. The archived report gives the sources and results. We did not independently reconstruct those NSE panels in this merge.
