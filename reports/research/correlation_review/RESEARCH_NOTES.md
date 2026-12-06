# Correlation review and the next research decision

**Recommendation:** keep market-adjusted correlation over the full available
candidate panel as the main daily ranking method. Use rank stability as a
diagnostic and retain independently dated shocks as a separate discovery route.
The next investment should be an independent, blinded verification experiment,
with top-ten confirmed recovery as the objective.

## What is holding the project back

My strongest diagnosis is a mismatch between **reranking known supply-chain
participants** and **discovering an unfamiliar commercial counterparty**. The main
H2 supplier pool is enrolled from the filing network; it is not selected by stock
returns. I found no evidence that its correlation advantage arises from a
return-selected shortlist. However, a proposed shock-then-correlation workflow
would create that selection issue if both steps reused the same returns.

The universe matters substantially. Holding the new H2 scores and 76 covered
labels fixed, correlation finds **30** documented links in ten slots per customer
among 142–143 supplier participants, but **15** among all 674 available candidates.
This isolates roster dilution from price-estimation changes. Neither count
estimates the commercial precision of unfamiliar leads. Enrollment remains a
convenience sample even in the broader panel.

The development objective also needs changing. The existing nonlinear-tail study
selected a weight by matched wins even though its development top-ten recovery
was 19 versus correlation's 24. Optimize the actual review budget, while reporting
matched wins as a secondary diagnostic. Sector adjustment, nonlinear tails and
peer weighting have already received serious tests; another small blend variation
is unlikely to resolve these design limitations. [Committed findings](https://github.com/ayushmath07/final-year-project/blob/f884253/reports/research/large_network/FINDINGS.md)

## The small benchmark

The protocol was committed at `6acf4a6`; the development decision and frozen
inputs at `7d5ea4b` preceded test scoring. Each method starts with the same roster
and receives ten final reviews per list. H2 has 54 customers, 79 labels and 540
slots; 76 labels have coverage. FY2026 has 16 customers, 28 overlapping fiscal-end
lists, 33 covered labels and 280 slots. Rosters contain 674 and 675–677 candidates,
respectively. These are reused cohorts, not fresh confirmation.

| Full-window method | H2 top-ten hits | FY2026 hits | H2 top-ten overlap across blocks | FY2026 overlap |
|---|---:|---:|---:|---:|
| Pearson correlation | **15** | 5 | 20.7% | 16.3% |
| Shock only | 3 | 0 | 4.6% | 4.6% |
| Current daily 90/10 blend | 12 | 3 | 14.4% | 9.0% |
| Spearman correlation | **15** | **6** | **24.4%** | **19.2%** |

Overlap is the customer-averaged fraction of ten names shared by disjoint blocks,
with a five-session gap. Pearson's whole-roster rank agreement is only 0.135 in H2
and 0.055 in FY2026. Spearman is somewhat more reproducible, but its incremental
recovery is unproven: the FY2026 paired difference is +0.06 hits per list, with a
customer-bootstrap interval of 0.00 to +0.19. Among the 16 previously source-audited
H2 ties, Pearson recovers nine, the blend and Spearman eight, and shocks two.
That partly rank-selected audit is not a representative precision sample.
[Results and intervals](https://github.com/ayushmath07/final-year-project/blob/research/correlation-review/reports/research/correlation_review/test_summary.csv)

The shock-gate experiment separates selection on A from correlation ranking on B.
Development chose the smallest shortlist retaining 95% of the documented links
that B correlation could recover. Of six such links, M=25/50/100/200 retained
1/1/2/3; the frozen choice was therefore **all candidates**.

The fixed 50-name gate finds **5 versus 7** H2 links and **0 versus 4** FY2026 links
when compared with full-universe correlation on the identical B returns. Paired
differences are −0.04 [−0.17, +0.09] and −0.13 [−0.28, −0.02] hits per list. Using
prior-year correlation alone gives 9 and 2 full-universe hits, so separating dates
by going further back also has a measurable cost. Full-window correlation uses
more estimation observations than either alternative.

Carnival–OneSpaWorld illustrates the gate's failure: correlation ranks the
documented tie third over H2 and seventh on B. A has zero Carnival shocks; the
arbitrary tied-event shortlist excludes OneSpaWorld. Holding the 50-name shortlist
fixed gives apparently better A/B top-ten overlap of 38.1% and 31.5%, despite
poorer recovery. A smaller fixed comparison pool makes overlap easier to achieve.
Stability is not sufficient evidence of a better ranking.

A separate 100-repetition null simulation has independent Gaussian returns and
no links. Shock-selected names have mean absolute correlation 0.121 on A versus
0.101 universe-wide, but 0.100 on independent B. This demonstrates the mechanical
reuse effect. Real A/B differences can additionally reflect changing exposures;
a temporal split does not identify a commercial mechanism.
[Selection analysis](https://www.nature.com/articles/nn.2303)

## Three options and the first choice

1. **Correlation performs both screening and ranking. First choice.** Rank the
   full panel, display separate-block ranks, and verify ten leads. Keep Spearman
   as a frozen challenger. Uniformly shrinking every correlation toward zero
   cannot change its rank; any useful shrinkage must change relative estimates
   and demonstrate better verified recovery.
2. **Shock shortlist followed by separate-date correlation.** The defensible
   version fixes A selection, M and K before estimating B correlation, with a
   full-universe B control. The benchmark does not justify this hard gate. Earlier
   estimation avoids reuse but does not ensure that old associations remain useful.
3. **Event-led exposure discovery.** Use an external information date, economic
   sign and documented operating mechanism. Huawei's first restriction is
   encouraging, but its comparator is prior SOXX affinity, with no Huawei return
   series. It tests a different capability from stock-to-stock correlation.
   Later Huawei announcements and the recall/earnings failures limit extrapolation.
   Shocks remain valuable for locating information updates and unpriced-source
   exposures, rather than imposing a universal candidate gate.

## Reduce cost without losing recovery

Vectorizing the same one-source Pearson calculation takes a median **0.9 ms** per
list versus roughly **25 ms** with the pandas correlation loop. All 82 top-ten
lists agree; maximum coefficient error is 4.4×10⁻¹⁶. Shock selection plus vectorized
50-name correlation takes 2.4–2.5 ms despite avoiding about 92.6% of candidate
correlations. The gate saves no final reviews at equal K. Data preparation took
2.8 seconds after downloads; frozen residual panels reduce rerun inputs from
236.9 MB to 6.7 MB. [Equivalence check](https://github.com/ayushmath07/final-year-project/blob/research/correlation-review/reports/research/correlation_review/vectorization_check.json)

Reuse the existing evidence ledger by filing URL and preserve pair-specific
identity, role, direction and covered dates. The 322 labels use 197 filings:
up to 125 repeated document retrievals can be avoided, without eliminating any
pair adjudications. In FY2026, correlation's 280 slots contain 199 distinct
customer–candidate pairs. Reusing evidence could avoid 81 repeated searches when
the source covers every relevant window. Human search-time savings were not
measured; these counts are opportunities, not an estimate of hours saved.

## The experiment that would change my mind

Freeze twelve previously unaudited origins by hash from a dated price universe,
the candidate roster, windows, four methods above and K=10 before collecting new
relationship labels. Audit the union of their top tens with methods and ranks
hidden, using equal search time and a common rule for direct commercial ties in
the price window. Record confirmed, explicitly contradicted and unresolved
separately. This requires at most 480 unique pair reviews; overlap should reduce
that number. Independent customer-side disclosures can supply an additional
covered-link recall denominator.

I would change the default if a challenger adds at least one confirmed tie per
ten reviews on average, with a paired customer interval above zero and improvement
across distinct origins. Greater rank overlap alone would not qualify. Twelve
origins are a decision pilot; an interval spanning zero calls for more independent
cases, not further tuning on these cohorts. Freeze a new event roster before
claiming a repeatable shock-specific advantage. A stable price association still
requires documentary confirmation.

**Reproduce:** `python -m experiments.correlation_review --stage development --prepared`,
then `python -m experiments.correlation_review --stage test --prepared`, then
`python -m experiments.summarize_correlation_review`.
[Setup and output guide](https://github.com/ayushmath07/final-year-project/blob/research/correlation-review/reports/research/correlation_review/README.md)

**Limits:** the bulk source refreshed: this run's SHA-256 begins `6ef9671e`, versus
`84c4a5d3` in the original notes. All input hashes and derived panels are stored.
VAL/PSNL lack three H2 labels' coverage; SITM lacks two development labels.
Most labels retain their original extraction provenance. Bootstrap intervals
retain shared-supplier and shared-date dependence. No new source adjudications
were performed, and unconfirmed pairs remain unresolved.
