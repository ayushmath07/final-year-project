# Independent federal subcontract benchmark

Use the 100 largest reported federal contract subaward actions per calendar month in July–December 2024 for development and July–December 2025 for a held-out evaluation. Pull contracts only from USAspending, with the recorded subaward date determining the month. Record the exact query, stable record identities and returned snapshot. This cohort measures links reported on high-value federal subawards and leaves private contracts and unreported awards outside its coverage. Eligible ties in this dataset may represent portions of recurring contracts. [API fields and filters](https://github.com/fedspendingtransparency/usaspending-api/blob/master/usaspending_api/api_contracts/contracts/v2/search/spending_by_award.md) · [Reporting limitations](https://www.usaspending.gov/data/about-the-data-download.pdf)

Deduplicate by parent prime-award identifier and subaward identifier. Resolve entities by UEI and legal name. Use dated ownership evidence when rolling subsidiaries up to listed issuers. Exclude intra-parent payments and retain unresolved entities and source identifiers. Record year-end price coverage using the previous calendar year for calibration. The full price-eligible historical index roster supplies candidates. Enrollment of origins and candidate eligibility must come from the dated price roster. Subaward evidence is held back from feature generation and used after ranking. Rank at a fixed budget of ten. Compute the documented-hit ceiling before interpreting ratios. If the ceiling is below 10×, this outcome restricts what the dataset can establish and motivates a separate design with more admissible positives or a budget with room for improvement.

Run `python -m experiments.download_subaward_cohort` to acquire the documented source into the local research cache. Keep the held-out observations unopened while developing a method.

## Price-only ranking

Use June 30 historical index membership for each year and retain firms with at least 230 usable sessions in the preceding calendar year and 90% returns coverage in each evaluation block. Remove a market factor estimated on the calibration year. Clip standardized residuals at eight. Freeze and hash ranks before linking award records to scored companies. The benchmark compares absolute full-period Pearson, absolute one-session lag Pearson on the same sessions as the nonlinear methods, the replicated CDF score and the following scale estimator. All four start with the same candidates and ten review slots for every eligible origin.

The new score asks if making a separate volatility prediction after a high- or low-magnitude origin move improves predictions of the candidate's next-day return. Use the same lag, source groups and two blocks as the CDF score. Estimate a common variance from the two groups with five unit-variance pseudo-observations. Shrink each group's variance using five pseudo-observations at the fitted common variance. Measure the Gaussian log-score improvement on the other block, where the variance does not get refitted. Repeat in the opposite block order and average. A Gaussian scale model motivates the estimate. The evaluation score still measures an out-of-block predictive comparison if stock returns depart from Gaussianity. The score gives no causal interpretation without further restrictions.

Generate rankings with `python -m experiments.subaward_rankings 2024` and `python -m experiments.subaward_rankings 2025`. Ties break by ticker and missing scores rank last. Report unique directed relationships and first-seen holdout pairs relative to development as separate descriptive totals. When comparing methods across the same roster, use a paired origin-level interval and show concentration in the most active origins.

## Independent evaluation results

The price rankings for every eligible origin were frozen at [8e927a7](https://github.com/ayushmath07/final-year-project/commit/8e927a7). The issuer crosswalk and 2024 adjudications were frozen at [dcb4512](https://github.com/ayushmath07/final-year-project/commit/dcb4512) before the 2025 records were opened. Parent matches used normalized legal names and cited public ownership evidence. A change of ownership at Simmonds and the acquisition of Spirit AeroSystems used dated windows with the closing days left unresolved. Actions with conflicting registered entity identifiers were set aside. Coverage statuses follow each source record.

| Cohort | Eligible origins | Candidates per origin | Covered directed pairs | Origins with a covered pair |
|---|---:|---:|---:|---:|
| H2 2024 development | 496 | 495 | 27 | 9 |
| H2 2025 holdout | 494 | 493 | 32 | 8 |

From 600 sampled rows per half, 93 development and 76 test award records mapped both endpoints into the price roster. The crosswalk left 415 and 486 unresolved, excluded 21 and 10 pairs outside the price roster, and flagged four and one identity conflicts. The remaining 67 and 27 records had a repeated or missing award key. The frozen crosswalk favors a small group of documented public parents. These counts describe a partially labeled network concentrated in large contractors.

| Method | 2024 hits in 4,960 slots | 2025 hits in 4,940 slots | First-seen 2025 hits of 13 possible |
|---|---:|---:|---:|
| Full-window Pearson | 11 | 10 | 3 |
| Same-sessions lagged Pearson | 1 | 2 | 0 |
| Replicated distribution contrast | 1 | 1 | 1 |
| Cross-block volatility prediction | 0 | 2 | 0 |

The holdout distribution score recovered RTX–Howmet Aerospace at rank six. Full-window Pearson recovered the same pair at rank four. The government subaward record is numbered 5600540244 and reports about $16.9 million. The four methods recovered 11 distinct pairs in total. Pearson accounted for ten and all three first-seen pairs recovered. The volatility predictor alone recovered Northrop Grumman–RTX, a pair also documented in the development period. [Federal prime award](https://www.usaspending.gov/award/CONT_AWD_N0001923C0030_9700_-NONE-_-NONE-) · [2025 award evidence](subawards/evidence_2025.csv) · [2025 confirmed ranks](subawards/confirmed_ranks_2025.csv)

The oracle ceilings were 27 and 32 hits, equivalent to 2.45× and 3.20× the full-window benchmark. Among first-seen holdout pairs, the ceiling was 13 hits, or 4.33× Pearson's three. Covered records can establish commercial relationships present in the files. Unresolved actions, private awards and links outside this roster leave the full market network partially observed. Full-window correlation had better documented recovery in both samples. The nonlinear scores depend on changes in candidate return distributions after origin movements, and the documented subcontract link can exist without a detectable next-session response. [Development results](subawards/results_2024.csv) · [Holdout results](subawards/results_2025.csv)

### How far could combining the two nonlinear scores go?

We returned to the frozen data after evaluation to ask whether a poor choice of weights explained the result. Give an oracle the true labels and let it choose a separate ordering for each origin. Impose only one ordering rule. Whenever a candidate scores higher on both the distribution and volatility measures, it must precede the weaker candidate. Every positively weighted sum of the two scores satisfies this rule.

| Period | Documented pairs | Best possible hits under this rule | Observed Pearson hits |
|---|---:|---:|---:|
| 2024 development | 27 | 1 | 11 |
| 2025 holdout | 32 | 5 | 10 |

In 2025, 27 of 32 verified pairs had at least ten competitors that beat them by more than 0.000000001 on **both** scores. None can enter a ten-name list under the rule, even with favorable tie breaking. For example, 21 candidates beat Boeing on both scores for RTX. The five feasible pairs were GE–Howmet, Huntington Ingalls–Honeywell, Lockheed Martin–RTX, Northrop Grumman–RTX and RTX–Howmet. Each has a different origin and at most eight compulsory predecessors, even under the stricter rule that an improvement on one score with equality on the other also takes precedence. Thus five is attainable with knowledge of the answers. The same reasoning leaves only Lockheed Martin–Boeing in 2024. These are upper limits on documented recovery. An actual algorithm has to choose without the answers.

For the general calculation form a set for each verified candidate containing itself and every candidate scoring at least as high on both measures and strictly higher on at least one. A collection of verified candidates fits exactly when the union of these sets costs at most ten slots. Every competitor in that union must appear. Conversely, the union contains all its own compulsory predecessors, so a consistent order can list the union first. We checked all subsets of feasible verified candidates within each origin. The separate count of competitors strictly better on both dimensions confirms the same ceilings here under the weaker rule. [Proof and sensitivity](../infrastructure_clocks/RESULTS.md) · [All verified ranks and competitor counts](subawards/pair_limits.csv) · [Per-origin bounds](subawards/origin_limits.csv)

This retrospective bound closes off reweighting these two fixed measures under the rule on these data. A new feature or a model in which stronger scores sometimes count against a link could change the result. There is no claim about all nonlinear algorithms, undisclosed relationships or other markets.

We recomputed the original scores without changing their definitions. We retained the full candidate panels for every origin with a covered pair and matched both top-ten orders and scores to the original freeze. Origins without documented pairs contribute zero to the bound regardless of ranking. Run `python -m experiments.subaward_limits` offline against the archived [2024](subawards/limit_features_2024.csv.gz) and [2025](subawards/limit_features_2025.csv.gz) panels. Append `--rebuild` to regenerate the panels from the original price and membership snapshots after checking their hashes.

### Why the volatility score measures a different signal

Let $v_g=E[Y^2\mid g]$ for an observed high- or low-magnitude source group $g$, and $w_g=P(g)$ conditional on group inclusion. For a positive variance forecast $s$, the expected zero-mean Gaussian log score is $-\tfrac12(\log(2\pi s)+E[Y^2]/s)$. It is maximized at the second moment, even if the returns are non-Gaussian. With $\bar v=\sum_g w_g v_g$, the population improvement of two forecasts over one is

$$
\frac12\left(\log\bar v-\sum_g w_g\log v_g\right).
$$

Strict concavity of the logarithm makes this quantity positive when both groups have positive probability and their second moments differ. The population covariance is zero if the candidate's conditional mean is zero at every source return value. Finite samples still penalize variance estimates that fail to generalize across blocks. Shared risks can affect both moments without a contract.

### Reproduction

The archived rankings include each method's complete ten-name lists and the hashes of the original price inputs. Use `python -m experiments.subaward_evidence evaluate 2024` and `python -m experiments.subaward_evidence evaluate 2025` to reproduce the reported scores from the archived decisions. Run `python -m experiments.subaward_evidence adjudicate YEAR` to rebuild the award-level ledger from the frozen federal snapshots. Both operations run offline. The acquisition checksum guard detects differences if the federal source is refreshed. [Source archive](subawards/federal_sources.zip) · [Source manifest](subaward_manifest.json) · [Issuer crosswalk](subawards/issuer_crosswalk.csv)
