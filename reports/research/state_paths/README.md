# Can the whole market reveal what every pair conceals?

**Only under specific structure.** We derive an exact identification criterion for a network hidden behind an unknown common state. Every single pair can be statistically independent and the entire graph still recoverable. The exact model fails on the stock panels tested here. No proposed method establishes a tenfold increase in verified commercial discoveries. Keep full-universe Pearson as the reference ranker for daily returns. Use separate documentary evidence for verification.

[Identification proof and optimal budget](THEORY.md) · [Research paper](../large_network/MANUSCRIPT.md) · [Previous review](../correlation_review/MEMO.md)

## Evidence from issuer records

Counts are distinct documented supplier award matches within each buyer-year. Entries show **hits at 10 / hits at 25** per buyer-year, summed within a test. One review means one pair. Each method sees the same 493–499 candidates per buyer-year. Absolute Pearson is reported both raw and after market regression. Shock and blend controls were added after the labels were opened, using the existing profile code with residuals standardized within each analyzed period.

| Test in research order | Buyer-years | Positives | Proposed | Raw | Adjusted | Shock | 90/10 blend |
|---|---:|---:|---:|---:|---:|---:|---:|
| Split rule, 2021–22 | 3 | 12 | 2 / 2 | 1 / 3 | 2 / 2 | 0 / 0 | 1 / 2 |
| Likelihood mixture, 2023–24 | 5 | 11 | 3 / 6 | 6 / 7 | 4 / 6 | 1 / 1 | 4 / 6 |
| Hidden shift, 2019–20 | 2 | 7 | 0 / 0 | 0 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |

- **Split rule.** The original search yielded no complete usable buyer cohort. The extension adds Intel and Leidos in 2022 and GM in 2021. Only Intel yielded top-ten matches, Applied Materials and Lam Research. Both winning rules used zero context and zero delay. Forcing zero context recovered the same two. The supplemental TI record contributed zero at ten and one at 25 for the split rule and both Pearson controls.
- **Mixture.** Intel contributed one hit each year and GM one in 2023. Leidos 2023 and Northrop Grumman 2024 contributed zero. The original split rule found zero at ten and four at 25. Six label rows repeat buyer–supplier pairs from the first study. Counting only nonrepeated labels without changing rankings gives two hits each for mixture, raw and adjusted at ten. These are Intel–KLA and GM–Aptiv. The later cohort's ceiling is 11/6 versus raw at ten, even for a perfect oracle.
- **Hidden shift.** TI 2019 and GM 2020 both scored zero at ten. Excluding GM's Overdrive-only Analog Devices leaves all counts unchanged. Three GM positives were in earlier tests. Excluding those also leaves counts unchanged. The supplemental Intel 2020 panel yielded zero versus raw five and adjusted one at ten, zero versus seven and four at 25. The primary zero denominator gives no multiplier.
- **Stability.** Refit independently in disjoint halves, including thirds and residuals. The proposed methods shared 6, 11 and 0 top-ten slots across halves, containing 1, 1 and 0 positives. Using the same number of full-period top slots per buyer found 1, 0 and 0. Raw Pearson shared 11, 15 and 3 slots, with 1, 1 and 0 positives. Too few hits establish a reliable stability premium. Uniform breaking of cutoff ties leaves the frozen aggregate counts unchanged.

[Per-buyer results](blocks.csv) · [Label-level tie and repeat audit](audit.csv) · [First ranks](awards_joined.csv) · [Later ranks](later_joined.csv) · [Historical ranks](early_joined.csv)

### What was unseen

We collected issuer records separately from the price source. Crosswalks were committed before inspecting their ranked outcomes. The first study expanded coverage after archive searches and the later methods reflect earlier failures. Research-order locks and label commits on this branch are:

| Scores | Identities | Notes |
|---|---|---|
| 7921027, amendment fef86b4 | 0932d42 | [Protocol](PROTOCOL.md), [extension](EXTENSION.md), [records](SOURCES.md) |
| 9fcdc57 | 24fda80 | [Second lock](SECOND.md), [records](LATER_SOURCES.md) |
| a0d01ce | 2becfcf | [Historical lock](BLIND.md), [records](EARLY_SOURCES.md) |

The benchmark is retrospective recovery of public awards. These sources are independent of price construction, but buyers repeat, public relationships may already be known, and price history comes from the existing snapshot. Full-period transforms and complete-case enrollment do not support trading-time claims. Only buyer-years with mapped positives contribute to the table. Missing lists, out-of-universe names and ambiguous subsidiaries limit coverage. Nonmatches remain unresolved. The crosswalks are manual and may omit eligible names. No inference about population precision, a novel commercial discovery, or independent annual replications follows. A stronger future test would freeze a new buyer roster and verify every unique lead in the union blind to method, including a random sample outside that union.

## Six hypotheses and eight experiment families

The [paper, sections 5–6](../large_network/MANUSCRIPT.md) retains the original localized-shock experiments. The extension tests how far those answers generalize.

1. **Firm identity (H1).** In the observed-state simulation eight sources each have four distinct targets among 256 candidates. With one-session delay, iid uniform ternary inputs and shared state, the target copies their modular sum with probability .65, otherwise taking either other state equally. The mixture finds 4.00 per ten versus 0.106 for absolute Pearson given the true lag. Rotating origins drops mixture recovery to 0.044. When all sources coincide, only 1.25 remain despite perfect delay recovery. Source identity matters.
2. **Estimator baselines (H3).** The split rule maximizes the weaker half's agreement across the 54 rules in the first protocol. The context-free ablation finds 0.156. The second estimator averages likelihood ratios over rules and three match probabilities using a common T−2 observations. Each match contributes a factor 3p, each miss 3(1−p)/2 against iid uniform outputs. This is a ranking statistic on stocks, without a calibrated null there. The simulated advantage beyond pairwise association does not transfer reliably.
3. **Information (H2).** With 60 sessions the mixture finds 3.806 versus 4 at 504. Reducing p to .44 gives 1.581. At degree ten it finds ten. With 1,000 candidates it finds four versus 0.0125 for Pearson. Independent null targets give 0.194 versus 0.138 nominal hits. Signal strength and exposure constrain recovery.
4. **Misspecification (H2).** Permuting context gives 0.169 and exposing only 15% of dates to the mechanism gives 0.288. The hidden-state simulator separately permutes parents and adds fixed offsets. With 250 sources and 250 destinations, one review per destination, the histogram method finds all 250 versus 0.65 for Pearson over 20 noiseless trials. With 80% accurate states it finds 44.05 versus 1.00, at 500+500 it finds 85.35 versus 1.35. At 50% accuracy it finds 0.85. Constant short histories receive zero Pearson score.
5. **Direction and delay (H5).** The split rule wins forward and identifies the correct lag on all base edges. Lag four lies outside the search, giving zero correct delays and 1.95 forward wins per four (half credit for ties). Commercial direction remains unidentified. The proof shows why hidden intermediaries collapse into one observable path.
6. **Uncertainty and stability (H6).** Twenty seeds per regime, paired by seed, with eight origins averaged inside each observed-state seed. A 10,000-draw percentile bootstrap for mean mixture hits minus ten times mean Pearson gives [2.44, 3.44] in base, [−0.39, 0.83] for weak and [−1.40, −0.43] for scrambled context. These are Monte Carlo diagnostics without multiplicity adjustment. Stable base lists find 3.969 versus 3.981 in equal-sized full-period lists. Stability alone does not establish incremental recovery.
7. **Real-data development (H4).** Split winners needed no state. The mixture removed the weaker-half constraint. Later results motivated estimating the shared state jointly by matching rotated histograms of changes. The separate real checks above show occasional documented concentration without a consistent improvement.
8. **Holdout and verification (H4).** The historical check rejected the practical ranking. Balanced simulated histograms then exposed a precise failure, averaging one hit in 249. Switching to full trajectory multisets identified all 249 in each of those same 20 trials, a post hoc repair. Alternating alphabetically ordered firms into disjoint equal groups, dropping the final odd firm, gave zero feasible exact shifts across six stock years and three lags. This rejects only that equal-copy specification and partition. The exact decoder abstains there. It has no independent positive real-world validation.

[Observed-state trials](trials.csv) · [Means](simulation.csv) · [Hidden-state trials](blind_trials.csv) · [Exact feasibility](orbits.csv)

## Replay from the repository root

Use a clean checkout. The commands regenerate CSV artifacts in place. No network or original price parquet is needed after installing dependencies. Use Python 3.13 with NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, DuckDB 2.0.1 and pytest 9.2.0 for the original environment. Read regime labels with keep_default_na=False to preserve the string “null”.

```sh
python -m experiments.state_paths
python -m experiments.state_mixture
python -m experiments.blind_paths
python -m experiments.state_validation
python -m experiments.award_audit
python -m experiments.state_blocks
python -m experiments.orbit_audit
python -m pytest -q tests/test_state_paths.py
```

The first three modules optionally accept the original parquet path to rebuild panels with repository membership intervals. The committed compressed returns retain session order without dates. See [input protocol](PROTOCOL.md) and [original data notes](../large_network/DATA.md).
