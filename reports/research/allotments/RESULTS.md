# A transfer can leave a more specific trace than a price move

**Ten first choices, ten verified distributing companies.** For every qualifying new index listing we ranked 492 to 498 possible parents using the numbers of shares reported by investment managers. Each actual parent ranked first. Stock-return correlation placed the closest correct parent at rank 80. Correlation on log share counts found seven parents on its first try. A simple count of matching ratios tied our more elaborate rule.

This is a positive control for a particular kind of corporate link. The method reconstructs a completed distribution from its downstream effects on share ownership. The transactions were publicly documented and the names were recognizable. No price-only discovery claim follows from this result.

## Design and results

We [published all 4,948 scores and ranks](https://github.com/ayushmath07/final-year-project/commit/5362668) before gathering the issuer confirmations below. The [cohort](coverage.csv) includes every index admission from January 2023 to June 2026 with an archived price series starting within 90 calendar days before or on admission. All ten proved to be distributions. Each ranking used the first reporting quarter ending on or after admission, covering 6,854 to 8,857 original reporting filers per period. These are retrospective windows. Two parents occurred twice. The ten cases are neither a random sample of all listings nor ten independent tests of future performance.

The rule learns a common share ratio in one group of filers. It checks whether that ratio predicts counts within one share in the other group, giving more weight to matches that are hard to obtain by reassigning similarly sized positions. It then swaps the groups. No correlation enters that score. The test uses the same candidate lists for each method. The price controls use 63 daily returns after admission. The ledger controls use the same share reports as our method. [Protocol](PROTOCOL.md) · [Model and proof](THEORY.md) · [Source manifest](inputs.json)

| Correct parent within each budget | 1 each | 3 each | 10 each |
|---|---:|---:|---:|
| Ratio learned and tested on separate filers | 10 | 10 | 10 |
| Maximum matching count, all filers pooled | 10 | 10 | 10 |
| Absolute Pearson on adjusted daily log returns | 0 | 0 | 0 |
| Absolute Pearson after subtracting SPY returns | 0 | 0 | 0 |
| Absolute Pearson on reported share counts | 6 | 7 | 7 |
| Absolute Pearson on log(1 + shares) | 7 | 9 | 10 |
| Fraction of owners in common, Jaccard | 6 | 7 | 8 |

A uniform first pick would average 0.0202 hits in ten checks. Dividing by zero price hits gives no defined multiple. Against seven first-choice hits from the stronger same-input correlation control, even perfect ranking yields only 10/7 ≈ 1.43× on this cohort. The mathematical test offers a conditional interpretation of its score. Its extra complexity has no demonstrated ranking benefit here. [All budgets](results.csv) · [Recompute the comparison](../../../experiments/allotment_evidence.py)

## Check each transaction

The first column links to the issuer's report. The parent ranked first for our score and the pooled count in every row. The terms are new shares per original parent share. The estimate uses pooled counts after the distribution.

| Entrant | Parent | Terms | Estimated ratio | Price rank | Log-count rank |
|---|---|---:|---:|---:|---:|
| [GE HealthCare](https://investor.gehealthcare.com/static-files/94bb183f-27f5-425a-adce-bb71fc9c0216#page=2) | GE | 1/3 | 30777/92332 | 204 | 1 |
| [Fortrea](https://ir.labcorp.com/static-files/88f9d52c-5b36-41a0-a6fb-0c6e323af370#page=2) | Labcorp | 1 | 1 | 401 | 1 |
| [Veralto](https://investors.danaher.com/2023-09-30-Danaher-Corporation-Completes-Separation-of-Veralto-Corporation?asPDF=#page=1) | Danaher | 1/3 | 1/3 | 293 | 2 |
| [Solventum](https://www.sec.gov/Archives/edgar/data/66740/000162828024014795/mmm-20240331.htm) | 3M | 1/4 | 1/4 | 359 | 2 |
| [GE Vernova](https://www.sec.gov/Archives/edgar/data/40545/000004054524000166/ge-20240621.htm) | GE | 1/4 | 115/462 | 146 | 1 |
| [Amentum](https://www.sec.gov/Archives/edgar/data/52988/000162828026075495/jec-20261002.htm) | Jacobs | 1 | 1 | 98 | 1 |
| [Solstice](https://www.sec.gov/Archives/edgar/data/2064953/000206495326000100/sols-20260930.htm) | Honeywell | 1/4 | 1/4 | 472 | 7 |
| [Qnity](https://www.sec.gov/Archives/edgar/data/1666700/000119312525261601/d70409dex991.htm) | DuPont | 1/2 | 1/2 | 119 | 1 |
| [FedEx Freight](https://www.sec.gov/Archives/edgar/data/1048911/000104891126000131/fdx-20260930.htm) | FedEx | 1/2 | 1/2 | 80 | 1 |
| [Honeywell Aerospace](https://www.sec.gov/Archives/edgar/data/773840/000077384026000124/hon-20260630.htm) | Honeywell | 1/2 | 1 | 111 | 1 |

The pooled ratio equals the original distribution terms in seven cases. Honeywell also halved the number of continuing parent shares through a reverse split immediately after the Aerospace distribution. One new share for two old shares therefore becomes one new share per continuing share. Eight estimates equal the effective ratio. All ten are within 0.44% relative error of the effective terms, a descriptive comparison made after evaluation. Jacobs distributed a company that subsequently merged with Amentum in the same transaction. [Dated labels](distributions.csv) · [Every matched rank and estimate](verification.csv)

## What two wrong parents revealed

After evaluating the primary rankings, we checked the model-based threshold of log(4,948 / 0.05) ≈ 11.50. Twelve pairs exceeded it. Ten were the distributing parents. The other two were direct-parent errors, both involving businesses with shared corporate ancestry.

* GE Vernova versus GE HealthCare scored 40.97. Dividing GE's two distribution factors gives (1/4)/(1/3) = 3/4. The pooled estimate was exactly 3/4. Among 893 managers with at least 20 of each of the three stocks, 58 fit that ratio within one share and 27 fit all three pairwise constraints.
* Qnity versus Corteva scored 14.04. In 2019, [Corteva received a one-for-three distribution](https://www.sec.gov/Archives/edgar/data/1755672/000175567219000014/corteva-630201910xquse.htm) and the continuing [DuPont parent underwent a one-for-three reverse split](https://www.sec.gov/Archives/edgar/data/1666700/000166670019000065/dupont2q1963019.htm). For unchanged holders, the later Qnity distribution implies 1/2 against Corteva. The estimated ratio was 211/423 ≈ 0.499. Among 730 managers holding at least 20 of each, 28 fit the sibling ratio and 23 fit all three constraints.

These are exploratory [three-company checks](family.csv). They cannot establish that any particular manager held continuously. **A common ancestor can produce a strong ratio without a direct distribution between the two endpoints.** The mathematical null tests fine count matching, so treating its threshold as a guarantee about legal parentage would be incorrect.

## Reproduction

Install [research dependencies](../../../requirements-research.txt) and run from the repository root. The first two commands verify the archived evaluation offline.

```sh
python -m experiments.allotment_evidence
python -m pytest -q tests/test_allotment.py
```

To rebuild scores and the subsequent three-company audit, provide the [archived prices and membership](../large_network/DATA.md) matching [these digests](freeze.json). The download script checks the mirrored filings and dated snapshots against the stored manifest. Refreshes to upstream data or numerical library changes may change file hashes. Preserve the archived ranking separately when rebuilding.

```sh
python -m experiments.allotment_inputs
python -m experiments.allotment_rank
python -m experiments.allotment_evidence
python -m experiments.allotment_family
```
