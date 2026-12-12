# Recovering fuel suppliers from physical measurements

**The strongest signal came from what the plants burned.** In a test on 245 plants, the proposed score identified a verified supplier on the first try for 101 plants. Correlation of quarterly production and consumption succeeded for 14. When correlation also had access to measurements of coal composition and a supplier size adjustment, it succeeded for 95. A simpler non-correlation matching rule succeeded for 105. This test shows that physical measurements carry information about supply links. It leaves the additional value of our particular formula uncertain.

## How we kept the answers separate

We [published all rankings](https://github.com/ayushmath07/final-year-project/commit/238c41e) before downloading the [2025 annual EIA survey](https://www.eia.gov/electricity/data/eia923/). The method used 2022–2024 boiler measurements of heat per ton, sulfur and ash. For each group of target plants we constructed every mine's reference profile from the other four groups' receipts. No plant's purchase records entered its own composition model or supplier roster. A separate history comparison deliberately used past purchases. We fitted settings on 2022 deliveries using 2019–2021 inputs. Some sites repeat across periods, and the survey snapshots contain retrospective revisions. This tests a previously unscored year on a familiar network. [Protocol](PROTOCOL.md) · [Mathematics and development choices](METHOD.md) · [Data checksums](sources.json)

The main score asks how much harder it would be to explain a boiler's measurements if one potential supplier disappeared. A close match counts for less if many mines supply similar coal. The simple matching comparison uses the same measurements, width and size adjustment without discounting competing explanations.

## What the 2025 records showed

The [shipment archive](shipment_source.json) yielded 5,007 identified mine–plant–month observations, covering 626 distinct links between 197 plants and 181 mines. Of those links, 597 involved an enrolled buyer and 407 were in a candidate list. The rankings covered 20,098 pairs between 245 plants and 91 candidate mines, with 75–89 candidates per plant. Only 152 plants had any covered positive. We charged each method for reviewing all 245 plants, including the 93 without a covered supplier.

| Method | First choice, 245 checks | Top ten, 2,450 checks | First observed links in top ten |
|---|---:|---:|---:|
| Proposed removal score | 101 | 349 | 14 |
| Simple size-weighted similarity | 105 | 346 | 13 |
| Size-weighted correlation of composition histograms | 95 | 335 | 10 |
| Correlation of composition histograms | 92 | 338 | 11 |
| Absolute correlation of production and consumption | 14 | 79 | 4 |
| Largest external supplier | 60 | 222 | 8 |
| Prior purchases with access to buyer records | 142 | 375 | 0 |
| Maximum covered hits at the budget | 152 | 407 | 18 |

The last row gives separate ceilings per column. The top-ten removal score recovered 349 of 407 covered links (85.7%) and 349 of 626 identified nationwide links (55.8%). Each set of ten choices contained 1.42 documented suppliers on average. Missing IDs, inactive buyers and suppliers outside the roster limit recovery. A missed or undocumented pair does not establish the absence of trade.

**How much came from a new relationship?** Of 54 pairs first observed in 2025 relative to 2014–2024, 51 involved an enrolled buyer and 18 survived candidate selection. Our top tens recovered 14 of the 18, spread across 13 plants and nine mines. That is 14 of 54 across the full survey. Only one of the 101 first-choice successes was first observed. Reports can miss earlier transactions. The 14 therefore measure first appearances in the identified records. [Pair-level evidence](evidence_2025.csv) · [Complete results](results_2025.csv)

## What the comparisons support

* In development the selected score reached 127 first-choice hits against 10 for volume correlation (12.7×). On the unseen 2025 deliveries this dropped to 101 versus 14 (7.21×). At ten per plant it was 349 versus 79 (4.42×). The quality score observes additional physical information. The first-choice paired interval for the proposed hit rate minus ten times the volume correlation hit rate was −0.478 to +0.118 per plant. A tenfold gain was not established.
* Relative to size-adjusted histogram correlation the ratio was 1.06× at one check per plant. The first-choice difference was +2.45 percentage points with a paired 95% interval of −0.82 to +6.12. At ten checks the difference was +0.057 hits per plant [+0.016, +0.102]. With this comparator, even perfect predictions could reach only 152/95 = 1.60× at one check and 407/335 = 1.21× at ten.
* Removing the competition adjustment improved first choices by four and lost three top-ten hits. The proposed score's first-choice difference against simple size-weighted similarity was −1.63 percentage points [−3.27, −0.41]. For top tens the difference was +0.012 hits per plant [−0.016, +0.045]. The simpler rule also had more first-place successes in development (132 versus 127). This undermines a claim that our competition adjustment consistently helps.
* Excluding hits from the most frequently recovered mine across methods, MSHA 4801353, left 68 first-choice successes for both non-correlation methods, 64 for weighted histogram correlation and 14 for volume correlation. The primary score's first-place hits involved 28 distinct mines. Paired intervals resample plants and can understate uncertainty when buyers share suppliers or corporate owners. Comparisons are descriptive and intervals are unadjusted for multiple methods.

Physical coal deliveries can occur inside a corporate group. The rankings describe site-level deliveries, with no inference that listed companies signed independent contracts or that an investor could recover the same information from stock returns. A continuing challenge is to find independent characteristics with comparable specificity for listed companies.

## Reproduce

Install [research dependencies](../../../requirements-research.txt). The first two commands check frozen orders and compute results offline. Development results are [archived separately](results_2022.csv). The final two commands rebuild the rankings from the archived input tables.

~~~sh
python -m experiments.fuel_signature_evidence evaluate
python -m pytest -q tests/test_fuel_signatures.py
python -m experiments.fuel_signatures 2022
python -m experiments.fuel_signatures 2025
~~~

The freeze uses byte hashes of compressed tables. Rebuilding can alter bytes across library versions. Compare original files in Git and run the offline audit before regenerating. To recreate inputs from source, follow the [historical fuel instructions](../fuel_network/RESULTS.md#reproduce), then run the following.

~~~sh
python -m experiments.fuel_assays
python -m experiments.fuel_signatures 2022 --grid
python -m experiments.fuel_signature_evidence download
python -m experiments.fuel_signature_evidence extract
~~~

The official 2025 file can move into EIA's archive. Verify the original [source digest](shipment_source.json) when using another location. The 2025 outcome data play no role in the scoring module.
