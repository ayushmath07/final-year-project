# Can prices reveal a fund's major holdings?

**202 of 328 large positions recovered in 330 checks.** The proposed rule found 2.32× as many as raw Pearson (87) and 1.84× as many as market-adjusted Pearson (110). Least squares found 212. Knowing the fund's sector and historical index weights found 274. The useful result is a way to quantify which exposures the price fit requires, together with evidence of when that requirement fails to describe the real portfolio.

[Locked design](PROTOCOL.md) · [Theory](THEORY.md) · [Frozen price rankings](ranks.csv.gz) · [All budgets](results.csv) · [Position audit](audit.csv.gz) · [Individual filings](funds.csv)

## A large position with nearly zero correlation

The [December 2024 N-PORT filing for XLC](https://www.sec.gov/Archives/edgar/data/1064641/000175272425043825/xslFormNPORT-P_X01/primary_doc.xml) reports 40,443,644 AT&T shares, worth 4.5866% of net assets. AT&T was fifth among the covered positions. Its sample correlation with the fund over 84 sessions was −0.0104. Ranking by absolute correlation put it **478th of 487**. Our rule put it **sixth**. Least squares put it fifth. The [attached shareholder report](https://www.sec.gov/Archives/edgar/data/1064641/000175272425043825/NPORT_J91A_63501904_1224.htm) also lists AT&T, with a different share count of 40,550,938. We used the primary structured form throughout. The count discrepancy is unresolved.

Here is one way to see cancellation. Subtract the end-weight contribution 0.04587 × AT&T return from each fund return. The remaining series has a fitted slope of −0.05287 against AT&T. Adding the two gives a net slope of −0.00700. This is an accounting decomposition using the final weight, with all other effects and tracking differences in the remainder. It cannot establish that the same weight was held throughout or identify the cause of cancellation.

The case was selected after scoring. Of 328 large covered positions, only four had absolute sample correlation below 0.1. They were AT&T and Verizon in XLC and VOX. The proposed top tens found three. No claim of exact zero population correlation follows. [All 328 decompositions](cancellation.csv) · [Constructed exact-zero case](THEORY.md)

## Observation and verification

We used 33 exchange-traded funds covering 11 sectors in each of three families. Prices came from a [historical stock snapshot](../large_network/DATA.md) and separate [fund charts](price_inputs.json). The 84-session windows end in November 2024, December 2024 or January 2025, depending on the filing. Each fund competed against 487 or 488 eligible issuers from a [June 2024 roster](../mandates/issuers.csv). Returns were simple percentage changes of positive adjusted closes. Stock series with a patch or missing date were removed. The roster combines three pairs of share classes into single issuer tickers. A single class's return can be an imperfect proxy for both.

We acquired administrative report metadata before scoring. We [locked the 16,081 rankings, method and inputs](https://github.com/ayushmath07/final-year-project/commit/a1b45c1) before downloading any stock positions from this archive. The independent label source was [SEC Form N-PORT](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets), accessed through a [pinned public mirror](holding_input.json). We selected original NPORT-P reports by series and matched their accession numbers to 4,025 positive long common equity rows from 5,948,809 holding records. The [filtered equity file](equities.csv.gz) retains report and holding IDs, names, hashed security identifiers, net percentages and values.

The primary join matched the roster's security hashes, combined classes, and retained 1,416 covered fund–issuer positions. Their mean combined weight was 85.27% of net assets, with a range of 61.20% to 99.78%. Rank the largest ten **among covered issuers** by reported value. IYZ had only eight, hence 328 targets across 330 slots. Unmatched positions are unverified. These are series-level investment relationships. No inference about supply contracts, proprietary sponsor investments or causal direction follows. The strategies and price windows overlap substantially. These are separate records of the same financial system, not 33 independent trials.

## Matched budgets

The proposed method fits a nonnegative basket with total weight at most one by minimizing mean absolute daily tracking error. For each candidate, it asks how much that minimum rises if the stock is excluded. A separating direction in the space of trading days converts the increase into a lower bound on its required weight at the best fit. The price rule does not use sector, name, a covariance estimate or any correlation blend. The [derivation](THEORY.md) gives the precise model and conditions.

| Ranking | Top-ten matches / 330 checks | Any covered holding / 330 | Largest / 33 |
| --- | ---: | ---: | ---: |
| Required weight bound | 202 | 294 | 15 |
| Deletion gap alone | 194 | 291 | 13 |
| Direct absolute-error weights | 211 | 302 | 17 |
| Long-only least squares | 212 | 303 | 15 |
| Raw absolute Pearson | 87 | 229 | 4 |
| Market-adjusted Pearson | 110 | 232 | 6 |
| Spearman | 91 | 242 | 4 |
| Historical index weight | 30 | 30 | 0 |
| Sector first, then index weight | 274 | 312 | 23 |

| Family | Proposed | Raw Pearson | Adjusted | Least squares | Sector and size |
| --- | ---: | ---: | ---: | ---: | ---: |
| SPDR | 71 | 29 | 36 | 76 | 97 |
| Vanguard | 63 | 28 | 34 | 68 | 100 |
| iShares | 68 | 30 | 40 | 68 | 77 |

The proposed count beat raw Pearson in 31 funds, tied in one and lost in one. Against least squares it won in seven, tied in 13 and lost in 13. Cutoff ties permit 201–209 total hits for the bound and 193–201 for the raw gap. The corresponding uniform tie means are 201.13 and 193.13. All other top-ten counts are invariant to cutoff ties. At most 328 verified top-ten links can be recovered, so even a perfect method tops out at 328/87 = 3.77× against Pearson here. At one check each the ceiling is 33/4 = 8.25×. These ceilings apply only to the fixed labels and budgets.

## What is actually forced?

A numerical certificate constrains baskets near the best tracking error. It does not certify ownership. For example, XLI and IYJ both fit to numerical precision even though only 14 and two positions respectively had positive lower bounds. Zero error can coexist with massive ambiguity. We [verified](certificates.csv) every stored lower bound and checked all 33 base solutions against their dual bounds. The largest absolute discrepancy was below 7 × 10⁻¹¹ bp.

| Extra mean daily error allowed | Positive bounds | Among largest ten | Any matched holding | Bound above reported covered weight |
| --- | ---: | ---: | ---: | ---: |
| 0 bp | 1,864 | 285 | 820 | 1,292 |
| 1 bp | 77 | 72 | 76 | 1 |
| 5 bp | 13 | 13 | 13 | 0 |
| 10 bp | 6 | 6 | 6 | 0 |

One basis point (bp) is 0.01 percentage points. The final column uses zero for unmatched positions and a numerical tolerance of 0.000001 in portfolio weight. At one extra bp, 77 leads involve 29 funds and just 38 distinct issuers. The unmatched lead was IYZ–Broadcom. The six leads at ten bp involved just Tesla and Nvidia. The apparent precision at these thresholds comes with very low recall. [Sensitivity data](sensitivity.csv)

In a post hoc [matched-budget comparison](matched.csv), we assigned each control as many guesses per fund as survived each threshold. At one bp the 77 slots yielded 72 top-ten hits versus 33 for raw Pearson, 42 adjusted, 71 least squares and 70 sector plus size. This allocation uses the proposed screen to set every method's budget. The result follows the ranking by deletion gap. It is not an independent threshold validation.

We also [replayed reported end weights](end_weights.csv), assigning the uncovered balance to cash. Their median tracking loss was 13.88 bp, versus 1.64 bp for the fitted optimum. At each such end-weight error budget, only **eight** positions across six funds remained required. All eight were top-ten holdings. This diagnostic uses outcomes and cannot rank future portfolios. Funds can rebalance or hold instruments outside the candidate set. The price fit can select substitutes, particularly when the number of stocks exceeds the number of dates.

## Identifier sensitivity

A check prompted by Linde's missing match used [a second identifier table](identifier_input.json) and the prior roster's international security identifiers. All 1,425 initial eligible security matches agreed where present. The [additional 23 rows](additional.csv) included Linde in XLB. We kept the original ranks and labels intact. The [expanded comparison](extended_results.csv) gave 203 hits for the proposed rule, 88 for Pearson, 109 adjusted, 213 for least squares and 273 for sector and size. Identifier changes and missing quotes can still prevent verification.

## Reproduction

Install research requirements. Run the following commands from the repository root to verify the stored price panels, numerical certificates, decisions and joins offline.

```sh
python -m experiments.fund_verify
python -m experiments.fund_evidence
python -m experiments.fund_audit
python -m pytest -q tests/test_fund_recovery.py
```

To refit, run `python -m experiments.fund_rank` from the frozen returns in a separate checkout. Different solvers can select different optima and dual witnesses. The published files define the scored lists. For a full source rebuild use `python -m experiments.fund_inputs` before fitting, then the evidence and audit commands with `--extract`. The audit requires the [original iShares roster](../mandates/roster_inputs.json) under reports/_build/mandates. Source archives can change. The scripts check source digests and preserve the separation between fitting and verification.
