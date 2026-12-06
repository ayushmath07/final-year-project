# Correlation and shortlist research review

Independent review of `origin/phase-b` at `f884253`, published on
`research/correlation-review`. The original manuscript and experiment outputs are
preserved. This folder adds a retrospective benchmark of shortlist attrition,
separate-date correlation, robust correlation and equal-budget recovery.

- [Research memo](MEMO.md): diagnosis, alternatives, recommendation and next decision.
- [Detailed research notes](RESEARCH_NOTES.md): intervals, examples, costs and limitations.
- [Frozen protocol](PROTOCOL.md): design fixed before the price-scoring run.
- [Test summary](test_summary.csv): top-ten documented recoveries and paired intervals.
- [Development selection](selection.json): shortlist-size choice and input hashes.
- [Window metrics](test_windows.csv), [coverage](test_coverage.csv),
  [shortlist ceilings](test_ceilings.csv), [stability](test_stability.csv),
  [timings](test_timing.csv) and [final leads](test_leads.csv).
- `test_ranks.csv.gz` contains every comparable candidate's scores and ranks.
- [Selection simulation](selection_null.csv): independent Gaussian returns with no links.
- [Document reuse counts](document_reuse.json): opportunities to reuse source retrievals.
- [Roster effect](roster_effect.csv): a post-protocol diagnostic holding H2 correlation
  scores fixed while comparing the full panel with supplier participants.
- [Vectorization check](vectorization_check.json): coefficient and top-ten agreement
  across all 82 lists. [Conditional gate stability](gate_conditional_stability.csv)
  holds the A shortlist fixed, so its overlap is easier to obtain than full-roster overlap.

## Reproduce without large downloads

The two `prepared_*.parquet` files contain clipped, standardized daily market
residuals, with each evaluation year's factors fitted only on the preceding
calendar year. They include the prior-year returns needed for the earlier-window
check. [Prepared manifest](prepared_manifest.json) records their checksums and
the hashes of the source price snapshot, labels, archived cohorts and 188 chart
snapshots. The inference uses returns only; documentary labels enter evaluation.

From the repository root in a virtual environment:

```sh
python -m pip install -r requirements-research.txt
python -m experiments.correlation_review --stage development --prepared
python -m experiments.correlation_review --stage test --prepared
python -m experiments.summarize_correlation_review
python -m pytest -q
```

Development and test are separate commands. The test command checks the code and
input fingerprints against `selection.json` before scoring. Regenerating development
overwrites its outputs and selection deterministically; it does not create a new
independent test. Timing values depend on hardware and should not match exactly.

## Rebuild residuals from original inputs

Follow [the existing acquisition notes](../large_network/DATA.md) for
`data/real/prices.parquet` and `data/real/edgar_edges.csv`. Keep the committed
`universe.csv`, supplier-development/test cohorts and FY2026 windows. Do not rerun
the original experiments merely to prepare this audit, since that would overwrite
the archived cohorts. Populate the chart cache and run:

```sh
python -m experiments.download_supplier_prices
python -m experiments.correlation_review --stage development
# Commit selection.json before examining the test outputs.
python -m experiments.correlation_review --stage test --prepared
```

Vendor histories can change. Rebuilt data need to match the recorded hashes for
exact numerical reproduction. The derived panels supply a small frozen input for
the review even if those source histories are refreshed.

The December 6, 2026 download has SHA-256
`6ef9671e9fed082d9614ffb83fe8696e3b1ce4229b4eeeeeccbba76708a7142e`,
12,317,640 rows and 1,898 ticker labels through December 3, 2026. It differs from
the original notes' November 30 snapshot. Scoring still stops within each frozen
evaluation window. This benchmark does not overwrite the original published results.
PCRX, PSNL, SITM and VAL returned no adjusted charts. The latter three affect
two development labels (SITM) and three H2 labels (PSNL/VAL). Their coverage rows
remain in the denominator. Six H2 origins have zero shocks in A, leaving the
fixed gate with arbitrary tied scores. Event rank agreement is undefined in
constant-score blocks; those entries remain missing, rather than being called stable.

Validation on the saved run: 44 tests passed. The optimized Pearson statistic
matched every test list's top ten, with a maximum coefficient difference of
4.44e-16. Wall times in the committed CSVs are measurements on this machine.

## Interpret the outputs

K is ten final reviews per customer and fiscal-end list. `correlation`, `event`,
`blend` and `spearman` use the full original evaluation window. `correlation_B`
uses only the later block. `gate50_corr_A` reuses the earlier selection block;
`gate50_corr_B` separates selection and ranking dates; `gate50_corr_prior` uses
the preceding year. `gateselected_*` uses the shortlist size selected on H1
development. A null `selected_M` means use all candidates.

Every method begins with the same coverage roster within a window. Gate exclusions
receive rank N+1 and cannot enter the final ten. Five sessions separate A and B;
lag products do not cross their boundary. The practical full-window comparison
uses more observations to estimate correlation than the split method. The
`correlation_B` control isolates the cost of the gate with ranking data held equal.

`hits` counts archived filing-derived labels in the top ten, not the probability
that an unfamiliar pair is a supplier. `audited_hits` flags membership in the
existing 16-pair FY2025 primary-source audit only; it is not a new audit and that
subset was partly selected by rank. No equivalent complete FY2026 source-audit
ledger is supplied here. Unlabeled leads remain unresolved.

Intervals resample distinct customers, preserving all their fiscal-end windows.
The summary's differences are customer averages of hits per list or recall,
not intervals on the raw pooled hit counts. Shared suppliers and market dates
remain sources of dependence. Stability reports rank reproducibility, which is
different from business-link recovery.

Unique-pair review counts show an upper bound on repeated searches avoided across
overlapping windows. Reuse is valid only when a source covers all relevant periods;
the commercial period still needs checking. The document counts measure repeated
retrievals, not hours of adjudication saved.
