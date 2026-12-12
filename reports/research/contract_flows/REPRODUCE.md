# Reproduction and file guide

Use Python 3.13, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, requests and pytest. The repository research requirements include these dependencies. From the repository root run:

```sh
python -m experiments.flow_replay
python -m pytest -q tests/test_contract_flows.py
```

The replay uses a temporary folder for all regenerated procurement outputs. It compares each one with the published version, with 1e-10 absolute and relative tolerance for floating point. No issuer names, exact transaction amounts or outcome rows are required by the scorer once the activity matrices have been constructed.

For a new extraction in a separate checkout, move the archived output directory aside, then run the commands below. The remote source is revised and paginated. Later downloads can differ. The frozen tables in this folder define the reported results. Keep the predictor and evaluation steps separate on new years.

```sh
for y in 2021 2023 2025
do
  python -m experiments.contract_flows "$y"
  python -m experiments.flow_rank rank "$y"
  python -m experiments.flow_support "$y"
  python -m experiments.contract_flows "$((y+1))" 6
  python -m experiments.flow_rank evaluate "$y"
  python -m experiments.flow_audit "$y"
done
python -m experiments.flow_report
python -m experiments.flow_budget
```

For the stock transfer diagnostic, copy the archived stock_returns.csv.gz into the new output directory or run `python -m experiments.flow_stock prepare PATH_TO_PRICES_PARQUET` using the [quote snapshot](../state_paths/PROTOCOL.md). Then run `python -m experiments.flow_stock rank` and `python -m experiments.flow_stock evaluate`.

- **flows_YEAR_MONTHS** holds the cleaned [USAspending](https://api.usaspending.gov/docs/endpoints) data, with month count 12 for activity and 6 for outcomes. The logged amount is the reported positive obligation in the selected record, without a claim about net spending. A UEI can have spelling variants.
- **leaders_YEAR** holds the first 500 predictions for each primary and comparison ranking. **evaluation_YEAR** appends the four outcomes. **ties_YEAR** contains cutoff diagnostics. Intervals here describe uniform sampling among tied scores only. Omitted support thresholds have fewer eligible pairs than the requested budget.
- **support_YEAR** holds the fixed 100 slots under minimum activity rules and the raw dollar and three-date log comparisons. **support.csv** aggregates them over the two tests.
- **evidence.csv** lists each primary-budget match for each method with the earliest qualifying future record and an award link. A different-award flag checks *any* qualifying record and may require consulting the separate six-month table. **contrast.csv** gives fixed-list group resampling diagnostics.
- **stock_rank** and **stock_pairs.csv** cover the separate stock experiment. No stock results enter the contract rankings.
