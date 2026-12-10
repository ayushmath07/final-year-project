# Screening twelve unfamiliar companies

Five company pairs had a direct commercial tie documented in the origin's annual filing. Four daily screens collectively proposed 292 distinct pairs. A uniform control added another 120. Three origins accounted for all five verifications. A single filing per origin left 407 pairs unresolved, and none explicitly contradicted a tie.

The [frozen protocol](PROTOCOL.md) and rankings were published at [0a11036](https://github.com/ayushmath07/final-year-project/commit/0a11036) before collecting evidence. Twelve of 346 eligible origins were selected by hash. Each had 674 possible counterparties in H2 2025 and ten review slots per method. The reviewer searched the [shuffled queue](blind_queue.csv) with selection method and rank hidden, reviewed the matching passages and committed the [decisions](adjudications.csv) at [c8f334b](https://github.com/ayushmath07/final-year-project/commit/c8f334b) before joining them to the method key.

| Method | Confirmed / 120 slots | Additional confirmed per ten versus Pearson | Paired 95% interval |
|---|---:|---:|---:|
| Pearson | 2 | Reference | |
| Spearman | 2 | 0.00 | [0.00, 0.00] |
| Shock response | 2 | 0.00 | [−0.25, +0.25] |
| 90/10 blend | 3 | +0.08 | [0.00, +0.25] |
| Uniform control | 0 | −0.17 | [−0.50, 0.00] |

Every method fell short of the prespecified switch threshold of one additional confirmation per ten and a paired interval above zero. Spearman and Pearson had the same counts at every origin, although they recovered different Merck partners. The zero-width interval reflects those observed counts across twelve origins. It gives no assurance of equal future performance. [Per-origin counts](hits_by_origin.csv) · [Full results](results.csv)

| Filing-confirmed relationship | Methods and ranks |
|---|---|
| Merck and AstraZeneca shared oncology commercialization revenue. Their August 2025 contract amendment changed payments for Koselugo. | Blend 1, Pearson 2, shock 4 |
| Merck earned royalties on Bristol Myers Squibb's sales of Reblozyl. | Spearman 2, Pearson 6 |
| Merck and Sanofi co-promoted Vaxelis through their vaccine partnership. | Spearman 9, blend 10 |
| W.W. Grainger named U.S. Bank entities as trustees on outstanding notes. | Blend 7 |
| Paramount Skydance paid Oracle $12 million for software services, support and licenses during the August–December successor period. | Shock 1 |

The Paramount screen spans a merger and a change of control. The disclosed payments verify the relationship during part of the window. The ranking cannot identify which news moved the stock. [Paramount filing, Note on related-party transactions](https://www.sec.gov/Archives/edgar/data/2041610/000204161026000011/psky-20251231.htm) · [Merck filing, Items 1 and 8](https://www.sec.gov/Archives/edgar/data/310158/000031015826000063/mrk-20251231.htm) · [Grainger filing, debt and indentures](https://www.sec.gov/Archives/edgar/data/277135/000027713526000011/gww-20251231.htm)

## What this audit measures

The panel uses historical returns and vendor ticker mappings. Enrollment excluded known participants in the named ledgers. The candidate roster still includes price charts collected for earlier supplier research. The experiment establishes that the ranking workflow can surface real, previously unlabeled commercial leads. The comparison is too sparse to establish the precision of any method for all commercial ties. Some verified relationships involve royalties or financial services, so the five span a broader category than physical supply contracts.

The search used aliases fixed for all candidates and the same annual filing for each origin's lists. In 24 of 412 pairs at least one alias appeared. References to competitors, financial investments and the Paramount tender offer did not qualify. Searching only an origin's filing misses unnamed vendors and records available from counterparties. Unresolved pairs remain open in the ledger. One reviewer made the decisions. A two-sided independently reviewed audit at a larger set of origins would address these limits. [Search aliases](aliases.csv) · [Mention counts](mention_counts.csv) · [Filing URLs and text hashes](filings.csv)

## Reproduction

Install `requirements-research.txt` and run these commands from the repository root. The first regenerates the frozen queue. The second downloads public filing text into the ignored research cache. The third regenerates alias counts and passage contexts. The final command uses the committed decisions and requires no network access.

```sh
python -m experiments.freeze_discovery_pilot
python -m experiments.discovery_filing_audit fetch
python -m experiments.discovery_filing_audit search
python -m experiments.discovery_filing_audit summarize
```
