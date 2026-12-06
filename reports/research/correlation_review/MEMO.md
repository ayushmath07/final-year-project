# Correlation review and the next research decision

**Keep market-adjusted correlation over the full available panel as the main daily
ranker.** Align enrollment, evaluation and verification with discovery at a fixed
review budget. This benchmark does not justify a hard shock shortlist.
Independently dated events still deserve a separate route.

## Diagnosis

The main supplier test reranks firms enrolled from the filing network; it does
not use returns to select that universe. I found no evidence that its correlation
advantage comes from reusing return-based selection. The larger limitation is
extrapolating from known supply-chain participants to unfamiliar counterparties.
Holding the new H2 scores and 76 covered labels fixed, correlation recovers
**30 links among 142–143 supplier participants, versus 15 among all 674 candidates**,
at ten reviews per customer. That isolates the roster effect.

Tune for top-ten recovery, rather than matched wins alone. The existing nonlinear
tail development selected a weight with 19 top-ten hits versus correlation's 24.
Sector adjustment, nonlinear tails and peer-weighted shocks already have substantial
tests; another small blend variation is unlikely to resolve these design issues.
[Original findings](https://github.com/ayushmath07/final-year-project/blob/f884253/reports/research/large_network/FINDINGS.md)

## Benchmark and ranking consistency

The protocol and development choice were committed before test scoring. Every
method starts with the same roster and ten reviews per list. H2 has 540 slots and
76 of 79 labels covered; FY2026 has 280 slots and all 33 labels covered. FY2026
contains 28 overlapping windows from 16 customers.

| Full-window method | H2 hits | FY2026 hits | H2 top-ten overlap between blocks | FY2026 overlap |
|---|---:|---:|---:|---:|
| Pearson correlation | **15** | 5 | 20.7% | 16.3% |
| Shock only | 3 | 0 | 4.6% | 4.6% |
| Current daily 90/10 blend | 12 | 3 | 14.4% | 9.0% |
| Spearman correlation | **15** | **6** | **24.4%** | **19.2%** |

Spearman is a plausible robust challenger, with somewhat better stability but
little evidence of better recovery. Among the 16 previously source-audited H2
ties, Pearson recovers nine, the blend and Spearman eight, and shocks two.
Uniformly shrinking correlations toward zero cannot change their order.

For shock selection on A followed by correlation on separate block B, a 50-name
gate recovers **5 versus 7** H2 links and **0 versus 4** FY2026 links compared with
full-universe B correlation. Paired customer-bootstrap differences are
−0.04 [−0.17, +0.09] and −0.13 [−0.28, −0.02] hits per list. Development rejected
every gate up to 200 candidates under the frozen 95% retention rule and selected
the full universe. Prior-year correlation alone recovers nine and two; earlier
estimation can be stale. Full-window baselines use more observations.

Carnival–OneSpaWorld ranks third under full-window correlation and seventh on B,
but is excluded because Carnival has no shocks in A. Holding the 50-name shortlist
fixed produces higher apparent A/B overlap, 38.1% and 31.5%, despite fewer hits.
A smaller comparison pool makes overlap easier. Stability alone does not establish
a better ranking.

In 100 independent-return simulations with no links, shock-selected names have
mean absolute correlation 0.121 on selection dates versus 0.101 universe-wide,
then 0.100 on independent dates. Separate dates address this reuse effect; they
do not establish a commercial tie. [Selection principle](https://www.nature.com/articles/nn.2303)

## Three options

1. **Correlation screens and ranks. First choice.** Rank the full panel, display
   separate-block ranks and verify ten leads. Keep Spearman as a frozen challenger.
2. **Shock selection followed by separate-date correlation.** Fix A, M and K
   before ranking on B, with a full-universe B control. This separates estimation
   dates, but the measured gate loses useful candidates.
3. **Event-led exposure discovery.** Use an external information date, economic
   sign and operating mechanism. Huawei's initial success compares event responses
   with prior SOXX affinity, without a Huawei return series. It supports a different
   capability from stock-to-stock correlation. Later announcements and the
   earnings/recall results limit extrapolation.

## Save effort while preserving recovery

Vectorizing the same full-panel Pearson calculation takes about **0.9 ms per list**,
versus 25 ms with the pandas loop and 2.4–2.5 ms for shock selection plus 50-name
reranking. All 82 top-ten lists agree. Frozen residual inputs reduce the rerun
download from 236.9 MB to 6.7 MB.

Reuse the existing evidence ledger by filing URL, preserving each pair's legal
identity, role and covered dates. The 322 labels use 197 filings, allowing up to
125 repeated document retrievals to be avoided. FY2026 correlation's 280 review
slots contain 199 distinct pairs. The 81 repeated searches are potential savings
when evidence covers all windows; adjudication time was not measured. Equal K
means the shock gate itself saves no final reviews.

## Next decision

Freeze twelve previously unaudited origins by hash from a dated universe, the
candidate roster, windows, four methods above and K=10 before collecting fresh
labels. Review the union of their top tens with methods and ranks hidden, equal
search time and one definition of an in-window direct commercial tie. Keep
confirmed, explicitly contradicted and unresolved separate. The maximum is 480
unique pair reviews; overlap reduces that number.

I would change the default for at least one additional confirmed tie per ten
reviews on average, with a paired customer interval above zero across distinct
origins. Greater stability alone would not qualify. Twelve origins are a decision
pilot; an inconclusive interval requires more cases, not retuning these cohorts.

**Reproduce:** `python -m experiments.correlation_review --stage development --prepared`,
then `python -m experiments.correlation_review --stage test --prepared`.
[Setup, detailed findings and outputs](https://github.com/ayushmath07/final-year-project/blob/research/correlation-review/reports/research/correlation_review/README.md)

**Limits:** reused cohorts, refreshed vendor data and incomplete extracted labels
make this retrospective. Three H2 labels lack coverage. Only the existing 16-pair
FY2025 subset has a source-audit flag here; no new adjudications were performed.
Customer-bootstrap intervals retain shared-supplier/date dependence. Unlabeled
pairs remain unresolved, and stable prices require independent commercial evidence.
