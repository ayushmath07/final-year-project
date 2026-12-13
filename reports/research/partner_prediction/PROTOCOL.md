# Predicting pairs absent from a year of recorded contracts

## Question

Can we predict links between a known buyer and a known vendor who have **no observed contract with each other** in a full input year? The earlier [screen of daily totals](../contract_flows/README.md) found 223 subsequent matches in 500 reviews. Only four were absent from those input years. Requiring absence first and refilling the lists gave [13 subsequent matches](../flow_novel/README.md). A three-step path count using the past graph found 37. Here past partner lists are available, so we evaluate graph and daily activity comparisons separately.

## Historical windows and prediction lock

Use 2017 activity to predict January–June 2018 and 2019 activity for January–June 2020. Use the same [USAspending query and cleaning](../contract_flows/PROTOCOL.md) as before, including ten monthly pages of 100 records by descending amount for both inputs and outcomes. These are separate historical periods, earlier than the development periods. They are drawn from the same reporting system. Firms can recur. Backfilled records preclude a real-time forecast claim. Prior publication of an observation in a database is distinct from whether it was used here.

The 2017 input contains 5,079 cleaned records, 626 buyers, 2,699 vendors and 3,290 distinct pairs. The corresponding 2019 counts are 6,893, 619, 2,726 and 3,499. Exclude all self pairs and every observed input pair. This leaves 1,686,089 and 1,683,699 possibilities. Use the fiscal identifiers as reported (UEIs), with no attempt to consolidate affiliated entities. Buyer and vendor roles define separate graph vertices. Require the same candidate universe for all methods.

Freeze the prediction code, [input and ranking hashes](freeze.json), both input files and both shortlists including every tie at rank 500 on GitHub before retrieving any 2018 or 2020 verification records. No output from either verification period enters selection or scoring. Main scores use only historical binary adjacency, without dates, amounts, names, correlations or prior-year outcome fitting. The two endpoint rosters are independently permuted using NumPy seed 83017 as in the earlier study. Round scores to ten decimals, rank in descending order and break ties in permuted row-major order.

## Method choice

For an absent pair, count three-edge paths connecting its endpoints through a vendor and a buyer. Call this count P. Let D count unordered pairs of those paths using distinct intermediate buyers **and** distinct intermediate vendors. Our designated rule is (buyer degree × vendor degree) to the one-quarter power times log(1 + P + D). This is a heuristic ranking. D measures redundancy under deletion of an intermediary. It does not imply statistical independence. We measure the contribution of D against the identical degree and logarithm rule with P alone, both counts without degree or logarithm, and D alone.

We developed the rule using the previously evaluated 2021, 2023 and 2025 panels. We tried path and degree variants and award-prefix similarity. At 100 slots per year the selected rule found 10, 13 and 16 matches. The one-path version found 9, 12 and 14, plain path counts 8, 9 and 15. Selection used these outcomes. The earlier periods are reserved for this retrospective validation. No claim that this functional form or its components are unprecedented.

## Comparisons and outcome

Use 19 rankings. The four above, degree product, raw paths, resource allocation through inverse intermediary degrees, buyer Jaccard, paths weighted by record counts, votes for co-vendors in an award, and sum of absolute Pearson similarities between the buyer's historical binary neighborhood and the previous buyers of the vendor. The last rule gives Pearson the same graph as our primary method. The award and record-count controls have additional historical information.

Daily comparisons are the prior repeat score, absolute Pearson on half-power rounded totals (primary conventional control), absolute log Pearson, active-day product, shared days, absolute log Pearson prioritizing three or five shared days, and absolute Pearson on exact daily totals. A support priority sorts qualifying pairs ahead of others and falls back to the same log Pearson if slots remain. In 2017 only 123 candidates have five shared days. Graph information for daily rules is limited to the common exclusion filter.

Primary budget is **100 per year**, secondary 50, 250 and 500 per year. Count a distinct ordered pair once per cohort if a qualifying later record exists. Report pooled and separate counts, alternative tie extrema and expected hits under uniform cutoff ordering, repeated pairs across years, buyer and vendor concentration, and exact input name overlaps under other IDs. Check the tenfold contrast as hits minus ten times conventional hits. Leave the ratio undefined when the denominator is zero. Report the best control, including graph controls. Additional diagnostics after opening the labels are exploratory.

An earlier unobserved award, a contract outside the monthly sample, company aliases or a corporate group can make an apparent new pair old. A later documented pair verifies that the UEIs appeared together. No conclusion about first-ever business, stock transmission, causation or a missing pair's actual absence follows.
