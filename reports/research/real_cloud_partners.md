# Can NVIDIA earnings dates help rank its disclosed cloud partners?

The relationship file records all three H100 cloud partners in NVIDIA's May 28, 2023 announcement whose parent companies occur in the project's fixed ten-stock price panel. The disclosure identifies a commercial relationship at that date. Contract duration, purchase volumes and price-response direction are unknown. The other six candidate firms are unlabeled. [Original disclosure, saved as a PDF in data/real](https://nvidianews.nvidia.com/_gallery/download_pdf/647422a4ed6ae50fd486b6c9/)

We used eight quarterly earnings release dates in calendar years 2024–2025. Each event anchors on the first trading close strictly after the published date. The model gives sixfold weight to the following two trading sessions, targeting delayed responses after the first observable post-release close. Information incorporated by firms simultaneously at that first close can escape this test. [NVIDIA earnings archive](https://nvidianews.nvidia.com/news?q=earnings) · [Earlier earnings dates](https://nvidianews.nvidia.com/news?page=2&q=earnings)

The packaged Yahoo Finance adjusted-close panel provides 502 return observations for 2024–2025. SPY regression coefficients and residual scales use only the preceding 2022–2023 sample. The joint two-lag group VAR uses the penalty of 0.02 from the synthetic study. We fit coefficients on the evaluation period for retrospective network estimation. The three labels enter only when scoring the nine candidate ranks. The source-to-candidate lag norm measures predictive association. The comparison set spans industries and is unmatched.

| Method | Microsoft | Alphabet | Amazon | Mean rank (1 is best) |
|---|---:|---:|---:|---:|
| Earnings-weighted VAR | 2 | 3 | 4 | 3.00 |
| Uniform VAR | 3 | 2 | 4 | 3.00 |
| Half-period shifted weights | 1 | 2 | 3 | 2.00 |
| Absolute same-day market-adjusted correlation | 6 | 9 | 8 | 7.67 |

Across all 499 nonzero circular calendar offsets, 342 matched or improved the actual mean rank. This measures timing sensitivity on one series. The offsets share data and cannot serve as independent replications. Lagged scores ranked the named partners highly, but attributing that ranking to earnings timing lacks support here. A larger evaluation needs multiple origin firms, dated links and comparable unlabeled firms with similar industry and market exposures.

Run `python -m experiments.real_cloud_partners` to regenerate the full nine-firm table and calendar check. Network and event inputs are in `data/real/nvidia_h100_network.csv` and `data/real/nvidia_earnings_dates.csv`. The local price provenance file identifies tickers, retrieval date and source.
