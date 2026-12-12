# Do separate sector controls reveal a manager's distinctive holdings?

This is a chronological follow-up to the [June 2024 study](../mandates/RESULTS.md). The earlier sector diagnostic motivated the design. June 2025 holdings are unopened when the ranks are published. Issuers can recur and the price archive has been used for other questions. This tests fresh labels on a related population. It is a retrospective reconstruction using end-of-period constituents.

## Primary question

Can the split-sector paired score recover more of a manager's ten largest positive overweights than absolute market-adjusted Pearson, given ten checks per manager? Report hits and paired differences against one and ten times Pearson. Also compare with a Pearson control receiving the same split-sector inputs. A tenfold claim requires a positive lower 95% paired manager bootstrap endpoint against ten times both controls and evidence beyond manager-independent popularity. These descriptive intervals assume exchangeability of managers and may understate dependence. A zero denominator cannot establish a ratio.

## Inputs and scores

Apply the [earlier issuer and price rules](../mandates/PROTOCOL.md) with [June 30, 2025 snapshots](roster_inputs.json), 2023 calibration and July 1, 2024 through June 30, 2025 evaluation. Score all ordered nonself pairs before accessing the SEC data. Use alphabetical ticker tie breaks. Use the first share class alphabetically for prices and sector, aggregate all class weights by CIK. Every score uses the same candidate set.

1. For each GICS sector, order eligible issuers by the SHA-256 digest of their ticker, assigning folds 0 through 3 cyclically. For a potential manager and a potential position, exclude both endpoint folds. Take the two lowest remaining fold numbers, and use each allocation of these two distinct reference folds to the two endpoints.
2. On each SPY session subtract the daily median log return of the endpoint's sector in its reference fold from that endpoint's log return. Divide by the endpoint's own 2023 log return standard deviation (population convention), then clip at ±8. No Pearson coefficient, market regression or holding information enters this score.
3. Apply the [four paired assignment paths](../mandates/THEORY.md) to those differences, using the candidate as driver. Each path uses one orientation of the two reference groups for the full history. Average evidence over both orientations and the four paths before taking the log. The matched Pearson control averages the two absolute correlations.
4. Include an overlapping control that subtracts the median of the entire sector including the endpoint, then uses identical scaling and paired scoring. Also run the original SPY-adjusted paired score and absolute Pearson, plus the index-weight list.
5. A separate historical control carries forward the June 2024 top positive overweights by issuer CIK in their original order. Skip unavailable names, then fill to budget by June 2025 index weight. It uses disclosed relationships and is excluded from price-only claims.

## Outcomes and checks

Use June through August 2025 [SEC 13F reports](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) via the [source mirror](https://huggingface.co/datasets/syncster-data/economic-data/tree/main/sec/form13f). Follow the [original exact filing, label and budget rules](../mandates/PROTOCOL.md) for June 30, 2025, with overweight primary and largest position secondary. Retain all matched reporting managers including those with zero covered positions. A positive overweight is a positive difference between a position's share of reported eligible value and its share of eligible index weight, both excluding self.

Report one, three and ten checks, uniform expectation, exact whole-portfolio permutation mean and standard deviation, hits outside the ten most frequent targets, same-sector picks and hits, and paired bootstrap intervals (10,000 resamples, seed 6521). For the main outcome, decompose hits into recurring and newly ranked overweights for managers and candidates eligible in both years with covered portfolios in both. Classify remaining hits separately. Newly ranked need not mean newly purchased. No claims of proprietary exposure, transmission or supply contracts from a filing.

## Reproduction

Run from the repository root with the research dependencies and the [same price snapshot](../mandates/RESULTS.md). The first two steps precede observation of the new labels.

```sh
python -m experiments.sector_split roster
python -m experiments.sector_split freeze
python -m experiments.sector_split filings
python -m experiments.sector_evidence --extract
```
