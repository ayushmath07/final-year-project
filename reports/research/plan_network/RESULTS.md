# Can stock prices distinguish an employer's benefit-plan insurers?

**Stock prices alone recovered 20 documented links with the new four-state score and 21 with correlation.** Both methods used ten checks per employer and each found three links absent from the older records. The clearest predictive evidence came from the employer's own insurance history.

## What was measured

We froze the [protocol](PROTOCOL.md), [issuer list](issuers.csv), [seven carrier mappings](carriers.csv) and [predictions](ranks.csv.gz) in [commit d49afc6](https://github.com/ayushmath07/final-year-project/commit/d49afc6) before downloading the 2024 [Department of Labor annual schedules](https://www.dol.gov/agencies/ebsa/about-ebsa/our-activities/public-disclosure/foia/form-5500-datasets). The carrier choices were informed by 2022 frequencies and the availability of parent evidence. The two price screens used adjusted returns in 2023 with a 2022 market model. The four-state score tests how well patterns of joint returns in one half of 2023 predict the other half. It uses no correlation as a feature.

Of 338,559 Schedule A rows in the 2024 file, 222,560 passed the calendar, policy overlap and filing-date filters. Exact eligible sponsor identifiers matched 4,729 rows across 326 sponsors. The carrier EIN and NAIC screens matched 1,479 rows. Six failed the name check. We cross-checked all 1,473 accepted rows against 531 main reports, including sponsor EIN, plan dates and receipt by the end of 2025. All 1,414 accepted reference rows passed the corresponding check against 539 reports received in 2023. [Test coverage](coverage_2024.json) · [Identity audit](identity.json) · [Sponsor names and filing dates](main_2024.csv) · [Test evidence](records_2024.csv.gz)

Deduplication yielded **554 employer–carrier pairs across 274 of 462 potential sponsors**. Of these, 455 also appeared in 2022. The other 99 involve 74 employers. Those 99 may include earlier policies, reporting differences or gaps in the selected entities. The test concerns an employer's sponsored plans and seven specific insurance subsidiaries. Other providers, related entities with different tax identifiers and noncalendar plans are unverified. The test keeps all 462 employers in the budget. The shares and records represent later snapshots with possible revisions. A held-out label source is distinct from a wholly unseen universe of stocks.

## Full market

Each employer has 468 alternatives. The reference column gives the expected hit count if whole sets of insurer labels moved randomly among employers while rankings stayed fixed. This preserves the number of times each carrier was proposed and its overall prevalence.

| Checks per employer | Total checks | Four-state hits | Pearson hits | Uniform mean | Permuted mean, four-state / Pearson |
|---:|---:|---:|---:|---:|---:|
| 1 | 462 | 1 | 1 | 1.18 | 0.83 / 0.83 |
| 3 | 1,386 | 5 | 5 | 3.55 | 4.03 / 4.79 |
| 10 | 4,620 | 20 | 21 | 11.84 | 17.47 / 20.18 |

The top-ten difference was −0.0022 hits per employer with a paired 95% bootstrap interval of [−0.0238, +0.0195]. The full lists contained 105 instances of the seven insurers for the four-state score and 116 for Pearson. Even when 21 exceeds the uniform expectation of 11.84, most of that gap can be explained by which insurers appear frequently in rankings. Under whole-profile permutation the standard deviations were 3.77 and 4.07 hits respectively. The reference is descriptive. [All budgets](results.csv) · [Per-carrier results](by_provider.csv) · [Paired differences](differences.csv)

## Give every method the seven insurer identities

| Method | First choice | First choice absent in 2022 | Top three | Top three absent in 2022 |
|---|---:|---:|---:|---:|
| Four-state return score | 74 | 8 | 243 | 39 |
| Absolute market-adjusted Pearson | 67 | 11 | 226 | 38 |
| Prior frequency among other employer folds | 143 | 22 | 347 | 57 |
| Transfer from 25 price-similar employers | 120 | 24 | 343 | 59 |
| Own prior insurers first | 242 | 8 | 477 | 52 |
| Uniform expectation, all covered links | 79.14 | | 237.43 | |
| Maximum possible, all covered links | 274 | | 525 | |

In the primary one-check comparison, the four-state method exceeded Pearson by 1.52 percentage points [−2.38, +5.41]. Using price neighbors lost 4.98 points [−7.79, −2.16] relative to frequency. The historical frequency method put MetLife first for every employer. Prioritizing the employer's own previous insurers achieved 242 hits, 234 of which were already in the reference set. The advantage largely concerns recurring arrangements. Shared carriers and common shocks limit the independence of employer-level resamples.

## A misleading tenfold gain

A fixed list of the seven covered insurers and three arbitrary noninsurers would recover all 554 covered relationships in ten slots per employer. That is 26.38 times the market Pearson count with no employer-specific inference. The apparent gain comes from knowing which seven companies the benchmark can verify. It cannot support the research objective. With one review among the seven, even an oracle can recover only 274 links, or 4.09 times the restricted Pearson count.

We derived an information bound to distinguish these cases. On the empirical 2024 profile distribution, the best fixed first choice achieves 143 hits. Matching the previous-insurer method's 242 hits requires at least 0.51227 bits of mutual information per decision about the employer's coverage profile. Achieving the price scores' hit counts requires no positive lower bound. This concerns information required for a performance target. It does not measure the information contained in the stock market. [Derivation and numerical certificates](LIMITS.md)

## Reproduce

With the [research dependencies](../../../requirements-research.txt), use the frozen ranks and records offline. The archive includes corporate names and filing references and omits participant information.

~~~sh
python -m experiments.plan_evidence
python -m experiments.plan_information
python -m pytest -q tests/test_plan_network.py
~~~

For a rebuild, first retrieve the exact [bulk adjusted price snapshot](../large_network/DATA.md). Source manifests pin the [reference](reference_inputs.json) and [test](test_inputs.json) downloads by digest. DOL Latest files and the filing mirror can change. The input script rejects changed downloads against the archived manifests. Preserve the Git freeze when comparing versions.

~~~sh
python -m experiments.plan_inputs reference
python -m experiments.plan_network
python -m experiments.plan_inputs test
python -m experiments.plan_evidence --extract
python -m experiments.plan_identity --download
python -m experiments.plan_information
~~~
