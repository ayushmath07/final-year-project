# Can price surprises reveal customers of Chinese suppliers?

**Checkpoint before ranking.** Four two-year price panels are prepared. We have inspected the disclosure file's schema only. The [model and proof](THEORY.md) concern a constructed market. They establish no empirical advantage for this method.

## Data and evaluation

Run `python -m experiments.echo_inputs` from the repository root with Python 3.11, NumPy, pandas, requests and DuckDB 2.0.1. The script downloads the [A-share archive](https://github.com/noblechang/a-share-data/releases/tag/FREE_DATA_v0), verifies its SHA-256 and reconstructs adjusted returns for 2017, 2019, 2021 and 2023 plus each preceding year. It requires consecutive trading sessions and applies adjustments by effective date. The raw archive and derived price panels stay in the local build directory.

The independent source for evaluation is [Yun Ji, Mendeley Data, version 1](https://doi.org/10.17632/m8c85rdtr8.1) (CC BY 4.0). Save [baseline.dta](https://data.mendeley.com/public-files/datasets/m8c85rdtr8/files/73e5928c-8775-4e1b-ad50-f01c0be87a07/file_downloaded) under `reports/_build/exposure_paths/`. Selection for the underlying study and limits on customer disclosures restrict coverage. An unmatched pair may still do business.

The [evaluation code](../../../experiments/echo_validation.py) requires frozen top-50 predictions across every year before opening the records. The primary question is how many disclosed supplier-to-buyer links we recover at ten checks per eligible supplier-year, compared with absolute Pearson correlation at the same budget. We will report the reverse direction, other budgets, unique pairs, coverage losses and a perfect-ranking upper bound separately. This is retrospective reconstruction.
