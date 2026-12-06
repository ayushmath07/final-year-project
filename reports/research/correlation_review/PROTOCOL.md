# Correlation review experiment protocol

Frozen before running this experiment. Base: `origin/phase-b` at
`f884253e84b1b720bfece182c53175bdbbe12d3d`. All cohorts and published outcomes
already exist in the repository; this is a retrospective diagnostic, not a fresh
holdout or a preregistered confirmation.

## Question and decision

Does a shock shortlist discard useful leads, and does reusing its selection
returns overstate the apparent correlation of the retained names? Keep
full-universe correlation as the default unless a separate-date shortlist
preserves documented recovery at an equal final review budget. Rank stability
alone is insufficient.

## Data and roster

Use the archived H1 2025 supplier-development labels, H2 2025 supplier-test labels,
and FY2026 customer and fiscal-end groups from `overnight_fy2026.csv`. Deduplicate
customer, supplier and end date within each cohort. Include the baseline index
universe and every available supplier-chart endpoint, excluding market and sector
ETFs and the origin. This is the same starting roster for every method within a
window. It is broader than the original H2 supplier-only pool, but is still a
retrospective convenience universe, not all listed companies. Independently
reported links outside these frozen labels remain unlabeled.

Use adjusted close log returns on SPY sessions. Exclude `carried-patch` rows.
Fit each firm's intercept, SPY exposure and residual scale using only the
preceding calendar year with at least 230 paired returns. Preserve missing
outcomes and clip standardized residuals at eight, matching the daily screen.
Require at least 90% individual coverage in each estimation block and 230
prior-year observations. Fix this common coverage roster before scoring. Record
all uncovered labels and input hashes; do not silently change the denominator.

Split each evaluation window into adjacent blocks A and B at its session
midpoint, omitting five sessions immediately before the midpoint from A. B
starts at the midpoint. Lag-one event products are formed within each block,
never across the gap. Full-window baselines use the complete original window.
The five-session gap is a conservative design choice, not an independence proof.

## Methods and fixed budget

All lists contain exactly K=10 names, with ticker order breaking score ties.
Absolute correlation is the existing clipped Pearson statistic. Event scoring
is the mean of within-roster percentile ranks of signed same-day and next-day
responses, with the existing threshold 2 and five-pseudo-observation denominator.
The current daily blend is 90% correlation and 10% event percentiles.

Compare full-window, full-universe correlation, event only and the current daily
blend. Also report full-window Spearman correlation as a fixed robust alternative,
and correlation on B alone as the equal-ranking-data control.

For a shock shortlist of M names selected on A, report three rerankings:
correlation on A (reuse diagnostic), B (separate dates), and the prior calendar
year (earlier dates). Non-shortlisted names cannot enter a final list. Include
fixed M=50 and an M chosen on development from {25,50,100,200,all}. Choose the
smallest M retaining at least 95% of the development documented links that
full-universe B correlation puts in its top ten; use all if no smaller choice
qualifies. Freeze this choice before computing test results. Do not tune a
correlation estimator or a stability weight on either test cohort.

The primary gate comparison is separate-date reranking versus full-universe B
correlation, because they use identical ranking returns. Full-window comparators
use more ranking observations and represent the practical alternative given the
entire price window; disclose that distinction. For chronological sensitivity,
report each direct method's A and B rankings and the gate's prior-year reranking.

## Outputs and interpretation

Report covered/total labels, documented hits in top ten, total review slots,
customer-averaged recall, and paired customer-bootstrap differences in hits per
list and recall (10,000 draws, seed 20261206). Resample distinct customers while
keeping their fiscal-end windows together. Overlapping suppliers and dates
remain dependencies not covered by these intervals. Deduplicated pair counts
are supplementary; do not present windows as independent customers.

Report top-ten overlap/Jaccard, Spearman rank agreement and median absolute
percentile-rank change between A and B, plus documented-link rank movements.
For each shortlist size record label retention and the ceiling on recoverable
links, separately from final ranking quality. Record mean selected absolute
correlation on A and B, with the corresponding full-roster means; this quantifies
selection sensitivity, not proof of statistical bias or a business tie.

Measure residual preparation and scoring time, and time just correlation
ranking versus shock selection plus selected correlation. Do not include the
expense of computing all baseline diagnostics in the proposed pipeline's time.
Report candidate correlations avoided as well as wall time. At equal K no method
automatically saves manual reviews. Deduplicate repeated customer-candidate leads
across overlapping windows and measure review slots avoided with no loss of
unique documented ties. A reusable evidence ledger is a separate efficiency
change; do not count unresolved cases as false ties.

## Smallest prospective experiment

After this diagnostic, freeze a new, independently enrolled candidate universe,
origins, date blocks, parameters and ten review slots per origin before acquiring
new test labels. Audit the union of methods' top ten with method and rank hidden
from the reviewer, recording source dates, legal identity, direction, period and
commercial role. Equal search time and the same direct-commercial-link rule
apply to every pair. Keep confirmed, explicitly contradicted and unresolved
separate. Change the default only if a challenger improves confirmed ties per
ten reviews across distinct origins with a paired interval above zero, or meets
a prespecified noninferiority margin while materially reducing measured cost.
