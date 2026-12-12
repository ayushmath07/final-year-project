# Do sector controls improve portfolio discovery?

**No improvement in the primary test.** Across 530 checks, separate industry controls reduced the paired method's same-sector picks from 380 to 274. They also reduced its correct picks from 18 to 8. Standard market-adjusted correlation found 15. Every one of the original paired method's 18 hits was in the manager's sector. A sector match can contain useful information even when it is insufficient to establish a link.

## What we checked

We [published the entire ranking and protocol](https://github.com/ayushmath07/final-year-project/commit/d71b2ca) for 239,610 ordered pairs of 490 issuers before downloading the 2025 filings. The price window covered 250 trading sessions through June 30, 2025. This checks unseen labels for another year with many of the same companies. It does not establish transfer to an independent market.

Of 53 matched [SEC Form 13F](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) managers, 33 reported at least one covered nonself position. We kept all 53 in the denominator. Of 340,571 positive share entries after excluding options, 79,427 mapped to eligible nonself issuers, representing 10,713 distinct manager–issuer pairs. A [reportable position](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) can involve investment discretion over client assets. It gives no direct evidence of a supplier contract.

For each manager, the primary targets were its ten largest positive overweights, or fewer if necessary. A stock is overweight when its share of that manager's mapped portfolio exceeds its share of the corresponding index universe. Both shares exclude the manager itself. There were 285 such targets involving 144 distinct securities at issuer level, with 65 same-sector links. For comparison, there were 285 largest positions by value across 64 issuers, including 50 same-sector links.

## Ten checks per manager

| Method | Overweight hits | Expected after shuffling managers | Outside ten most popular targets | Repeat / newly ranked / unmatched | Largest by value hits |
|---|---:|---:|---:|---:|---:|
| Separate sector controls, paired (primary) | 8 | 9.66 | 6 | 6 / 2 / 0 | 7 |
| Market-adjusted absolute Pearson | 15 | 9.79 | 10 | 6 / 7 / 2 | 8 |
| Separate sector controls, absolute Pearson | 9 | 8.91 | 7 | 4 / 5 / 0 | 4 |
| Shared sector median, paired | 11 | 9.45 | 7 | 4 / 6 / 1 | 7 |
| Market-adjusted paired | 18 | 10.72 | 9 | 11 / 6 / 1 | 16 |
| Index weight alone | 42 | 41.89 | 11 | 28 / 12 / 2 | 203 |
| Prior disclosed overweights, then index weight | 161 | 34.49 | 117 | 159 / 0 / 2 | 103 |

The paired difference per manager between the primary score and ordinary Pearson was −0.132 with a 95% paired bootstrap interval of [−0.283, 0.000]. Against Pearson on the same split inputs it was −0.019 [−0.094, 0.057]. Differences against ten times the two controls had intervals [−4.358, −1.226] and [−2.547, −0.660]. The original paired score's three-hit lead over ordinary Pearson gave an interval of [−0.038, 0.151] per manager. This secondary result is inconclusive. The sector transformation also changes normalization and market adjustment. These differences alone cannot isolate the effect of sector exposure.

At one and three checks the split method found 3 and 5 overweights, compared with 2 and 8 for Pearson. Uniform choice at ten checks would average 5.83. Shuffling whole portfolios preserves popular issuers but breaks the manager match. It is a diagnostic because actual managers need not be interchangeable. [All budgets and intervals](results.csv) · [Label ranks](labels.csv)

## Why 161 versus 15 does not establish tenfold discovery

Last year's report plus index weights achieved 10.73 times Pearson's count. This uses past disclosed links. Of 285 current targets, 159 repeated from the earlier top ten, 95 entered the top ten among comparable pairs, and 31 lacked comparable coverage. The historical rule recovered the 159 repeats and two incomparable cases. Its paired 95% interval against ten times Pearson was [−1.472, 1.736] hits per manager. It found **zero of the 95 new entries**.

A post-evaluation [turnover audit](turnover.csv) matched those 95 against all covered 2024 positions by both issuer CIKs. Of these, 79 were already held at a lower ranking or outside the positive top ten. The other 16 had no corresponding covered position in the earlier report, across just three filers. All seven methods missed all 16. Two snapshots cannot establish when an investment started. The subset is small and concentrated.

### A sharp constraint on reusing earlier reports

Let a manager have $m_i$ still eligible names from last year's list and $u_i$ comparable entrants. At budget ten, any policy retaining every old name can recover at most $\min(u_i,10-m_i)$ entrants. This is attainable with perfect information by filling unused slots with entrants first. Summing the [manager counts](capacity.csv) gives a ceiling of **5 of 95**, despite 530 total slots. The remaining slots are concentrated at other managers.

More generally if at most $d$ old names may be dropped across all managers, the exact oracle maximum here is $\min(95,5+d)$. Each deletion frees at most one slot. Whenever an entrant is still missing after optimal filling, that manager has at least one retained name because each manager has at most ten entrants. Delete it and insert the entrant. Repeating proves attainability. Reaching 70 entrants, ten times Pearson's seven, would require replacing at least 65 old picks even with advance knowledge of every entrant. This bound applies to retention policies on these labels. It does not rule out recovery by unconstrained algorithms.

## Why use two reference groups?

Suppose a log return is $R_{it}=F_{s(i),t}+e_{it}$ with an unrestricted common additive sector path. Subtracting the median of a reference group in the same sector cancels the sector path exactly by translation equivariance. If two endpoints use the same independent reference median error $M$, their differences $e_i-M$ and $e_j-M$ have covariance $\operatorname{Var}(M)$ under independent finite-variance errors. Including endpoints in the reference changes this formula. The shared control in this experiment includes them.

With [two disjoint groups](PROTOCOL.md), neither containing either endpoint, independent issuer error histories imply independent differenced histories within each fixed orientation, conditional on fixed pre-period scales and roster. One side is a function of disjoint independent inputs from the other. Under the added assumption of within-month exchangeable outcome days, conditional on the driver, each orientation then satisfies the [fair-swap argument](../mandates/THEORY.md). Averaging the two evidence values preserves expectation one by linearity even though orientations reuse data. The statement concerns a specified null. Different loadings, shared subindustry shocks, time-varying volatility and selection can invalidate it. The observed losses show why eliminating a common factor alone cannot guarantee useful rankings.

## Reproduce

Install the [research dependencies](../../../requirements-research.txt). From the repository root, use the frozen files to regenerate the evaluation without network access.

```sh
python -m experiments.sector_evidence
python -m pytest -q tests/test_sector_split.py
```

[Full rebuild](PROTOCOL.md) · [Rank digest](freeze.json) · [Filing inputs](filings_inputs.json) · [Manager coverage](managers.csv) · [Matched rows](evidence.csv.gz) · [Ranking code](../../../experiments/sector_split.py) · [Evaluation code](../../../experiments/sector_evidence.py)
