# Can timing identify a partner missing for three years?

**The prespecified turnover screen found 11 verified links in 250 checks.** The earlier binary screen using only the latest half year also found 11. Two matching variants found 12 each. Timing helped in development but did not establish an advantage over the strongest alternatives on the frozen July–September 2026 test.

[Protocol](PROTOCOL.md) · [Rank commitments](https://github.com/ayushmath07/final-year-project/commit/ba876c5) · [Complete results](results.csv) · [Confirmations](confirmations.csv) · [Paired differences](contrasts.csv)

## Test

We fixed the predictions before retrieving Q3 records from [USAspending](https://api.usaspending.gov/docs/endpoints). The cleaned monthly top-1,000 sample yielded 2,986 records in total. The sample is truncated by amount, can include backfilled transactions and uses the [previous name convention](../partner_holdout/PROTOCOL.md). It does not resolve all affiliates. A missing record is inconclusive.

From the January–June 2026 roster we retained 516 named buyers and 3,220 vendors, excluding self pairs and every sampled relationship since July 2023. Across 1,654,265 eligible pairs, 294 appeared in Q3. The primary screen achieved 4.4% verified yield and covered 11 of those 294 positives. Its hits involved eight buyers and eleven vendors. The two matching lists each covered twelve buyers and nine vendors among their hits. Cutoff ties could not change these three counts at 250. Ten thousand fixed-list buyer resamples for turnover minus optimized matching gave a percentile range of −8 to +5 hits. The analogous vendor range was −11.025 to +7. Shared reporting and dependence across firms limit interpretation.

| Method | 100 | 250 primary | 500 | 1,000 | 2,000 |
|---|---:|---:|---:|---:|---:|
| Turnover, selected in development | 5 | 11 | 16 | 27 | 39 |
| Latest half-year binary | 3 | 11 | 16 | 20 | 31 |
| Three-year binary | 4 | 9 | 15 | 28 | 38 |
| Recency-weighted binary | 4 | 8 | 17 | 23 | 43 |
| Matching, both versions | 6 | 12 | 16 | 26 | 35 |
| Three-year path count | 2 | 3 | 11 | 25 | 33 |
| Three-year normalized L3 | 2 | 5 | 13 | 24 | 34 |
| Three-year resource allocation | 4 | 8 | 14 | 23 | 39 |
| Static learner | 2 | 8 | 13 | 25 | 35 |
| Temporal learner | 3 | 6 | 11 | 23 | 37 |

All entries are verified ordered pairs at the stated number of checks. The latest half and three-year methods use the same opportunity set. The former uses fewer edges for ranking. The learners use earlier labels and histogram gradient boosting. Development on Q3 windows from 2022 through 2025 selected turnover with 57 combined hits at 250 per year versus 49 for three-year binary and 33 for latest-half binary. The 2026 endpoint is independent of model selection by date, but shares the same reporting system. The matching optimization changed individual scores but failed to increase verified yield in any of the five budget comparisons. A perfect 250-check screen here could achieve at most 250/12 or 20.83 times the strongest measured control. This ceiling is local to the benchmark.

## Check for older partners

Of 1,476 eligible pairs seen between January 2019 and June 2023, 41 returned in Q3. Turnover selected 51 such pairs in 250 checks. Only two of the 51 were hits. Removing all 1,476 before selection and refilling each list left 253 eligible positives. Turnover recovered nine, both matching rules ten, latest-half binary nine, and three-year paths five. This is a post hoc diagnostic. None of the remaining pairs is proven to be a first-ever agreement.

## Recount

Run `python -m experiments.check_partner_windows` from the repository root. It audits 58,000 ordered slots, 145 budget rows and the additional removal check using the coded historical graph, older pairs, Q3 evidence and ranking tables. Historical ages run from zero for the most recent half year through five. The score implementation remains private pending IP review. Coded tables reproduce the reported hit counts but cannot independently regenerate unpublished rankings. The [digests](LOCK.sha256) apply to the original files. Cleaned Q3 SHA256 is 30004d088c7de1a2567a273647cd4447e95e260445ad52a0e3c115d515506e02.
