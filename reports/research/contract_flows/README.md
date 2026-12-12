# Recovering recurring prime–subcontractor links from anonymous daily totals

At a prespecified secondary budget of **250 checks in each of two historical holdouts**, the correlation-free screen identified **223 later documented links in 500 checks**. Conventional absolute Pearson identified **two**, a **111.5×** observed ratio. Each holdout separately exceeded tenfold. Almost all hits recovered recurring relationships. The large ratio depends on a failure mode of ordinary correlation in sparse data. The best support-filtered log correlation in the comparison found 192 at that budget and won at the primary budget. The stock-return version lost to both price controls.

[Locked design](PROTOCOL.md) · [Derivation and ambiguity](METHOD.md) · [All budgets](budgets.csv) · [Primary evidence](evidence.csv) · [Reproduction](REPRODUCE.md)

## How the test works

Reconstruct anonymous market activity from [USAspending contract subawards](https://api.usaspending.gov/docs/endpoints). For each prime, retain its total outgoing award amount per date. For each subcontractor, retain its daily incoming total. Round to half powers of two. All rankings use the same candidates and budgets. The screen asks how much of two active firms' totals could be shared and how many other firms could explain a similar amount. It discounts crowded days, discards the largest coincidence and scales by activity. It uses neither correlation nor a blend. No paired IDs, individual award amounts or names enter the score.

This is a constructed masking experiment on public records. A transaction contributes to both marginal totals. Future rows are held out completely. Count an ordered pair once per test if both identifiers appear together in a sampled award in the next six months. An unmatched pair remains unresolved. Reviews measure equal numbers of candidate checks, not analyst minutes. Firms here are registered entities and can include affiliates or noncommercial organizations.

| Activity → evidence | Primes × vendors, excluding self | Candidate pairs | Future records | Eligible future pairs | Proposed / raw at 100 | Proposed / raw at 250 |
|---|---:|---:|---:|---:|---:|---:|
| 2021 → H1 2022, development | 688 × 3,385 | 2,328,629 | 4,371 | 1,453 | 37 / 2 | 69 / 3 |
| 2023 → H1 2024 | 932 × 4,997 | 4,656,891 | 5,642 | 2,322 | 58 / 0 | 112 / 1 |
| 2025 → H1 2026 | 887 × 5,408 | 4,796,586 | 5,941 | 2,451 | 57 / 0 | 111 / 1 |

We fixed the algorithm and 2023 lists at [3a83979](https://github.com/ayushmath07/final-year-project/commit/3a83979) before fetching the first test labels. We added support diagnostics at [756bb23](https://github.com/ayushmath07/final-year-project/commit/756bb23). The second cohort used the unchanged scoring rule. Its future files were staged in a separate cache while the 2025 inputs downloaded. The [second predictions](https://github.com/ayushmath07/final-year-project/commit/303902b) were published before opening or joining the second test outcomes. The two chronological tests have disjoint input and verification dates but share entities and one reporting system. Neither is a prospective study. Some H2 2025 activity appeared in previous research. Annual activity inputs were subject to retrospective revisions. No guarantee of real-time availability follows.

## What survived the controls?

| Reviews per cohort | Total reviews | Proposed | Absolute Pearson | Observed ratio | Pearson requiring two shared days | Log Pearson requiring five |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | 100 | 67 | 0 | undefined | 22 | 64 |
| **100 primary** | **200** | **115** | **0** | **undefined** | **40** | **120** |
| 250 | 500 | 223 | 2 | 111.5× | 89 | 192 |
| 500 | 1,000 | 340 | 6 | 56.7× | 138 | 254 |

- **Recurrence dominates.** Of 115 primary hits, 102 were distinct across both tests, covering 65 prime and 80 vendor identifiers. Thirty-two hit rows appeared under a prime award ID absent from the input year. Only two hit pairs were absent from that year's sampled paired ledger. At 250 per cohort, 198 distinct pairs were confirmed versus two for Pearson, and only four of 223 were absent from the corresponding activity year. This evidence supports reconstruction of masked relationships and later persistence. It does not demonstrate a tenfold gain for discovering newly formed links.
- **Why Pearson failed.** Sparse firms active only on the same day correlate perfectly regardless of size. At the cutoff 4,823 and 4,994 pairs tied. Uniform tie breaking yields an expected 1.02 pooled hits at 100 per cohort and 2.55 at 250. The 97.5th percentiles are three and six, obtained by convolving two hypergeometric laws. This measures random tie uncertainty alone. A tie rule using more information could do better. Both unrounded dollar Pearson and log-only Pearson found zero at the primary budget.
- **Where the headline shrinks.** Keeping only entities active on at least two days reduces the primary comparison to 115 versus 21. Requiring ten active days gives 101 versus 38. Sorting by joint active days alone finds 59 on the full roster, activity product 43. Log Pearson with at least three shared dates found 78. With five it found 120. Five was one of several thresholds checked. The experiment supports recurrence screening over ordinary correlation on the full sparse roster. It provides no evidence of tenfold gains over competitive support-aware methods. [Activity sensitivity](support.csv) · [2023 ties](ties_2023.csv.gz) · [2025 ties](ties_2025.csv.gz)
- **Concentration.** At 250 per cohort the difference in hits minus ten times Pearson was 203. Resampling prime identifiers as clusters from the two fixed lists gives a percentile range [146,260] over 10,000 draws. Clustering by vendor gives [146,268]. These diagnostics do not rerank or capture both dependencies simultaneously. An observed zero, tiny control count, repeated entities, shared ownership, reporting delays and a two-period sample prevent a general multiplier claim.
- **Prices alone.** The [additional diagnostic](STOCK.md) kept 13 historically mapped primes with 495 potential partners each. Among 51 mapped issuer pairs in H1 2026, coincident absolute price shocks recovered ten in 130 checks. Raw daily correlation recovered 25 and market-adjusted correlation 32. The [mapping](stock_pairs.csv) is limited and uses previous year-end parent assignments. Price-only ranking remains an open research problem.

The practical recommendation is to record repeat support alongside each candidate. Compare against support-filtered correlation whenever sparse activity is available. Independently verify each lead and keep the documentation separate from scoring. A stronger next test would use independently reported outgoing and incoming streams and a third record source, removing shared-ledger measurement.
