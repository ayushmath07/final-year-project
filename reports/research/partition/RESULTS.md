# What can a fund's price reveal about its holdings?

**We found 159 of 220 large holdings with 220 checks.** Ordinary correlation found 48. A stronger comparison used correlation to assign companies to funds and then applied exactly the same portfolio rules. It found 117. Using publicly available industry sectors and fund rules found 208. Knowing how a fund invests provides information beyond which stocks happen to move with it.

With **one guess per fund**, the joint method identified the largest covered holding in 19 of 22 cases. Ordinary correlation found one. This secondary result is a 19-fold difference against a baseline with one success. The matched correlation method found ten, making the corresponding ratio 1.9. A general tenfold advantage in recovering company relationships remains unproven.

[Prediction checkpoint](https://github.com/ayushmath07/final-year-project/commit/4d43340b5e1f96fdeb9883c91965b95f4e36da85) · [Protocol](PROTOCOL.md) · [Mathematics](THEORY.md) · [Results by fund](results.csv) · [All predictions and outcomes](audit.csv.gz)

## Why it can work

Suppose a fund puts the same dollar amount into each of its stocks at a known reference price. If we have guessed its stocks correctly, the combined value of those investments should grow at roughly the same rate as the fund. We try assignments across eleven related funds at once. Each company can belong to only one group. We use no issuer classification, correlation score or index weight to construct these assignments.

For eleven Invesco funds, we rank the inferred members by growth since the September reference. We also use the same groups for eleven Fidelity funds in the corresponding sectors. Those funds follow different weighting rules, so we fit nonnegative weights to their daily price changes within each group. Both steps use the publicly known fund mandates. Only the Invesco fund prices influence the group assignments.

The [index methodology](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-us-indices.pdf) motivates our June 11 and September 10 references. We use daily adjusted closing prices as proxies for investment value. Fees, market prices that differ from net asset value, intra-period trading, missing companies and multiple share classes break the ideal accounting identity. Plus variants in [communication services](https://www.sec.gov/Archives/edgar/data/1209466/000119312525190406/d56632d497k.htm), [energy](https://www.sec.gov/Archives/edgar/data/1209466/000119312525190409/d56632d497k.htm) and [utilities](https://www.sec.gov/Archives/edgar/data/1209466/000119312525190417/d56632d497k.htm) can include mid-cap names. The [Fidelity mandates](https://www.fidelity.com/etfs/find-an-etf) cover broader universes.

## What was hidden

We acquired the [report dates and series identifiers](funds.csv), mandate information and [price inputs](inputs.json) first. The two sponsors and their price windows differ from the [previous study](../fund_recovery/RESULTS.md). Companies recur across studies. The same reporting system supplies the evidence. This is a retrospective test on new funds and dates, with no claim that historical data revisions were available in real time.

The June 30 roster has 503 security rows for 500 companies. We kept one complete adjusted price series per issuer and combined classes in the reported positions. Nine issuers lacked a full unpatched series under the selected ticker. The [491 remaining issuers](issuers.csv) competed for every fund. We locked the rankings of 22 × 491 pairs for all 14 rules on GitHub before retrieving either quarterly holdings file. We retained the original prediction files and [hashes](freeze.json). Git may convert text line endings, so the verifier restores the original newline conventions before hashing.

We used [SEC Form N-PORT](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets) via a [pinned archive](holding_inputs.json). The October 31, 2025 reports were filed in December. Of 5,105,506 quarterly holding records, 2,702 were positive long common equities in the selected reports, all in USD. We matched 955 rows by hashed security identifier and 27 more by exact international identifier. After combining share classes we obtained 977 fund–issuer matches. The other 1,720 rows remain outside the matched universe. The mean covered share of net assets was 96.98% for Invesco and 81.09% for Fidelity. [Equity records](equities.csv.gz) · [Coverage by fund](coverage.csv)

## Equal budgets

The primary question was how many of the ten largest **covered** holdings by reported dollar value each method could identify with ten guesses per fund. A match to any covered holding and the largest holding with one guess were separate secondary questions. The last two columns report those counts.

| Ranking | Invesco / 110 | Fidelity / 110 | Top ten / 220 | Any / 220 | Largest / 22 |
|---|---:|---:|---:|---:|---:|
| Joint reconstruction | 95 | 64 | **159** | 205 | **19** |
| Same model before local moves | 100 | 61 | 161 | 213 | 18 |
| Pearson groups, identical second stage | 72 | 45 | 117 | 176 | 10 |
| Required weight bound | 29 | 63 | 92 | 199 | 7 |
| Deletion gap | 34 | 60 | 94 | 195 | 7 |
| Absolute-error fit | 25 | 64 | 89 | 210 | 10 |
| Long-only least squares | 29 | 63 | 92 | 211 | 10 |
| Absolute Pearson | 22 | 26 | 48 | 178 | 1 |
| Market-adjusted Pearson | 20 | 30 | 50 | 189 | 2 |
| Absolute Spearman | 26 | 28 | 54 | 189 | 1 |
| June index weight | 3 | 10 | 13 | 20 | 1 |
| September price growth | 10 | 4 | 14 | 20 | 1 |
| Public sector and June weight | 35 | 101 | 136 | 220 | 8 |
| Public sector and family rule | 107 | 101 | 208 | 220 | 19 |

The primary gain was **3.31×** against ordinary correlation, **3.18×** against adjusted correlation and **1.36×** against Pearson groups with matched rules. A perfect method could reach at most 220/48 = 4.58× against ordinary correlation at this budget. The joint method beat raw and adjusted Pearson on each of the 22 funds. It beat Pearson groups in 19 and lost in three. Against the public sector and family rule it tied in four and lost in 18. The best method depends on the information available and the target. For locating any held stock in ten checks, standalone least squares found more than the joint method.

The reported ties are broken alphabetically. Top-ten counts can vary from 92 to 102 for the weight bound and 94 to 104 for the deletion gap. Their respective uniform tie means are 92.20 and 94.20. The one-check counts can each vary from seven to eight. All other fixed-budget counts for the largest and top-ten targets are invariant to cutoff ties.

For the largest position we recovered all eleven Invesco cases and eight Fidelity cases. The three misses were META instead of Alphabet in FCOM, Tesla instead of Amazon in FDIS and Mastercard instead of JPMorgan in FNCL. The suggested stocks ranked second, second and fourth in the filings. The adjusted Pearson count of two makes the largest-position gain 9.5×. A single additional raw Pearson success would likewise lower the ratio to 9.5×. These funds and sectors share companies and dates. They are not 22 independent trials. [All leaders](leaders.csv)

## A holding with almost no correlation

[Fidelity's October report](https://www.sec.gov/Archives/edgar/data/945908/000141036825040139/NPORT_PBR0_19888646_1025.htm) lists 250,136 O'Reilly Automotive shares worth $23,622,844. ORLY was tenth among the covered FDIS holdings. Its absolute sample correlation with FDIS over 84 sessions was **0.00774**. Pearson ranked it 486th of 491. The joint method ranked it eighth. Standalone least squares and the absolute-error fit both ranked it third. Including companies outside our candidate list pushes ORLY below the top ten, while its ownership is independently confirmed.

[Invesco's shareholder report](https://www.sec.gov/Archives/edgar/data/1209466/000119312526001461/R2.htm) lists Cardinal Health as the largest holding of RSPH at 2.04% of net assets. The joint method placed it first and Pearson placed it 437th. The absolute correlation was 0.09967.

The [five covered top-ten cases below 0.1](near_zero.csv) include both examples and Cboe, Electronic Arts and T-Mobile. The joint method found three. Electronic Arts and T-Mobile ranked 12th and 19th. We selected the examples after evaluation. These small sample correlations do not establish exact zero population correlation.

## One fund per company

With one guess for each of 491 issuers per sponsor, 487 Invesco and 490 Fidelity memberships could be verified. No mapped issuer appeared in two funds of the same sponsor. We retained all 982 slots. [All assignment counts and tie bounds](assignments.csv)

| Method | Invesco | Fidelity | Total |
|---|---:|---:|---:|
| Joint | 434 | 435 | 869 |
| Before local moves | 456 | 457 | 913 |
| Pearson groups | 365 | 367 | 732 |
| Pearson separately by sponsor | 365 | 317 | 682 |
| Adjusted Pearson | 350 | 288 | 638 |
| Public sector | 487 | 490 | 977 |

The public classification accounts for every mapped membership in this sample. In practice, these groups were recoverable from existing information. The experiment measures how much of that structure is visible when issuer labels are hidden.

## How much does a close price fit prove?

The search produced a feasible cost of 26.8537 and a lower bound of 17.5128. The final two optimization stages stopped at their iteration caps. Local moves changed 43 assignments, reducing the cost from 33.9677 but losing 22 correct Invesco memberships. In an exploratory check the public sector assignment had a cost of 26.3925, lower than the search result. The search therefore missed a better feasible partition. Nothing was refitted after this comparison.

The [joint witness](THEORY.md) at the returned cost rules out zero individual labels. It does bound collective changes. Any assignment with cost no greater than the returned solution differs in at most 434 of 491 labels, so at least 57 labels must agree somewhere. This does not identify which 57 or prove that any are owned. The equality between this bound of 434 changes and the observed 434 Invesco hits is coincidental. [Search log](search.json) · [Exploratory cost comparisons](diagnostics.csv)

We separately replayed the [previous weight bounds](../fund_recovery/THEORY.md) for all 22 funds. All 1,259 positive bounds passed the [numerical checks](certificates.csv). The largest discrepancy between an unrestricted fit and its dual was below 5.2 × 10⁻¹¹ basis points. The table allows additional average daily error beyond each best constant-weight fit. The final two columns spend the same number of guesses in each fund as the number of positive bounds. This is a variable-budget diagnostic.

| Additional error | Positive bounds | Top ten | Any held | Above reported weight | Joint top ten | Pearson top ten |
|---|---:|---:|---:|---:|---:|---:|
| 0 bp | 1,259 | 174 | 602 | 820 | 188 | 130 |
| 1 bp | 44 | 34 | 44 | 0 | 42 | 23 |
| 5 bp | 7 | 7 | 7 | 0 | 6 | 7 |
| 10 bp | 3 | 3 | 3 | 0 | 2 | 3 |

The comparison to reported weights uses zero for unmatched pairs and a tolerance of one millionth of the portfolio. A basis point is 0.01 percentage points. Allowing one extra basis point left only 44 positions. Every one matched a real holding. This observation does not guarantee error-free discovery in a new sample. [Per-fund sensitivity and matched controls](sensitivity.csv)

## What happens if coverage changes?

* **Prespecified primary identifier alone.** Removing the 27 fallback matches left 950 fund–issuer positions. Joint recovery remained 159 versus 48 for raw Pearson. Largest-position recovery fell to 18 versus one. [Coverage](primary_coverage.csv) · [Counts](primary_results.csv)
* **Exploratory full-list competition.** We retained the original guesses but allowed every unmatched equity to compete for position size, aggregating unmatched rows within a fund by exact reported name. Different names can split an issuer. This leaves 212 reachable top-ten positions and 21 reachable leaders. Robinhood outranked American Express in RSPF. Joint recovery fell to 155 versus 46 for ordinary Pearson, with 18 leaders versus one. The matched Pearson method found 115 and ten. [Coverage](outside_coverage.csv) · [Results](outside_results.csv)
* **Exploratory Pearson windows.** Using the final 20, 42, 63, 84 and 99 returns gave 33, 46, 49, 48 and 47 top-ten hits. The largest-position count stayed at one. Only the 84-day comparison was designated in advance. [All windows](windows.csv)

## Reproduction

Use the repository's research dependencies and run the following commands from the project root. These use archived inputs and require no network. The first two verify the assignment bracket and the standalone weight bounds. The others regenerate the outcome and diagnostic tables.

```sh
python -m experiments.partition_rank
python -m experiments.partition_proofs
python -m experiments.partition_evidence
python -m experiments.partition_audit
python -m pytest -q tests/test_partition.py
```

For a fresh calculation use a separate copy, preserving the locked files for comparison. Start with the [historical price snapshot](../large_network/DATA.md) and the sources in [inputs.json](inputs.json). Run `python -m experiments.partition_inputs`, then `python -m experiments.partition_controls`, then `python -m experiments.partition_rank --freeze`. The last command writes a new local lock. A fresh solver run can differ across software versions, and quote providers can revise history. The archived rankings govern all reported results. To re-extract positions after scoring, run `python -m experiments.partition_evidence --extract` and then `python -m experiments.partition_audit`. Compare the source hashes and outputs with the archived versions. A rerun cannot recreate the original order of disclosure. The Git history records that order.
