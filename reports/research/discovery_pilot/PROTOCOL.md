# Twelve-origin discovery pilot

Can a ten-name daily screen recover direct commercial relationships for customers outside the project's existing relationship ledgers? The return window is historical. The enrollment and review order are prospective with respect to collecting the pilot labels.

## Enrollment and scoring

Use the correlation review's frozen 2025 panel, the H2 evaluation window and its split-block coverage rule. Draw twelve origins from the December 2024 index roster after excluding both endpoints of the listed filing and case-study ledgers. The code records the precise exclusions. Order eligible ticker strings by SHA-256 with the fixed prefix in the script. Admit every price-eligible stock on the common panel as a possible counterparty, except the origin itself. This includes firms with charts collected to cover earlier supplier studies.

Use the full-window absolute market-adjusted Pearson correlation, absolute Spearman correlation, shock response and 90/10 blend defined in the correlation review. Take exactly ten per method, breaking score ties by ticker. A fifth ten-name list sampled by deterministic hash provides a uniform baseline per origin. Overlaps receive one review and count for every method selecting the pair. Commit the complete roster, eligible origins, method key and deduplicated shuffled queue before retrieving evidence. Review from the queue with method and rank withheld.

## Filing audit

Use one primary document for every candidate at an origin, the original annual 10-K covering October 1, 2025 (20-F or equivalent annual filing if applicable). Search the full filing for each candidate's issuer name and identifiable trading name, case-insensitively. Inspect each matching passage for the entities, roles and in-window timing. Record the document, aliases and dispositions so the search can be reproduced. A named service, purchase, supply, licensing, distribution or lease agreement in either direction qualifies if active during July–December 2025. A documented material sale to a named customer during the fiscal year counts if the filing also supports overlap with H2. Subsidiaries count when ownership and timing can be verified. Common sector, co-membership, peer tables, investments, pending acquisitions, competition and generic mentions are insufficient. Record explicit denial of an in-window tie separately. If there is no qualifying passage, leave the case unresolved. Record retrieval or identity failures separately.

This first pass measures what an origin's annual filing can verify at identical document-search effort. Unnamed customers, subsidiaries with different names and ties visible only in other sources can be missed. A broader two-sided primary-record audit would measure a different verification budget.

## Analysis

Report counts, unique review burden, confirmed links per ten, unresolved and contradicted cases by method. Resample the twelve origins jointly across methods 10,000 times with seed 20261211 for percentile intervals of paired differences from Pearson. Prefer another daily method only if it adds at least one confirmed link per ten on average and the paired interval excludes zero. An all-zero difference is descriptive of these observations. Report limited power and shared firms/windows. A missing document makes that origin incomplete for all methods.

Recreate the frozen queue with `python -m experiments.freeze_discovery_pilot` from the project root with research dependencies installed.
