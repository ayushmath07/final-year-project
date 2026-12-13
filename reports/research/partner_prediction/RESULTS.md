# Can we find partners missing from a year of contracts?

**In 200 checks we found five pairs that appeared together in the following six months.** Ordinary daily correlation and the earlier daily-total method found zero. Correlation using the same historical partner lists found two. A rule based on shared awards found nine. The primary method therefore beat the first two comparisons, but its absolute yield was low and a tenfold ratio over zero is undefined.

**The most useful finding was an identity problem.** In four of our five hits, the same company name had already appeared with the partner under another registration. If a company has several registrations, it can look like several independent sources of evidence. Combining registrations creates a second risk. It can connect pieces of the network that never meet under the same registration. We derived [sharp mathematical bounds](THEORY.md) for the number of supported paths under a specified range of possible identities.

[Predictions saved before validation](https://github.com/ayushmath07/final-year-project/commit/453da813caa86ca633f0e3b2d76b35ebb629ca8b) · [Protocol](PROTOCOL.md) · [Counts by cohort](results.csv) · [Pooled results](pooled.csv) · [Individual checks](checks.csv.gz)

## How the test works

The [cross-branch evaluation](TRANSFER.md) applies the same rule to three additional coded networks. It also documents which historical periods the two studies share.

The [earlier experiment](../contract_flows/README.md) found 223 later subcontracts in 500 checks. Of those, 219 were already visible in the activity year when the hidden partners were revealed. The [first analysis of pairs absent from that year](../flow_novel/README.md) highlighted simple three-step paths as a stronger comparison. We used the existing 2021, 2023 and 2025 panels to develop a new rule and tested it on two different historical periods.

For a buyer and vendor with no sampled contract together, look for another buyer that used both a supplier of the original buyer and the candidate vendor. This provides a three-step route. Count these routes and the pairs of routes that have **no intermediate buyer or vendor in common**. Two disjoint routes mean a connection survives the loss of any one intermediary within this graph. Give a modest preference to firms with more active partners. The score uses only a binary historical graph. The [derivation](THEORY.md) covers the counting identity, the exact failure condition, a zero-correlation example and the limits of predicting future edges. No evidence establishes that a three-step route causes a contract.

We used the [USAspending API](https://api.usaspending.gov/docs/endpoints), historical input cohorts from 2017 and 2019, and separate verification records from the first six months of 2018 and 2020. Both windows use the top ten pages of 100 reported contract subawards per month before cleaning. Earlier public records can be revised. Input and validation years are disjoint, but the source and some registered entities recur. They are retrospective holdouts from one system.

| Activity → evidence | Buyers × vendors | Recorded pairs removed | Eligible after self exclusions | Later records | Eligible later pairs |
|---|---:|---:|---:|---:|---:|
| 2017 → H1 2018 | 626 × 2,699 | 3,290 | 1,686,089 | 2,353 | 306 |
| 2019 → H1 2020 | 619 × 2,726 | 3,499 | 1,683,699 | 4,323 | 344 |

Only 650 of 3,369,788 eligible pair-year opportunities had a later recorded match. Predictions were [frozen](freeze.json) before downloading either verification file. We counted each ordered pair once per cohort. A new appearance in the sample can reflect coverage, the monthly threshold, a registration change or earlier business outside the year. A zero means no qualifying evidence in this sample.

## Results at fixed budgets

The primary budget is 100 checks per cohort, or **200 total**. Other columns give nested secondary budgets. These counts cannot be added.

| Method | 100 total | 200 total | 500 total | 1,000 total |
|---|---:|---:|---:|---:|
| Proposed route and disjoint-pair score | 4 | **5** | 11 | 33 |
| Same formula with single routes only | 4 | 4 | 14 | 32 |
| Routes plus disjoint pairs without degree weighting | 2 | 8 | 16 | 30 |
| Disjoint pairs alone | 2 | 7 | 16 | 28 |
| Three-step routes alone | 6 | 8 | 15 | 25 |
| Inverse-degree route weights | 4 | 8 | 17 | 34 |
| Historical degree product | 1 | 6 | 11 | 23 |
| Buyer similarity by Jaccard index | 0 | 1 | 6 | 16 |
| Buyer similarity by absolute Pearson | 1 | 2 | 6 | 13 |
| Paths weighted by record counts | 1 | 4 | 8 | 15 |
| Shared-award votes | 5 | 9 | 10 | 16 |
| Prior daily repeat method | 0 | 0 | 3 | 4 |
| Daily absolute Pearson, rounded amounts | 0 | 0 | 0 | 0 |
| Daily absolute Pearson, original amounts | 0 | 0 | 0 | 0 |
| Daily log Pearson | 0 | 0 | 0 | 0 |
| Log Pearson prioritizing three shared days | 0 | 1 | 2 | 6 |
| Log Pearson prioritizing five shared days | 0 | 1 | 2 | 2 |
| Active-day product | 0 | 0 | 1 | 8 |
| Days in common | 0 | 0 | 1 | 5 |

The primary five hits came from three buyers and five vendors, three hits in the first period and two in the second. Each had one later record. Their absolute correlations on rounded daily award totals ranged from 0.00118 to 0.01345. These numbers concern reported award activity. They do not measure stock-return correlation or exact statistical independence.

All 2,183 and 1,719 pairs tied at the two raw Pearson cutoffs had no matches. [Randomizing those ties](tie_law.csv) therefore cannot rescue that comparison. Other cutoff orders give four to five primary hits for our method, with mean 4.25. Shared-award votes give nine to eleven under any cutoff ordering. They have award identifiers as extra information. Inverse-degree paths need only the same graph and found eight without tie uncertainty. At 1,000 reviews we recovered 33, or 3.3%, including nine from a single buyer. The strongest graph control found 34. A difference of one or two hits with these dependencies cannot establish a stable advantage.

## Why identity changes the answer

The prespecified audit checked every historical nonblank spelling of each endpoint against its partner's earlier counterparties after capitalization and whitespace normalization. Of 200 proposed checks, 114 had a name match under a different ID. This includes four of the five subsequent matches. A shared name is a warning about possible duplication. It cannot prove common ownership.

The following analyses were devised **after validation**. We reranked all eligible pairs and refilled every review slot. They retain the original UEI-level scoring unless stated otherwise. [Full sensitivity tables](stress.csv) · [Proposed checks and supporting records](reviewed.csv)

| Eligibility rule | Candidates | Eligible later pairs | Proposed / 200 | Daily Pearson | Buyer Pearson | Single-route version |
|---|---:|---:|---:|---:|---:|---:|
| Original | 3,369,788 | 650 | 5 | 0 | 2 | 4 |
| Remove direct name overlaps | 3,336,702 | 535 | 9 | 0 | 1 | 9 |
| Remove connected name overlaps | 3,312,066 | 501 | 10 | 0 | 1 | 10 |
| Both active on five or more days | 65,714 | 105 | 5 | 0 | 9 | 4 |
| No shared active day | 3,227,080 | 492 | 11 | 1 | 2 | 9 |
| No shared day or connected name overlap | 3,180,345 | 407 | 5 | 1 | 1 | 5 |

The apparent 11-to-1 difference with no common day includes six name warnings. Removing connected overlaps as well gives five versus one. A degree-product rule found eight in this restricted comparison. No common day implies a zero uncentered dot product. Centering gives a nonzero correlation whose magnitude factors into separate activity measures, as [shown algebraically](THEORY.md). The repeat and shared-day scores are constant at zero on this subset, so we omit their arbitrary tie orders.

### Rebuilding the network

We connected historical IDs to all their nonblank historical names across both roles, uppercasing and removing non-alphanumeric characters. Each connected component became a tentative group. This linkage can join different firms and miss affiliates. The definition uses no future names. We excluded self and previously linked group pairs, recomputed every score and credited at most one later observation per group pair using IDs observed in their original roles. This changes both the opportunity set and the unit of investigation. The 2,415,492 remaining group-pair opportunities had 494 later matches.

We compared two ways to count routes. **Merge first** permits a route to enter one registration and exit a different registration in the same group. **Follow original IDs first** demands an actual uninterrupted route, then treats all routes through the same intermediate group pair as one. For fixed groups, these are the largest and smallest possible witness counts under the [identity model](THEORY.md). The lower count is labeled `projected` in the tables.

| Group-level method | 100 total | 200 total | 500 total | 1,000 total |
|---|---:|---:|---:|---:|
| Follow original IDs first | 9 | 10 | 21 | 42 |
| Merge first | 8 | 11 | 18 | 30 |
| Single routes with degree weighting | 7 | 12 | 19 | 27 |
| Inverse-degree routes | 7 | 10 | 21 | 35 |
| Buyer Pearson | 2 | 4 | 8 | 12 |
| Daily Pearson | 0 | 0 | 0 | 0 |

Among 58,126 candidate group pairs with an uninterrupted route, 194 appeared later (0.334%). Among 124,898 with a route only after switching registrations, 84 appeared later (0.067%). The remaining 2,232,468 without even a merged route included 216 later matches (0.0097%). The two-disjoint-route comparison similarly gave 56/2,495 with uninterrupted support versus 41/9,619 requiring a switch. These are unadjusted cohort counts. Differences in partner activity or group size could explain the rates.

At 500 checks per cohort, preserving original routes found 20 and 22. The merged rule found 15 in each. The lists shared 21 correct pairs across both periods. At the smaller 100-per-cohort budget preserving routes lost by one. This is a new exploratory hypothesis. It requires independent testing before a claim about performance. [Bounds](group_bounds.csv) · [Group results](group_results.csv) · [Mapping](group_ids.csv.gz) · [All group checks](group_checks.csv.gz)

## Reproduce

Install the repository's research requirements. From the project root run the following commands on the archived tables. The first recomputes all 19 rankings and verifies each stored score, identifier and tie order. The remaining scripts regenerate the validation and sensitivity tables.

```sh
python -m experiments.partner_rank --replay
python -m experiments.partner_evidence
python -m experiments.partner_stress
python -m experiments.partner_groups
python -m pytest -q tests/test_partner_prediction.py
```

For a new extraction use a separate copy with an empty study output directory and a separate cache. Run `python -m experiments.partner_rank --activity` and `python -m experiments.partner_rank --freeze` first. Record the new hashes before running `python -m experiments.partner_rank --outcomes`. The publication uses the locked historical snapshot. The service can revise and reorder records. [Sampling and exclusion rules](PROTOCOL.md) · [Earlier data guide](../contract_flows/REPRODUCE.md)

The strongest conclusion is about what the graph can support under inconsistent identities. Disjoint routes guarantee resilience to one intermediary failure within the specified graph. They neither establish a direct relationship nor prove how financial shocks travel. This study leaves the tenfold commercial discovery objective open.
