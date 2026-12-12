# Do two stocks' reactions reveal a large portfolio position?

**The price scores mostly identified industry peers.** Among 460 checks the paired score found one of the largest reported positions, compared with two for market-adjusted Pearson. A ranking using only index weights found 182. Most of those successes were common to many portfolios. The simulated advantage under a sign-changing response did not transfer to this financial network.

## Blind ranking and verification

We [published the protocol and all 239,610 rankings](https://github.com/ayushmath07/final-year-project/commit/e49e940) among 490 companies before obtaining the quarter's manager identities and holdings. The new method pairs each candidate stock's largest moves with quieter days in the same month. It asks whether the outcome firm's two moves are more consistent with their actual dates or their swapped dates. It allows both a consistent and a changing response sign. The experiment used 123 disjoint pairs from 250 sessions. [Protocol](PROTOCOL.md) · [Mathematics](THEORY.md) · [Issuer mapping](issuers.csv)

We matched 46 eligible issuers to June 30, 2024 [SEC Form 13F](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) original reports by exact filer CIK. There were 314,736 positive share entries without option designations. Of these, 75,206 mapped to eligible nonself stocks, giving 10,190 distinct ordered pairs. Thirty managers had a covered position and 26 had at least ten. We kept all 46 managers in the review budget, including the 16 without any covered positions. Missing coverage may reflect positions outside this index, reporting structure or other filters. [Filing manifest](filings_inputs.json) · [Manager coverage](managers.csv) · [Matched records](evidence.csv.gz)

For each manager we measured two outcomes. The primary set contains its largest ten covered positions by reported market value, or all when fewer. The second set contains up to ten names with the largest positive excess portfolio weights relative to their index weights. Both weight calculations use only the eligible nonself universe. Each set had 272 pairs. They shared 123. The largest positions involved 70 distinct issuers, the overweight positions 138. Neither measure establishes a direct commercial contract, proprietary ownership or the duration of a holding. [SEC reporting scope](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) · [Position-level values and ranks](labels.csv)

| Method | Largest, 10 checks each | Largest after removing popular names | Overweight, 10 checks each | Overweight after removing popular names |
|---|---:|---:|---:|---:|
| Paired score | 1 | 1 | 4 | 4 |
| Consistent-sign component | 1 | 1 | 4 | 4 |
| Random-sign component | 2 | 0 | 4 | 4 |
| Absolute Pearson | 2 | 1 | 7 | 6 |
| Index weight only | 182 | 4 | 39 | 10 |

The exclusion removes hits involving the ten most frequent target issuers for each outcome without refilling slots. The paired method minus Pearson averaged −0.022 largest-position hits per manager, with a paired 95% bootstrap interval of [−0.065, 0.000]. The corresponding overweight difference was −0.065 [−0.152, 0.000]. At one or three checks the primary price methods both found zero largest positions. The control based on index weights found 24 and 71 respectively. [All budgets, sensitivity and intervals](results.csv)

For example, [Berkshire Hathaway's original report](https://www.sec.gov/Archives/edgar/data/1067983/000095012324008740/xslForm13F_X02/34725.xml) shows a Chubb position of $6,895,777,623. Chubb ranked ninth by value among Berkshire's covered issuers, eighth by the paired method and sixth by Pearson. This was the only largest-position success for the paired method.

## Why an apparent 91× gain would mislead

The index control found 182 positions versus Pearson's two by recommending the largest constituents and skipping self. Randomly reassigning whole portfolio labels to managers would give an expected 180.33 hits for those same lists. The best common set chosen after seeing label frequencies would give 184 hits, counting a self slot as unused. Uniform selection would average 5.56. The gap between 182 and two mainly measures which companies are large enough to appear in many portfolios. These counts do not show an ability to tell whose portfolio contains a given stock. On overweight labels, index weights found 39 against a whole-portfolio permutation mean of 38.72. The paired and Pearson largest-position permutation means were 5.74 and 4.72. These are concentration diagnostics, with no claim that managers are interchangeable.

A [post-evaluation sector audit](sector_audit.csv) found same-sector shares of 363/460 (78.9%) for the paired score and 382/460 (83.0%) for Pearson. This compares with 2,991/22,494 (13.3%) across eligible manager–candidate pairs and 33/272 (12.1%) among the largest positions. Applying the ideal-model threshold of 489/0.05 to evidence values yielded 608 pairs across 38 managers. Of those, 495 were in the same sector and only two had a largest-position label. The ideal null concerns exchangeable assignments, not the absence of a major holding. Shared risk and other mechanisms can also create dependence.

## Controlled power and limits

In an exploratory model, one of 489 independent candidates drove an outcome through a fixed slope or through a slope with a random daily sign. Noise was Laplace. Entries are top-ten successes across 80 independent seeds with shared panels across settings. Stock-market data were not used for this table.

| Channel | 240 sessions, paired / Pearson | 1,000 sessions | 2,000 sessions |
|---|---:|---:|---:|
| Positive slope 0.3 | 68 / 68 | 80 / 80 | 80 / 80 |
| Random sign, magnitude 0.3 | 3 / 1 | 33 / 0 | 69 / 1 |
| Random sign, magnitude 0.9 | 40 / 5 | 80 / 2 | 80 / 6 |

With a small random-sign response the short window was weak even though a link was present. We therefore tested the longer-history claim independently. On 10,000 fresh simulated panels with 4,000 sessions, a 95% simultaneous confidence calculation bounded the paired hit probability below by about 64.79% and Pearson's above by about 3.59%. Using unrounded values gives a **lower bound of 18.05× under the model**. We also prove a limiting ratio of at least 31.22× at the specified parameters. The theoretical result assumes independent drivers, independent noise and the stated response mechanism. It supplies no such lower bound for stock-market applications. [Trial results](power.csv) · [Independent check](CONFIRM.md) · [Proof and assumptions](THEORY.md)

## Reproduction

With [research requirements](../../../requirements-research.txt) installed, recompute the real results from the frozen ranks and archived matched positions, then check consistency offline.

~~~sh
python -m experiments.mandate_evidence
python -m pytest -q tests/test_paired_exposure.py
~~~

For a full rebuild use the [dated price archive](../large_network/DATA.md), compare the input digests and preserve the original freeze in Git. The compressed output bytes may vary by environment. The evidence loader checks the rank digest in the accompanying manifest. Compare it against [the original freeze](https://github.com/ayushmath07/final-year-project/blob/e49e940/reports/research/mandates/freeze.json) when rebuilding. The raw filing mirror and constituent snapshots are separately identified in the manifests. The power and confidence runs require no downloads.

~~~sh
python -m experiments.mandate_inputs roster
python -m experiments.paired_exposure
python -m experiments.mandate_inputs filings
python -m experiments.mandate_evidence --extract
python -m experiments.paired_power
python -m experiments.paired_certificate
~~~
