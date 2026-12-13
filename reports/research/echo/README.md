# Can price surprises reveal customers of Chinese suppliers?

**The primary rule found 12 documented customers versus 23 for correlation in 2,450 checks.** We published the [prediction checkpoint](https://github.com/ayushmath07/final-year-project/commit/3eb554e561c3b6a310c59c0e19a98378f46cb60d), [protocol](PROTOCOL.md) and [archive checksums](freeze.json) before reading the disclosure rows. The [model and proof](THEORY.md) and [upper bound for sparse responses](LIMIT.md) concern idealized markets.

| Year | Supplier-years | Eligible links | Echo hits | Pearson hits |
|---|---:|---:|---:|---:|
| 2017 | 46 | 55 | 1 | 5 |
| 2019 | 92 | 122 | 5 | 9 |
| 2021 | 107 | 144 | 6 | 9 |
| 2023 | No records | — | — | — |
| Total | 245 | 321 | 12 | 23 |

The 1,833 source observations end in 2021. We retained the 2023 predictions with no outcome evaluation. Of 433 records in the selected years, 321 had both endpoints in the corresponding price universe. They represent 279 distinct pairs. The primary rule found 12 distinct pairs and Pearson 21. The fixed-budget ratio was 0.52×. A perfect list could have recovered 321 links, so a tenfold improvement over 23 was arithmetically possible. We did not achieve it.

Six hits overlapped, six were unique to the calendar rule and 17 were unique to Pearson. Resampling 190 suppliers with all their years gave a central 95% range of −21 to −2 for the difference in hits. Cutoff ties did not change either total. A random ordering would average 1.09. Reversing the query produced eight hits versus 15 at 2,630 checks. Of 12 documented pair-years with absolute sample correlation at most 0.05, the primary method found none.

Removing same-day responses left zero hits. Counting same-day extremes alone gave 12, with a range of 10 to 17 over ties. The timing-only rule also found 12, Manhattan distance found 23 and market-adjusted Pearson found 24. The evidence is consistent with simultaneous movements, and gives no reliable basis for inferring delayed commercial transmission.

[Coverage](coverage.csv) · [Pair ranks](edge_ranks.csv) · [All budgets](results.csv) · [Tie bounds](ties.csv) · [Paired comparisons](paired.csv) · [Observed coefficients](coefficients.csv)

## Data and evaluation

Run `python -m experiments.echo_inputs` from the repository root with Python 3.11, NumPy, pandas, requests and DuckDB 2.0.1. The script downloads the [A-share archive](https://github.com/noblechang/a-share-data/releases/tag/FREE_DATA_v0), verifies its SHA-256 and reconstructs adjusted returns for 2017, 2019, 2021 and 2023 plus each preceding year. It requires consecutive trading sessions and applies adjustments by effective date. The raw archive and derived price panels stay in the local build directory.

The independent source for evaluation is [Yun Ji, Mendeley Data, version 1](https://doi.org/10.17632/m8c85rdtr8.1) (CC BY 4.0). Save [baseline.dta](https://data.mendeley.com/public-files/datasets/m8c85rdtr8/files/73e5928c-8775-4e1b-ad50-f01c0be87a07/file_downloaded) under `reports/_build/exposure_paths/`. Selection for the underlying study and limits on customer disclosures restrict coverage. An unmatched pair may still do business.

The [evaluation code](../../../experiments/echo_validation.py) requires frozen top-50 predictions across every year before opening the records. Each eligible supplier-year receives ten checks, with every other covered stock a candidate. This is retrospective reconstruction.

For an offline recount, use `python -m experiments.echo_validation --published`. The [three-column extract](disclosures.csv) is adapted from Yun Ji's [Mendeley Data v1](https://doi.org/10.17632/m8c85rdtr8.1) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected the study years, retained year and company codes, normalized the codes and sorted the rows. Running without the flag also checks equality against the source file.

## Reproduction

Use `python -m pip install -r requirements-research.txt` in an isolated environment. The original run used Python 3.11, NumPy 1.26.3, SciPy 1.15.1, pandas 2.1.3 and DuckDB 2.0.1.

1. Reconstruct prices using `python -m experiments.echo_inputs`. The source is about 928 MB before extraction.
2. Run `python -m experiments.echo_rank` to recompute all methods and compare with the published rankings and cutoff ties. The original creation option `--freeze` refuses to replace an existing manifest.
3. With the verified disclosure file in place, `python -m experiments.echo_validation` checks all prediction archives, then reads the dated rows and writes coverage, pair ranks and aggregate counts. This step can run without price data. Ranks of 51 mean outside the first 50.
4. Run `python -m experiments.echo_audit` with the price panels for cutoff tie ranges, paired resampling and the signed Pearson coefficients of the eligible pairs.

The prediction files contain derived rankings and scores. Neither raw download is redistributed. Under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), any published matched rows derived from Ji's file are filtered by year, normalized, deduplicated, screened for coverage and supplemented with study rankings.
