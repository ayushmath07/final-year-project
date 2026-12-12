# Forecasting future subcontracts from masked daily totals

## Question and lock

Can a screen given two sets of marginal activity series recover which pairs will appear in independent later records? Test exactly 100 global leads per method per cohort (secondary 50, 250, 500). Use 2021 activity and H1 2022 labels for development. Freeze the method before downloading H1 2024 and H1 2026 outcomes, using calendar 2023 and 2025 activity respectively. The H2 2024 and H2 2025 top hundred per month appeared in the project's earlier federal study. Neither half is an outcome here. The 2025 feature panel overlaps those earlier inputs. All are retrospective database snapshots, with future award dates and potentially backfilled records. No point-in-time trading claim.

## Data and permissible inputs

Use [USAspending's spending_by_award endpoint](https://api.usaspending.gov/docs/endpoints) with contract types A through D and subaward mode. Fetch ten pages of 100 descending by subaward amount per calendar month. Remove exact duplicates and retain largest positive value for the same award, subaward identifier, date and UEI pair. Require two distinct 12-character alphanumeric UEIs. The API's internal_id alone is not a unique row key. These are reported award amounts, not cash payments. The selected sample excludes smaller transactions and missing IDs, can contain revisions, and may include public and nonprofit entities. UEIs identify registered entities, not consolidated parent groups.

Aggregate separately for each prime and each subcontractor on each date, including zeros. Round positive totals to the nearest half power of two in log space (floor input at one dollar). Strip transaction identifiers, paired identities, names, descriptions, counts and exact amounts. Only these marginal series enter scoring. All nonself pairs qualify. A true underlying transaction contributes to both margins, deliberately providing an accounting signal. Expose historical pair labels only to evaluation. Future labels are from the same system at separate dates, not an independent audit of the filings.

## Method

For each day, compare all active outgoing and incoming totals. Set K(i,j) to the smaller divided by the larger. Divide each entry by the geometric mean of its row and column sums. Take log(1 + 10 times that normalized value). Sum over days, discard the largest contribution and divide by the fourth root of the product of active-day counts. No correlations enter. This favors several agreements on relatively unambiguous dates. It can miss small relationships inside highly diversified entities. Compare absolute daily Pearson, absolute log1p Pearson, binary Pearson, raw Pearson requiring two common dates, active-day product and shared-day count. Use descending scores rounded to ten decimals after independent axis permutations from NumPy seed 83017. Report tie sensitivity and additional minimum-support comparisons separately.

## Verification

A hit is a distinct ordered UEI pair with a qualifying subaward in the following six months. Pool the two fixed lists of 100 and report each separately against conventional absolute Pearson. Also show the previously masked activity-year recovery, other prime award IDs absent from the entire input year, and hits absent from historical pairs. Repeated awards within a cohort count once. Report recurring pairs across tests. A zero control is an undefined ratio. The tenfold contrast is proposed hits minus ten times control hits. Check buyer concentration and random resolution of ties. This experiment concerns federal procurement recurrence from masked award flows. It cannot demonstrate stock-price-only recovery or newly formed contracts.
