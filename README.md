# Inferring Hidden Economic Connections from Financial Shock Propagation

When a shock hits one company, which others respond a step later? We simulated a network of companies, hid the links and tested how well we could reconstruct them from repeated responses.

![In a ten-company simulation, C5 jumps at step 20. All four of its neighbors rise at step 21. The network at left shows the twelve inferred links.](reports/figures/shock-trace.svg)

In [this simulation](reports/results/synthetic/), C5 receives a positive shock of 2.5 at step 20. C3 rises from 0.04 to 0.65 on the next step. A single jump could be noise, so the algorithm checks for a consistent response across events.

[Run the dashboard](#run-the-dashboard) · [Inspect the benchmark](#how-well-does-it-work) · [Explore the follow-up research](https://github.com/ayushmath07/final-year-project/tree/phase-b#readme)

## How well does it work?

The **Shock-Response Connectivity Score (SRCS)** averaged **0.951 F1** across ten held-out synthetic networks. Lagged correlation averaged **0.921**. SRCS scored higher on seven networks, tied on one and scored lower on two.

![Mean F1 across ten synthetic networks. SRCS scored 0.951, lagged correlation 0.921, Granger-style predictive gain 0.917, Pearson correlation 0.623 and random ranking 0.349. Dots show individual runs.](reports/figures/edge-recovery.svg)

Each network has 10 companies, 45 possible undirected links and 30 shocks over 260 steps. We calibrated a threshold for each method on seeds 100–109 and evaluated all five methods on seeds 200–209. **SRCS uses the simulator’s shock times, sources and signs.** The correlation and predictive baselines use the observed series alone. This distinction matters when events have to be detected from prices.

The result also depends on how strongly shocks travel. In a separate [robustness sweep](reports/results/robustness/robustness_summary.csv), mean F1 fell from 0.978 at propagation strength 0.55 to 0.649 at 0.20. The sweep uses different seeds from the benchmark above.

[Per-run scores](reports/results/comparison/method_results_raw.csv) · [Summary statistics](reports/results/comparison/method_comparison_summary.csv) · [Parameters and thresholds](reports/results/comparison/configuration.json)

## Run the dashboard

Use Python 3.12 from the repository root. The packaged prices let you explore the dashboard offline after installing dependencies.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell uses .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`. Choose **Shock Detection**, set the origin to 5 and the responder to 3, then find the event at step 20. Switch to **Inferred Network** to compare the hidden and reconstructed graphs. Lower the propagation slider to see which links disappear. The dashboard calibrates on three development seeds for speed.

## How the score works

1. **Simulate.** Generate a sparse, undirected graph and inject signed shocks at separated time steps. Each company retains part of its previous state and receives a fraction of its neighbors’ average state, plus noise.
2. **Measure.** Standardize each series. For every shock, look ahead five steps and keep the strongest response with the same sign, discounting later responses exponentially.
3. **Check consistency.** Multiply the mean response by the fraction of events whose discounted response reaches one standard deviation. Average the two directions to score each pair.
4. **Recover links.** Apply the calibrated threshold, then compare each pair once against the hidden graph. F1 balances precision and recall.

[Simulator](src/synthetic_generator.py) · [Scoring](src/response_score.py) · [Baselines](src/baselines.py) · [Evaluation](src/evaluation.py)

## What changes with real prices?

The [packaged run](reports/results/real_data/run_metadata.json) covers ten US stocks and SPY from 2022 through 2025. After removing the market component from log returns, we detected **196 shocks** at a threshold of 2.5 standard deviations, with a five-trading-day cooldown per stock. You can inspect the [ranked pairs](reports/results/real_data/ranked_candidate_connections.csv) and [individual responses for three examples](reports/results/real_data/event_level_evidence.csv).

Shared news, sector exposure, trading times and volatility can produce similar patterns. A high ranking alone cannot establish causality, a commercial relationship or the direction of influence.

In a [separate study on the `phase-b` branch](https://github.com/ayushmath07/final-year-project/blob/phase-b/reports/research/echo/README.md), we froze rankings before checking customer disclosures in China. Across 2,450 checks, a different rule based on the timing of price surprises found 12 documented matches and Pearson correlation found 23. Excluding same-day responses left that rule with zero matches.

## Reproduce the results

```bash
python -m pytest -q
python -m experiments.run_synthetic
python -m experiments.compare_methods
python -m experiments.run_robustness --seeds 10
python -m experiments.run_real_data
```

The experiment commands write tables, plots and run settings to [reports/results](reports/results/) and [reports/figures](reports/figures/). To refresh the price cache online, run `python -m experiments.acquire_real_data`. You can also upload an adjusted-close CSV under **Real-Data Analysis**. Put dates in the first column, followed by company prices and a market index such as SPY. If price acquisition fails, the software reports an error.

### Docker and deployment

```bash
docker build -t hidden-economic-connections .
docker run --rm -p 8501:8501 hidden-economic-connections
```

[GitHub Actions](.github/workflows/tests.yml) runs the tests, short comparison and robustness experiments, and a headless Streamlit startup check. For Streamlit Community Cloud, select the `main` branch and `app.py`. The packaged dataset requires no secrets. Cloud deployment is unverified.

### Reports and source files

The `main` branch contains the Track A prototype. [Experiments](experiments/) use the [scientific modules](src/), with [configuration files](configs/), [tests](tests/) and [sample data](data/) alongside them.

[Methodology](reports/METHODOLOGY.md) · [Limitations](reports/LIMITATIONS_AND_FUTURE_WORK.md) · [Manuscript](reports/black_book.md) · [Report and slides](reports/final_submission/) · [Demo script](reports/DEMO_SCRIPT.md) · [Viva questions](reports/VIVA_QA.md)
