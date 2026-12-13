# Can price surprises reveal customers of Chinese suppliers?

**Prediction checkpoint.** The [protocol](PROTOCOL.md) and [four annual prediction archives](freeze.json) specify all eleven rankings before evaluation. Only the schema of the disclosure file has been inspected at this point. The [model and proof](THEORY.md) concern a constructed market. They establish no empirical advantage for this method.

## Data and evaluation

Run `python -m experiments.echo_inputs` from the repository root with Python 3.11, NumPy, pandas, requests and DuckDB 2.0.1. The script downloads the [A-share archive](https://github.com/noblechang/a-share-data/releases/tag/FREE_DATA_v0), verifies its SHA-256 and reconstructs adjusted returns for 2017, 2019, 2021 and 2023 plus each preceding year. It requires consecutive trading sessions and applies adjustments by effective date. The raw archive and derived price panels stay in the local build directory.

The independent source for evaluation is [Yun Ji, Mendeley Data, version 1](https://doi.org/10.17632/m8c85rdtr8.1) (CC BY 4.0). Save [baseline.dta](https://data.mendeley.com/public-files/datasets/m8c85rdtr8/files/73e5928c-8775-4e1b-ad50-f01c0be87a07/file_downloaded) under `reports/_build/exposure_paths/`. Selection for the underlying study and limits on customer disclosures restrict coverage. An unmatched pair may still do business.

The [evaluation code](../../../experiments/echo_validation.py) requires frozen top-50 predictions across every year before opening the records. The primary question is how many disclosed supplier-to-buyer links we recover at ten checks per eligible supplier-year, compared with absolute Pearson correlation at the same budget. We will report the reverse direction, other budgets, unique pairs, coverage losses and a perfect-ranking upper bound separately. This is retrospective reconstruction.

## Reproduction

Use `python -m pip install -r requirements-research.txt` in an isolated environment. The original run used Python 3.11, NumPy 1.26.3, SciPy 1.15.1, pandas 2.1.3 and DuckDB 2.0.1.

1. Reconstruct prices using `python -m experiments.echo_inputs`. The source is about 928 MB before extraction.
2. Run `python -m experiments.echo_rank` to recompute all methods and compare with the published rankings and cutoff ties. The original creation option `--freeze` refuses to replace an existing manifest.
3. With the verified disclosure file in place, `python -m experiments.echo_validation` checks all prediction archives, then reads the dated rows and writes coverage, pair ranks and aggregate counts. This step can run without price data. Ranks of 51 mean outside the first 50.
4. Run `python -m experiments.echo_audit` with the price panels for cutoff tie ranges, paired resampling and the signed Pearson coefficients of the eligible pairs.

The prediction files contain derived rankings and scores. Neither raw download is redistributed. Under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), any published matched rows derived from Ji's file are filtered by year, normalized, deduplicated, screened for coverage and supplemented with study rankings.
