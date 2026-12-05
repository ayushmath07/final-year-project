# Inputs and replication protocol

The bulk US daily-price file is a local cache from the public S&P 500 historical release. This snapshot has 12,312,854 rows across 1,896 ticker labels from 1968-01-02 to 2026-11-30. These include funds, former constituents and renamed securities. The SHA-256 of the downloaded file is 84c4a5d3347bda353387241b4622d60d27c84cbf53f97f270167ad5f48498411. The source refreshes the asset. [Download prices](https://github.com/Johnbrick123/sp500-data/releases/download/data/prices.parquet) · [Download historical membership](https://github.com/Johnbrick123/sp500-data/releases/download/data/membership_intervals.parquet)

The label snapshot contains 322 listed supplier–customer links inferred from filings. Each row retains the fiscal year and primary filing URL. Its SHA-256 is e0df8c0aab1dca43bc15dbb0194f7de9e6e34f8a9d65b17299c776af0457f62c. The labels emphasize large, named counterparties. A later-filed annual report verifies the reporting period retrospectively. A fiscal-year disclosure does not establish that exposure was constant on every trading date. [Download labels](https://raw.githubusercontent.com/GerritPro/edgar-supply-chain/main/data/edges.csv)

The two Mendeley V2 workbooks were downloaded and matched both publisher SHA-256 hashes. The local manifest records both hashes and individual download URLs. The workbooks provide a historical benchmark, ending before this filing cohort. Their return-derived networks are unsuitable as independent business-relationship labels. [Siudak, The multiplex stock market network, V2](https://data.mendeley.com/datasets/kc5chp4tzd/2)

## Experiments

Install the packages in `requirements-research.txt`. Place the bulk file at `data/real/prices.parquet` and the membership file at `data/real/membership_intervals.parquet`. Run these modules from the repository root.

1. `python -m experiments.large_network` uses end-2024 membership and at least 230 valid 2024 returns. It estimates factor exposures and residual scales in 2024. It compares 48 configurations on first-half 2025 prices and one customer partition, then uses the second half and disjoint customers for evaluation. A 90% observed-return requirement applies separately in each half. It assigns finance-sector proxies using each stock's highest 2024 correlation with one of 11 sector ETFs. Each supplier is compared with up to ten same-proxy peers nearest in standardized log volatility and log dollar turnover, excluding other labeled suppliers for the same origin. Matching is approximate and has no market-cap measure. The outcome averages ties as half a win and weights customers equally.
2. `python -m experiments.recovery_limits` tests 20 independent networks per regime, records the true source, lag and support, and estimates edge stability by resampling within-block lag products. The values describe this simulator and its chosen edge budget.
3. `python -m experiments.download_supplier_prices` caches daily adjusted-close records for filing-network endpoints outside the index sample. `python -m experiments.supplier_replication` evaluates a second family of scores among non-index suppliers. It tunes only the share (10%, 25% or 50%) of a blend contributed by immediate and next-day event responses. The remaining weight comes from ordinary correlation. The second-half test has disjoint supplier labels from development and from the index-supplier experiment. Customers can recur. The candidate universe is conditioned on appearance somewhere in the filing dataset. That study evaluates reranking within a screened universe.

All relationship scores are retrospective. An edge links two ticker labels. Multiple share classes, renamed companies, stale symbols, missing prices or misextracted disclosures can affect results. No missing price is forward-filled. A confirmed business relationship is independent evidence for the label. Causal transmission requires additional identification.

## Earnings-calendar replication inputs

Run `python -m experiments.download_earnings_calendar` after preparing `counterparty_test_prices.csv`. The download queries Nasdaq's daily earnings calendar for the panel's 2025 SPY sessions. The local raw cache is keyed by date, and `nasdaq_origin_earnings_2025.csv` contains the subset for calendar-year test customers. The response's as-of date must agree with the requested date. The snapshot includes reported EPS, fiscal quarter, reported surprise and the vendor's timing field. [Nasdaq earnings calendar](https://www.nasdaq.com/market-activity/earnings)

Run `python -m experiments.customer_earnings_windows --replication` for the expanded results. Four distinct calendar dates with numeric reported EPS and four distinct fiscal-quarter labels are required. Coverage failures and original pilot issuers remain visible in `earnings_replication_coverage.csv`. The model uses date-level windows because the timing field may be unspecified. Its signed response score and two-session measurement windows match the original study. The EPS-surprise variant requires four numeric surprises. Historical calendar values are retrospective and may reflect vendor corrections.

As a spot check outside the original pilot, the first 2025 calendar dates for American Airlines, Apple and AbbVie agree with their quarterly results releases. This verifies three individual entries. [American Airlines results](https://news.aa.com/news/news-details/2025/American-Airlines-reports-fourth-quarter-and-full-year-2024-financial-results-CORP-FI-01/default.aspx) · [Apple results](https://www.apple.com/newsroom/2025/01/apple-reports-first-quarter-results/) · [AbbVie results](https://news.abbvie.com/2025-01-31-AbbVie-Reports-Full-Year-and-Fourth-Quarter-2024-Financial-Results)

## Screen a company using a new price panel

The local `data/real/counterparty_test_prices.csv` contains the assembled adjusted-close panel for the sector-adjusted experiment. To rebuild it from the cached inputs with the research dependencies installed, run `python -c "from experiments.supplier_replication import chart_prices, DATA; chart_prices()[0].to_csv(DATA/'counterparty_test_prices.csv',index_label='Date')"`. The inference command reads only prices. Filing URLs and test labels remain in `sector_shock_holdout.csv` for subsequent scoring.

```powershell
python -m experiments.screen_company data/real/counterparty_test_prices.csv LRCX --market SPY --sector-etfs XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY --method event --start 2025-01-01 --end 2025-12-26
```

This reproduces the Lam Research ranking. The sector-adjusted event model was checked against all 47 archived filing-pair ranks, candidate counts and shock counts. Sector selection and scaling use only calibration returns.

From the repository root, run the command below with a trading-session CSV containing a Date column, the market benchmark and one adjusted-close column per company. Select the origin and candidates before inspecting scores. Supply the whole preceding calendar year for calibration. The tool requires 230 paired calibration returns and 90% individual evaluation-period coverage. Use a consistent trading calendar across firms.

```powershell
python -m experiments.screen_company data/real/us_large_caps_2022_2025.csv NVDA --market SPY --start 2025-07-01 --end 2025-12-31
```

Add `--output ranks.csv` to save the full table. The console displays up to ten rows. The score combines within-universe percentile ranks of absolute market-adjusted correlation (90%), same-session event response (5%) and next-session event response (5%). Changing the candidate universe can change the ranks. The event count is shared across candidates for one origin; missing candidate observations may reduce the usable pairwise count. A small event count weakens interpretation of either response component. The score estimates relative priority for investigation rather than a probability of a supply agreement. On the archived evaluation residuals and identical candidate rosters, the screening function reproduced all 7,882 ranks across 54 origins.

## General Motors supplier awards, 2022

The test uses the Mendeley workbook's stock prices and S&P 500 index levels. The five labels in `data/real/gm_2022_award_crosswalk.csv` are distinct listed companies represented in the 2022 Supplier of the Year table. The table has 107 named recipients including two dual winners. We used one documented recipient per parent, counting Jack Morton once for Interpublic. Coverage is conservative. We omitted Overdrive-only awards and made no inference from ambiguous names or the absence of an award. [GM award announcement, March 24, 2023](https://news.gm.com/home.detail.html/Pages/news/us/en/2023/mar/0324-soy.html) · [Mendeley price panel](https://data.mendeley.com/datasets/kc5chp4tzd/1)

Before scoring we fixed calendar 2021 for calibration and 2022 for evaluation. The primary endpoint is the number of mapped suppliers in the first 25 candidates under the existing blend. We also report median rank, correlation alone, the unblended event score and a harder comparison with the 20 unlabeled companies closest in 2021 absolute GM return correlation and volatility (Euclidean distance between percentile ranks). All dates precede the awards announcement. The study checks a historical relationship over the award year. It does not date when each supplier first became publicly known.
