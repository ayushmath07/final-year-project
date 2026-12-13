# How much can a revised screen recover after removing earlier pairs?

We froze predictions at [e250290](https://github.com/ayushmath07/final-year-project/commit/e250290) before retrieving the January–June 2020 validation cohort. The new experiment uses the published [masked-flow study](../contract_flows/README.md) and [absent-pair benchmark](../flow_novel/README.md) at phase-b 9ddb3630 as its starting point. See the [protocol](PROTOCOL.md) and [Indian market check](INDIA.md).

## Evidence

The [USAspending API](https://api.usaspending.gov/docs/endpoints) returned 12,000 input rows for 2019 and 6,000 validation rows for the next six months. The upstream contract_flows module retained 6,893 and 4,323 records respectively. Among 619 buyer and 2,726 vendor identifiers, 1,683,699 nonself pairs remained after excluding all observed 2019 pairs. Of those, 344 matched sampled future subawards. Unmatched pairs remain unverified. The validation file SHA256 is 230dc0fb9846c154c9840c8d816cb098e3ee20dd79400075e1a247a332aec31c.

| Method | 50 checks | 100 checks | 250 checks |
|---|---:|---:|---:|
| Revised screen, fixed primary | 3 | 3 | 10 |
| Binary variant | 2 | 4 | 13 |
| Resource allocation | 2 | 6 | 10 |
| Three-step path count | 2 | 3 | 6 |
| Original daily recurrence | 0 | 0 | 3 |
| Active-day product | 0 | 0 | 1 |
| Absolute Pearson | 0 | 0 | 0 |

Every list was refilled after exclusions. Graph methods observe prior partnerships, while daily controls observe marginal totals. Ten versus six is a 1.67× observed comparison. A 10,000-draw buyer-identifier bootstrap of the fixed-list hit difference gave a 95% percentile range of −3 to +10. Only 14 buyer identifiers occurred in the union of these two lists. The ten matches spanned six buyer IDs and three recorded prime names. Shared ownership, common calendar effects, revisions and sparse samples limit inference. The binary alternative was evaluated alongside the primary method and cannot be relabeled the primary after seeing the results.

A post hoc sensitivity test replaced identifiers with uppercased alphanumeric name tokens, stripping a leading or trailing THE and a common corporate suffix, dropping self pairs and rebuilding the entire roster and every ranking. It yielded 13 for the revised screen, 11 for path count and 15 for resource allocation. Name normalization can merge unrelated firms or miss common ownership. All variant counts at 250 checks are in [identifier results](scores.csv) and [name results](legal.csv). Only the 2019 column in the identifier test was held out. Columns use activity year, followed by six months of outcomes. Counts in 2021, 2023 and 2025 informed method choices.

## Limit on multiplicative claims

For a budget of K distinct reviews with B confirmed hits by a comparator and P available positives, an oracle's hit multiplier is at most min(K,P)/B for B positive. Against the resource allocation baseline here even a perfect ranking could reach only 25× at 250. For B zero the ratio is undefined. This limits this endpoint and budget. It does not establish a universal performance limit. The study provides no 500× result.

The public artifacts record aggregate results and hashes. The revised method implementation and complete predictions remain local pending intellectual-property review, so these materials alone cannot support independent replication of the private variants. Prior records are reused only for development. The holdout is retrospective within the same reporting system. A pair missing in 2019 can still have earlier business dealings.
