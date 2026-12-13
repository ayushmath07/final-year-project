# Can multiple indirect connections identify missing commercial links?

**The prespecified screen found 73 of 500 leads in later public subaward records.** Ordinary three-step path counting found 26 and a trained comparison found 58. The strongest alternative in the panel found 74. Prior history changes the interpretation substantially. Of the 73 confirmations, 41 had appeared in an earlier year. Using older records directly found 139. No 500-fold advantage is established.

[Pre-outcome lock](https://github.com/ayushmath07/final-year-project/commit/c1afd39) · [Protocol](PROTOCOL.md) · [All budgets and ties](budgets.csv) · [73 confirmations](confirmed.csv) · [Older history](history.csv) · [Group sensitivity](comparisons.csv)

## What the rankers saw

We obtained [USAspending](https://api.usaspending.gov/docs/endpoints) contract subawards for July through December 2020 and 2022 after committing the prediction hashes. We retained the largest 1,000 reported awards per month before upstream deduplication and eligibility checks. We grouped simple name aliases before computing the first-half network and excluding all pairs present in it. See the [earlier experiment](../contract_validation/README.md) for the name rule. Corporate families remain imperfectly resolved.

Each main method receives the same binary first-half graph. The two trained models also use outcomes from prior years for fitting. Each list covers the entire named candidate universe and fills every budget. H2 hits are unique ordered pairs within the year, counted once even with multiple awards. Absence is unresolved. A public subaward is evidence of an award relationship, not proof of completed payment. The test uses two fresh periods from the same reporting database. Revisions and earlier work on adjacent years limit independence and prevent a prospective interpretation.

| Year | Buyers | Vendors | Eligible pairs | Eligible H2 matches | Primary hits at 250 | Plain paths | Trained control |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 379 | 1,632 | 616,432 | 303 | 27 | 14 | 20 |
| 2022 | 518 | 2,527 | 1,305,686 | 640 | 46 | 12 | 38 |

The [original masked activity screen](../contract_flows/README.md) compared daily flows. This experiment uses the previous study's binary variant and intermediate counterparties. Its different information set precludes a direct comparison with a price or flow-only score. This report evaluates held-out discovery performance. No priority claim is made for the methods. Source for the new scoring variants remains private pending IP review.

## Results across equal review budgets

Each column heading gives the number of checks in **each** year. Counts sum the two years. The primary comparison was 250 each.

| Ranking | 50 | 100 | 250 | 500 | 1,000 |
|---|---:|---:|---:|---:|---:|
| Binary, primary | 22 | 36 | 73 | 103 | 129 |
| Three-step path count | 10 | 15 | 26 | 68 | 117 |
| Normalized L3 | 15 | 19 | 38 | 75 | 125 |
| Resource allocation | 6 | 10 | 35 | 54 | 81 |
| Degree product | 12 | 19 | 48 | 60 | 95 |
| Trained control | 12 | 26 | 58 | 93 | 139 |
| Extended learner | 21 | 32 | 61 | 91 | 129 |
| Both sides | 22 | 37 | 74 | 102 | 131 |
| Two removals | 28 | 48 | 68 | 87 | 97 |
| Trimmed matching | 26 | 38 | 73 | 95 | 129 |

The trained control uses histogram gradient boosting on degrees, degree product, three- and five-step counts, resource allocation, normalized paths, cosine and the primary score. The extended model adds six other measures. For 2020 we fitted on 2019. For 2022 we fitted on 2019 and 2021. These controls test the value of combining scores with historical labels. The primary and other untrained variants require no fitting. Normalized L3 follows the intermediate-degree weighting of [Kovács et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC6423278/).

The primary list contained 68 distinct normalized pairs across the two tests. One prime name accounted for 22 of the 73 hits. The observed difference over path count was +47. Group resampling of the fixed lists (10,000 draws, identifiers grouped across years) gives percentile ranges of +12 to +101 by buyer and +25 to +72 by vendor. Against the trained comparator the difference was +15, with ranges −5 to +45 by buyer and +1 to +29 by vendor. These do not account for both dependencies together, reranking, calendar effects or multiple testing. Against the both-sides score the difference was −1. Choice among variants after inspection is exploratory.

Ties can move the primary result from 73 to 74 and path count from 14 to 31. At the primary budget even a perfect 500 of 500 could yield at most 500/74 = 6.76 times the best observed count. The ceiling concerns this endpoint alone. This is not evidence of universal impossibility. At larger budgets the trained comparator overtook the primary.

## What if earlier relationships are excluded too?

After observing the main results we used every preceding half year available since January 2019. First we checked whether each hit predated the input window. Then we removed every older sampled pair before ranking and filled every slot again. The 2022 history includes the 2020 validation period, which was already past at that point. Historical depth differs across years. Earlier history and smaller transactions remain incomplete.

| Method | Hits before extra exclusions | Seen earlier | Hits after exclusions and refill |
|---|---:|---:|---:|
| Primary | 73 | 41 | 36 |
| Three-step paths | 26 | 16 | 10 |
| Normalized L3 | 38 | 22 | 16 |
| Degree product | 48 | 24 | 24 |
| Both sides | 74 | 42 | 36 |
| Trimmed matching | 73 | 36 | 41 |
| Most recent past half year, degree tiebreak | 139 | 139 | 24 |

The final row has additional historical information. Once past links are excluded, it reduces to degree product. The new comparison suggests testing the matching variant against the primary under exclusions defined in advance. Neither analysis establishes the actual start date of a relationship.

## Audit

Run `python -m experiments.check_partner_holdout` from the repository root. It recounts all 170 method/year/budget entries using coded first- and second-half pairs and frozen ordering, checks exclusions and verifies candidate counts and slot uniqueness. Coded IDs are local to each year and do not represent permanent company IDs. The tables are compressed CSVs. Only second-half pairs with names in the input roster can contribute. The named confirmation file gives the earliest matching record per selected primary hit. The audit verifies counts, not generation of unpublished scores or raw-to-coded identity resolution. Digest commitments in [LOCK.sha256](LOCK.sha256) apply to the original local files, not the coded public derivatives.

Cleaned H2 files before name normalization contained 4,206 records for 2020 and 4,880 for 2022. Their SHA256 digests were e56380ff2cfdcb5d3c33bc55ec6b9d8f62f356488cb3c0ac9453ebfd6863b216 and 2df32cf823d637317c1e6a47b6ac5022df3c374d92120ff264ddd396bf4e2a0a respectively.
