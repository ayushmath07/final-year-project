# Reconstructing fuel delivery links after mine disruptions

This benchmark uses monthly electricity fuel deliveries and independently reported quarterly mine production. The ranked targets are power plants. The labels record which mines physically supplied those plants in the preceding year. The methods receive total deliveries at each plant without origin identifiers. The test concerns operating quantities in an observed supply network. Stock prices and investor information dates would be needed for a separate market study. [Withdrawal-order design](PROTOCOL.md) · [Production-collapse design](PRODUCTION_PROTOCOL.md)

The versioned PUDL fuel table and mine dictionary lacked populated MSHA identifiers before 2025 in the pinned build. An audit found 6,835 rows marked coal in 2024, zero with a populated identifier after the PUDL join. We rebuilt historical labels from the original annual Form 923 worksheets. The repair changes the verification data and keeps enrollment, past aggregate deliveries and scoring rules fixed. Tables without identifiers give no recovery denominator and cannot evaluate the rankers. [EIA survey](https://www.eia.gov/electricity/data/eia923/) · [PUDL input hashes](source_files.json)

The recovered archive contains 83,395 mine–plant–month records representing 3,517 distinct delivery links between 782 mines and 419 plants in 2014–2024. The archived source manifest identifies the original annual files. All four top-ten outputs had identical order and scores before and after the label repair. [Source manifest](raw_shipment_sources.json) · [Identified shipments](coal_shipments.csv.gz) · [Ranking comparison hashes](ranking_invariance.json)

## Results

The corrected withdrawal analysis enrolled ten development orders and two holdout orders. Seven covered shipment links appeared in development, and both methods found zero of them within 100 review slots each. None of the holdout orders had a documented pre-event supplier link, so their rankings provide no recovery comparison. Only five development orders had comparable source production records. The median year-over-year change in their following quarter was −19%. [Development orders](orders_development_summary.csv) · [Holdout orders](orders_holdout_summary.csv)

The production-collapse design enrolled 83 development events and 22 holdout events. The 22 holdout events came from 20 mines and screened 185–220 plants per event. Across these events, 42 link instances were covered and 18 represented at least a quarter of the plant's prior-year coal heat. Fifteen events had at least one covered link.

| Method | Development hits in 830 reviews | Holdout hits in 220 reviews | Holdout high-exposure hits |
|---|---:|---:|---:|
| Prior-quarter absolute Pearson | 13 | 5 | 4 |
| Aggregate receipt shortfall | 4 | 4 | 2 |
| Historically standardized shortfall | 5 | 2 | 0 |

The held-out shortfall score recovered one fewer link than Pearson, a difference of −0.05 hits per ten [−0.20, +0.10] using a paired mine bootstrap. The corresponding standardized-score difference was −0.14 [−0.36, +0.05]. Removing the one mine with most recoveries pooled across methods left three Pearson hits and two hits for each shortfall score. A perfect ranker could recover 41 of the 42 links at this budget, capping the measured gain at 8.2× Pearson. [Development results](production_development_summary.csv) · [Holdout results](production_holdout_summary.csv) · [Verified holdout edges](production_holdout_edges.csv)

## Where the aggregate signal went

Of 30 covered holdout links with both comparable total receipts and positive focal receipts in the prior season, 26 lost at least 10% of their focal heat. In eight of those 26, extra receipts from other sources offset at least three quarters of the focal loss. In six, the extra receipts offset the entire loss. The same three counts were 112, 38 and 28 in development. This directly shows how total receipts can mask a documented dependency. The comparison measures joint changes in deliveries and cannot establish what caused each decision to use a different supplier. [Development replacements](production_development_replacements.csv) · [Holdout replacements](production_holdout_replacements.csv)

For example, Tampa Electric's Big Bend plant reported around 1.35 million MMBtu from MC #1 in the fourth quarter of 2020 and zero from that mine in the fourth quarter of 2021. Total coal deliveries went from 2.69 million to 3.22 million MMBtu between those quarters. A ranking based on falling total deliveries has no direct sign of the missing focal shipment in this case. [Official mine identification](https://www.epa.gov/sites/default/files/2018-01/documents/epa_cmop_gassy_mine_profiles_2007-2015_final.pdf#page=43) · [Official plant identification](https://mbrweb.ferc.gov/SearchMBRAssetAppendix/AssetAppendixDetails?AssetAppendixId=13101)

The exposure bounds were sensitive to the assumed limits. With replacement limited to 25% of baseline heat and other shifts limited to 15%, the measured prior-season share fell within the calculated bounds for 19 of 30 covered holdout observations. One interval was empty. At a 50% replacement allowance and the same disturbance allowance, 24 observed shares fell within the intervals. These figures test the proportional-cut assumption and the specified caps together. They do not supply validated caps or causal certification for an individual pair. [Sensitivity grid](production_holdout_bounds.csv)

## Reproduce

Install `requirements-research.txt`. Retrieve the versioned tables and MSHA records using `python -m experiments.download_fuel_network`. The archived mine shipment table supplies historical labels. To rebuild it from the official annual files, run the receipts download and extractor below. Run the two designs for both development and holdout.

```sh
python -m experiments.download_fuel_network --receipts 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024
python -m experiments.extract_eia_mine_shipments
python -m experiments.fuel_disruption development
python -m experiments.fuel_disruption holdout
python -m experiments.fuel_disruption development --design production
python -m experiments.fuel_disruption holdout --design production
```
