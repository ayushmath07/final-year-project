# Finding corporate transfers without seeing the company names

**The simple share-ratio rule identified all eight eligible transfers in 36 first choices.** The more complicated test that learned the ratio on one group of managers and checked it on another identified seven. Ordinary correlation identified two, and the strongest correlation control identified six. This is evidence for recovering a narrow class of transactions from portfolio changes. It does not establish a tenfold gain, a forecast of deals, or a stock-price method for discovering hidden suppliers.

## What changed from the first study?

Every new listing in the [earlier experiment](../allotments/RESULTS.md) had a distributing parent in the candidate set. Here only eight of 36 securities had a documented eligible transfer. The new study also tests the reverse problem. When a company disappears, can we identify its acquirer by finding investors who gained the right number of shares in a surviving company?

We [registered the rules](https://github.com/ayushmath07/final-year-project/commit/aa095db) after examining anonymous cohort sizes and [published the predictions](https://github.com/ayushmath07/final-year-project/commit/c983285) before decoding names or collecting transaction confirmations. The second reporting quarter was new. The first overlaps the previous study. This is a new cohort from the same reporting system, with a single transition, shared managers and a single documentation review. It is not an independent market replication.

We matched 8,400 managers across the December 2025 and March 2026 [SEC 13F reports](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets). Among 24,873 security keys, 27 nearly disappeared and nine appeared by the [fixed coverage thresholds](PROTOCOL.md). We tested **151,776 pairs** against the same 4,216 continuing securities each time. Security keys can denote funds, share classes, new identifiers or depositary receipts. Filers can exercise [discretion over client holdings](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f). No company names, prices, matching terms or correlation coefficients entered the ratio scores.

For example, when Cadence Bank disappeared, we asked whether its former holders had gained roughly the same number of shares in another company for every Cadence share they reported. The most consistent answer across all candidates was 2.47494 shares of Huntington. The [actual agreement](https://www.sec.gov/Archives/edgar/data/49196/000114036126003083/ef20064500_8k.htm) specified 2.475. Trades and reporting changes can erase the pattern, and only a minority of portfolios need preserve it for a match to stand out.

## Equal investigation budgets

| Ranking rule | One per case, 36 checks | Three per case, 108 | Ten per case, 360 | Ten checks total |
|---|---:|---:|---:|---:|
| Split-group evidence, primary | 7 | 7 | 8 | 7 |
| Maximum count fitting one ratio | 8 | 8 | 8 | 8 |
| Absolute Pearson on changes | 2 | 2 | 3 | 0 |
| Pearson on signed log changes | 5 | 6 | 6 | 0 |
| Pearson on log positive increases | 6 | 6 | 6 | 3 |
| Pearson on untransformed final levels | 2 | 2 | 2 | 0 |
| Jaccard overlap | 6 | 6 | 6 | 2 |

All numbers are verified hits. For arrivals use the two current holdings instead of a change, so some controls coincide. Uniform selection would average 8/4,216 ≈ 0.0019 hits at one check per case. The simple rule achieved 8/36 verified precision and 8/8 coverage of eligible transfers at that budget. Its primary-budget advantage was 4× against raw Pearson and 1.33× against the strongest log control. Even an oracle cannot reach ten times either comparator given only eight targets. The split-group rule placed CyberArk's acquirer fourth. The pooled rule used all nine matching managers and ranked it first. The primary and simpler method were both fixed in advance. Choosing the better result here is exploratory.

The ten-check global comparison allows repeated origins. At the cutoff, three pairs tied with nine matching managers for two remaining slots. The registered hash ordering included CyberArk. Another ordering could give seven instead of eight hits. The strongest log control found three, so the registered result was 2.67×. A zero denominator against raw correlation gives no defined ratio. [Frozen orders](ranks.csv.gz) · [Budget tables](results.csv) · [Actual global lists](global.csv)

## Independent checks of the eight transfers

Each link opens an issuer disclosure. Terms show shares delivered per original share. Three deals also paid cash. The last row uses the parent as source and its distributed stock as recipient. The rank columns refer to the counterparty when starting with the disappearing or appearing security.

| Transfer | Terms | Managers fitting published terms within one share | Best fitted count | Best competing count | Split rank | Raw Pearson rank |
|---|---:|---:|---:|---:|---:|---:|
| [REV Group → Terex](https://www.sec.gov/Archives/edgar/data/97216/000114036126003269/ef20064508_8k.htm) | 0.9809 | 9 | 10 | 4 | 1 | 1 |
| [Cadence Bank → Huntington](https://www.sec.gov/Archives/edgar/data/49196/000114036126003083/ef20064500_8k.htm) | 2.475 | 19 | 21 | 4 | 1 | 57 |
| [CyberArk → Palo Alto Networks](https://www.sec.gov/Archives/edgar/data/1327567/000132756726000023/panw-20260731.htm) | 2.2005 | 8 | 9 | 5 | 4 | 142 |
| [New Gold → Coeur](https://www.sec.gov/Archives/edgar/data/800166/000127956926000229/ex991.pdf#page=1) | 0.4959 | 18 | 18 | 4 | 1 | 7 |
| [Comerica → Fifth Third](https://www.sec.gov/Archives/edgar/data/35527/000003552726000124/fitb-20251231.htm) | 1.8663 | 26 | 28 | 5 | 1 | 79 |
| [PotlatchDeltic → Rayonier](https://www.sec.gov/Archives/edgar/data/52827/000005282726000106/ryn-20260930.htm) | 1.8185 | 26 | 27 | 4 | 1 | 121 |
| [Civitas → SM Energy](https://www.sec.gov/Archives/edgar/data/893538/000089353826000147/sm-20260930.htm) | 1.45 | 21 | 23 | 5 | 1 | 1 |
| [Comcast → Versant](https://www.sec.gov/Archives/edgar/data/1166691/000095010326000079/dp239108_ex9901.htm) | 0.04 | 35 | 37 | 10 | 1 | 469 |

A post-evaluation [terms audit](audit.csv) found that the seven merger estimates differed from the published share ratios by less than 0.009% each. The Versant estimate differed by 2.67%. Even substituting the exact documented ratio into the count would leave every correct candidate ahead of its strongest rival. This last comparison uses labels and is diagnostic only.

## Which cases produced false alarms?

Twelve exit cases involved cash consideration without stock in the acquirer, including a contingent value right for TreeHouse. Eleven security changes reflected the same business, including the entry and exit sides of some changes. Three arrivals were two existing ETFs and an IPO. Two real transfers led outside the continuing universe. [Avidity distributed Atrium](https://www.sec.gov/Archives/edgar/data/2093101/000119312526077105/d14901d8k.htm) before its cash sale. The new security had zero prior matched filers. [Synovus holders received shares of a new Pinnacle entity](https://www.sec.gov/Archives/edgar/data/1115055/000111505526000002/pnfp-20260102.htm) with only 46 prior matched filers. No method could retrieve either under the 100-filer rule. Counting those transfers as well gives 8 of 10 for the simple rule.

The forced first choice produced 28 unsupported picks for pooled counts and 29 for split-group evidence. When we allowed the latter to abstain using its registered log threshold of 14.926, only Comerica–Fifth Third triggered. One correct alert and seven missed eligible transfers are insufficient to establish reliable precision. The source review classifies the documented event for each security. It cannot exclude every other relationship among those issuers. [All cases and source links](adjudication.csv) · [First choices and ranks](review.csv) · [Decoded keys](identities.csv)

## Mathematical result and its limits

In a model where holdings are permuted across managers except for a hidden subset that keeps its shares, counting exact matches is optimal when the conversion ratio is known and quantities are distinct. For 200 managers and 4,216 candidates, eight retained allocations yield 99.03% optimal first-choice power. One very large holding can drive raw Pearson's success below 4.51% on the same inputs. The resulting **22× bound belongs to the model**. The concentration check held for eight observed portfolios, none among the eight eligible transfers. It cannot explain the actual wins by itself. [Derivation and numerical limits](THEORY.md)

## Reproduce

From the repository root, install the [research dependencies](../../../requirements-research.txt). These commands check all archived rankings and regenerate the budget comparisons offline.

```sh
python -m experiments.conversion_evidence
python -m experiments.conversion_limit
python -m pytest -q tests/test_conversions.py
```

For a full rebuild use a separate checkout to preserve the original predictions. The [input manifest](inputs.json) checks the four downloaded files. The [frozen digest](freeze.json) identifies the original score archive. Independent rebuilds can differ at the byte level due to floating point and compression libraries. Verify rank and result agreement. The manually checked transaction labels are stored in adjudication.csv.

```sh
python -m experiments.conversion_inputs
python -m experiments.conversion_rank
python -m experiments.conversion_concentration
python -m experiments.conversion_decode
python -m experiments.conversion_evidence
python -m experiments.conversion_audit
```
