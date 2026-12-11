# Nonlinear return recovery and its limits

The experiment ranks candidates by how consistently their next-session return distribution differs after large and small origin moves. It uses no Pearson, Spearman or correlation blend. A structural construction proves that hidden common causes can produce exactly the same observed returns as direct transmission. A separate bound measures whether a benchmark has enough documented links to show a 10× gain. [Proofs and assumptions](IDENTIFICATION.md) · [Frozen design](PROTOCOL.md)

## Controlled networks

Each of 20 trials had 280 firms, 240 planted pairs and 480 review slots. Pearson used the true one-session delay and the same observations. In the simulated mechanism large positive and negative origin moves increase destination volatility. The population linear correlation of every pair is exactly zero. Sample absolute correlations still vary across pairs.

| Evaluation | Sessions | Distribution hits | Pearson hits | Ratio [paired seed interval] |
|---|---:|---:|---:|---:|
| Direct mode, observed | 504 | 145.45 | 22.35 | 6.51× [6.12, 6.98] |
| Direct mode, randomized | 504 | 143.00 | 19.95 | 7.17× [6.56, 7.87] |
| Direct mode, observed | 2,016 | 238.00 | 20.65 | 11.53× [10.66, 12.53] |
| Direct mode, randomized | 2,016 | 238.10 | 23.90 | 9.96× [9.09, 11.00] |
| Latent mode, randomized | 2,016 | 6.65 | 6.50 | Reference pairs only |
| Independent returns | 2,016 | 7.00 | 6.30 | Reference pairs only |

Counts are means over 20 trials. Ratios divide means. Intervals resample 20 paired seeds 10,000 times with seed 271800. The longer-run arm is an additional power diagnostic and draws fresh panels from the same model with the same starting seeds. It does not represent a fresh economic dataset. An indexing error in an initial simulator run placed the response one session early. The table uses the corrected simulation, and a regression test checks the score's lag and missing observations. [504-session trials](simulation_trials.csv) · [2,016-session trials](simulation_trials_2016.csv)

The observed panels are identical whether the 240 pairs are direct effects or fully driven by latent innovations. In both cases the passive ranking selects the same 238 reference pairs on average at 2,016 sessions. Under independently randomized origins, the score recovered 238.10 pairs in the direct model and 6.65 reference pairs in the latent model. Random selection expects six reference pairs at this budget. The difference identifies direct effects in this controlled setting with independent interventions and a single propagation step.

## Archived real-company falsification

| Cohort | Review slots | Distribution | Lagged Pearson | Full-window Pearson | Oracle ceiling |
|---|---:|---:|---:|---:|---:|
| H2 2025 | 540 | 1 | 5 | 15 | 76 (5.07× Pearson) |
| FY2026 | 280 | 0 | 0 | 5 | 33 (6.60× Pearson) |

The score found fewer documented links in both archived cohorts. Relative to full-window Pearson, the customer-averaged differences per ten reviews were −0.26 [−0.41, −0.13] and −0.23 [−0.44, −0.06], with paired 95% bootstrap intervals. These cohorts have incomplete labels and FY2026 contains overlapping windows. Even perfect ranking on the covered labels cannot meet the 10× target in either cohort. The proof of observational equivalence concerns the information available in returns. The oracle ceilings concern the narrower question of what these particular benchmarks can demonstrate. [Summary](real_summary.csv) · [Windows and coverage](real_windows.csv) · [Full review lists](real_leads.csv)

## Independent data collection

We archived 1,200 federal contract subaward records and evaluated the July–December 2025 held-out period over 494 companies. SEC ownership records and the federal data verified 32 eligible directed parent-company ties using the frozen crosswalk. The distribution score recovered one and a new cross-block volatility predictor two, compared with ten for full-window Pearson. [Subaward design and results](SUBAWARD_COHORT.md) · [Download manifest](subaward_manifest.json)

## Reproduce

Install the research dependencies and run from the repository root.

```sh
python -m experiments.distribution_recovery simulation
python -m experiments.distribution_recovery simulation --sessions 2016
python -m experiments.distribution_recovery real
```
