# Can a transfer be found without knowing which companies to investigate?

**In 20 checks, the simple ratio count found 10 documented transfers. Raw Pearson found one and the best logarithmic Pearson control found six.** The count rule is a prespecified comparator from the earlier study. The new statistical score was the primary method and also found six. This is an observed 10× count ratio for one comparison, 1.67× against the stronger correlation control, and no gain for the new score over that control. It does not establish a repeatable tenfold advantage.

## Evidence and timing

We searched for the mechanical effect of a completed stock distribution or a merger involving shares. When a security disappeared, we looked for managers who gained shares of a continuing security in proportion to their previous holdings. When one appeared, we looked for a company that might have distributed it. The data describe what reporting managers held at quarter end. There are no stock prices in these scores. These are historical reconstructions, with no inference about hidden supply contracts.

The [registered design](https://github.com/ayushmath07/final-year-project/commit/8869159) carried forward the [earlier coverage rules](../conversions/PROTOCOL.md). After fixing an error in the treatment of guaranteed matches in singleton bins, we completed and published the [March](https://github.com/ayushmath07/final-year-project/commit/fb1e7be) and [September](https://github.com/ayushmath07/final-year-project/commit/8d13b4c) predictions under hashed identifiers. We then decoded the names, reviewed issuer documents and applied the stored ranks. The code and [input manifest](inputs.json) use mirrored [SEC Form 13F data](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets). The two historical transitions and the later development transition do not share quarters. Some companies and filers recur. This is a test of previously unscored transaction labels from the same reporting system, not a prospective trial or an independent-market replication.

| Reporting dates | Matched managers | Cases | Continuing securities | Pairs | Verified eligible transfers |
|---|---:|---:|---:|---:|---:|
| Dec 2024 → Mar 2025 | 7,747 | 22 | 3,989 | 87,758 | 5 |
| Jun 2025 → Sep 2025 | 7,830 | 37 | 4,028 | 149,036 | 8 |
| Total | | 59 | | 236,794 | 13 |

The 46 remaining cases comprised 23 cash outcomes, 12 replacements or reorganizations, nine cases outside the continuing universe and two other appearances. Different security keys can represent the two sides of one transaction. The counts are cases, not independent deals. The [March adjudications](march/adjudication.csv) and [September adjudications](september/adjudication.csv) link each case to its source. The review classified the event explaining each case. Unsupported pairs cannot be assumed unrelated in every economic sense. A single reviewer and this fixed roster limit the coverage.

## Results under equal budgets

Each method receives ten checks per period. Repeated origins are permitted. The last column separately forces one choice for every origin. It uses almost three times the total review budget.

| Method | March, 10 | September, 10 | Combined, 20 | First per origin, 59 |
|---|---:|---:|---:|---:|
| Conditional assignment score, primary | 3 | 3 | 6 | 12 |
| Pooled ratio count | 4 | 6 | 10 | 12 |
| Raw absolute Pearson | 0 | 1 | 1 | 3 |
| Signed log Pearson | 2 | 1 | 3 | 5 |
| Positive increase log Pearson | 3 | 3 | 6 | 7 |
| Absolute Spearman | 2 | 1 | 3 | 4 |
| Jaccard | 3 | 3 | 6 | 8 |

The pooled count found 10 of 13 eligible links with 50% verified precision. Its March cutoff tied at five supporting managers. The registered hash ordering yielded four hits that period. A different ordering could have added one. No other method's hit count depended on the cutoff tie. [All budgets and tie ranges](results.csv) · [Each reviewed choice](leaders.csv)

The raw Pearson denominator is fragile. In March it was zero and the ratio was undefined. In September the count advantage was 6×. With one check per origin the ratio fell to 12/3 = 4×. The positive-increase log comparator found six across the two shortlists, putting an absolute ceiling of 13/6 ≈ 2.17× on improvement over this method given these labels. We do not infer a general effect size from two transitions. The earlier single-period study found eight versus zero raw and three log hits in ten checks, and informed this design. It is excluded from the two-period calculation.

## What the count detected

The following are the published exchange terms, expressed in shares per source share. Some also involved cash. The final two columns are the number of manager rows matching the documented rate and the maximum obtained without seeing that rate. Admission to the global top ten depends on the other scores in the same period.

| Documented conversion or distribution | Ratio | At published terms | Peak count |
|---|---:|---:|---:|
| [Western Digital → Sandisk](https://www.sec.gov/Archives/edgar/data/2023554/000130817926000425/sndk015568-ars.pdf#page=45) | 1/3 | 28 | 29 |
| [Lennar → Millrose](https://www.sec.gov/Archives/edgar/data/920760/000119312525022309/d933374d8k.htm) | 1/2 | 35 | 35 |
| [Heartland → UMB](https://www.sec.gov/Archives/edgar/data/101382/000119312525257610/R23.htm) | 0.55 | 17 | 19 |
| [EnLink → ONEOK](https://www.sec.gov/Archives/edgar/data/1039684/000103968426000012/ars2025.pdf#page=86) | 0.1412 | 5 | 5 |
| [Matterport → CoStar](https://www.sec.gov/Archives/edgar/data/1057352/000105735226000083/csgp-20260930.htm) | 0.03552 | 4 | 6 |
| [Brookline → Berkshire Hills, renamed Beacon](https://www.sec.gov/Archives/edgar/data/1108134/000162828026013247/brkl-20251231.htm) | 0.42 | 12 | 13 |
| [Redfin → Rocket](https://www.sec.gov/Archives/edgar/data/1805284/000119312526191585/d113044dars.pdf#page=116) | 0.7926 | 11 | 12 |
| [Pacific Premier → Columbia Banking](https://www.sec.gov/Archives/edgar/data/887343/000088734326000088/colb-20251231.htm) | 0.915 | 13 | 14 |
| [Hess → Chevron](https://www.sec.gov/Archives/edgar/data/4447/000095014225001950/eh250651090_8k.htm) | 1.025 | 15 | 15 |
| [Ansys → Synopsys](https://www.sec.gov/Archives/edgar/data/883241/000088324125000024/snps-20250731.htm) | 0.3399 | 15 | 17 |
| [Foot Locker → DICK'S](https://www.sec.gov/Archives/edgar/data/1089063/000108906325000114/dks-20251101.htm) | 0.1168 or cash | 2 | 3 |
| [Liberty Broadband → GCI Liberty](https://www.sec.gov/Archives/edgar/data/1611983/000110465926010397/lbrda-20251231x10k.htm) | 0.20 | 23 | 23 |
| [ChampionX → SLB](https://www.sec.gov/Archives/edgar/data/87347/000119312526021017/slb-20251231.htm) | 0.735 | 6 | 9 |

The pooled rule missed EnLink at the cutoff, ChampionX below it and Foot Locker, where holders could choose cash. Both Lennar classes were eligible for the Class A Millrose distribution by default. We used Class A as the primary match and counted this relationship once. Crediting either class would not change any method's global or first-choice total. Class B was absent from those shortlists. The [post-evaluation ratio check](terms.csv) refits the best overlap with an independent endpoint sweep. The median absolute relative error against published terms was 0.0077% and the maximum was 0.318%. These estimates are conditional on knowing the correct pair for the audit.

## Why the statistical alerts failed

The [new bound](THEORY.md) asks whether similarly sized positions could be reassigned at random and still produce the observed agreement. Its nominal threshold allowed abstention and corrected for all 236,794 tests. It flagged 39 pairs. Six were supported. All 33 unsupported alerts involved **Paramount Skydance**, whose [predecessor shares](https://www.sec.gov/Archives/edgar/data/2041610/000204161026000011/psky-20251231.htm) did not qualify as continuing securities. The alerts include companies such as Norwegian Cruise Line and Dow. The reference model failed to isolate direct corporate transfers. A small bound for a random reassignment is not a small probability of a false legal relationship.

The 33 alerts had 295 matching manager rows but just 32 distinct reporting managers. Ten managers accounted for 261 rows. One occurred in every alert. Two of these alerts shared a median of seven managers across all unordered pairs of alerts. [Alert-level evidence](audit.csv) · [Overlap audit](overlap.csv)

After observing this concentration, we checked whether the same managers also held other stocks in near-constant proportions. For every pair of supporting managers, we counted how many other continuing securities had a ratio of their holdings inside one multiplicative band of width 0.1%. Each holding needed at least 20 shares. We excluded all candidates in the audited alert and verified sets for that period. Every unsupported alert contained two managers with such proportionality on at least 443 other securities.

We joined two managers when they shared this pattern on at least 25 other securities, then computed the maximum number of supporters that could be kept with no joined pair. This left one to five managers per unsupported alert and 14 to 33 per verified alert. Results for thresholds of 10 and 50 are also in the [portfolio comparison](profiles.csv). The original match count alone already separated these particular alerts, with 8–11 versus 14–34 matches. This diagnostic is exploratory, was developed after seeing the misses and cannot demonstrate additional discrimination or statistical independence. A new test must avoid using verified labels to choose controls.

## Reproduction

Install the [research requirements](../../../requirements-research.txt). The archived ranks and labels support offline scoring and tests.

```sh
python -m experiments.witness_evidence
python -m pytest -q tests/test_witness.py
```

For a full rebuild use a separate checkout, preserving the frozen rankings for comparison. The [March digest](march/freeze.json) and [September digest](september/freeze.json) identify the archived rankings. Compare ranks when library versions change numerical or compression details.

```sh
python -m experiments.witness_inputs
python -m experiments.witness_rank
python -m experiments.witness_evidence --decode
python -m experiments.witness_evidence
python -m experiments.witness_audit
python -m experiments.witness_overlap
```
