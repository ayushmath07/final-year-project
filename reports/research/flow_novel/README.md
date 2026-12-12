# Which pairs were absent from the input year?

The [original contract screen](../contract_flows/README.md) found 223 later confirmations in 500 checks. Of those confirmations, 219 involved pairs recorded in the input year, even though the score was given only separate daily totals. Four were absent from that year. Removing those earlier pairs and **refilling every slot** gives 13 confirmations. This is a different task with a different denominator of eligible pairs.

## Design

We ran this diagnostic after seeing the original outcomes. The same buyer and vendor universes, annual activity, rounding, shuffled order, stable ties, reporting windows and six-month verification records apply. At the screening stage use the input year's sampled edges as an exclusion list for all methods. Exclude self pairs and every previously observed pair before selecting the first 100 or 250 remaining pairs per cohort. Rebuild from the full matrices, since pruning the saved top 500 can underfill a budget. Calculate both lists before joining future records. Give one credit per ordered pair per cohort. Repeated pairs across cohorts may earn credit twice. No unconfirmed pair is certified absent.

| Input → evidence | Eligible pairs | Later documented | Share of eligible pairs |
| --- | ---: | ---: | ---: |
| 2023 → H1 2024 | 4,650,125 | 943 | 0.0203% |
| 2025 → H1 2026 | 4,788,998 | 1,090 | 0.0228% |

| Scoring information | Method | 100 each, pooled | 250 in 2023 | 250 in 2025 | 250 each, pooled |
| --- | --- | ---: | ---: | ---: | ---: |
| Daily totals | Repeated amount agreement | 5 | 7 | 6 | 13 |
| Daily totals | Ordinary absolute Pearson | 0 | 0 | 0 | 0 |
| Daily totals | Log Pearson with five shared dates | 2 | 1 | 2 | 3 |
| Daily totals | Shared active days | 6 | 7 | 7 | 14 |
| Daily totals | Product of active-day counts | 6 | 7 | 9 | 16 |
| Prior partner lists | Product of partner counts | 15 | 14 | 12 | 26 |
| Prior partner lists | Three-step paths | 24 | 15 | 22 | 37 |

The two partner-list controls have extra information. For binary historical adjacency A, the three-step score (A Aᵀ A)ᵢⱼ counts ways that buyer i shares a vendor with another buyer who has already used j. This is an ordinary graph baseline. At 500 checks its possible total across cutoff ties ranges from 35 to 41. The repeat, activity, log-five and raw Pearson totals at that budget are insensitive to cutoff ties. No ratio to zero is defined.

An input-year exclusion does not establish first-ever business. Earlier years, contracts below the monthly sampling cutoff and nonpublic business remain outside this test. Marginal totals are constructed from a single ledger. The historical results informed this analysis, so independent testing is still required.

## Verify

Run `python -m experiments.flow_novel` at the repository root. [All results](results.csv) include tie extrema and uniform tie expectations. [Individual checks](checks.csv.gz) record both endpoint IDs, decision ranks and the first matching later date, award and subaward where available. [Original inputs and definitions](../contract_flows/REPRODUCE.md) describe the frozen USAspending extract. The two budgets are nested and must not be added together.
