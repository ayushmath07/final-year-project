# Screening for Commercial Links Between Companies Using Stock Returns

## Abstract

Stock returns can help prioritize company pairs for commercial investigation. We test whether conditioning on large customer stock moves adds information beyond ordinary market-adjusted correlation. In 260 controlled network simulations, a score with correctly identified source shocks recovered planted directed links with high average precision. Performance fell when source firms rarely received shocks, event dates were corrupted, or propagation occurred outside the fitted horizon. In a retrospective test of 79 filing-derived links across 54 customers, a correlation and shock-response blend placed 30 known suppliers in the top ten. Its matched win rate was 62.4%, compared with 62.2% for correlation alone. The paired difference was 0.2 percentage points, with a 95% customer-bootstrap interval from −1.6 to +1.9. Subsequent FY2026, issuer-dated earnings, and independent customer-network tests yielded mixed recovery and did not establish an advantage from adding shocks. Independent records verified several leads absent from the reference network. A separate SEC audit corroborated all 16 sampled fiscal-year ties, with four metadata refinements. We also show why prices alone cannot distinguish direct commercial transmission from delayed responses to shared news. A further pilot froze ten leads per method for each of twelve new origins before reviewing their annual filings. Five of 412 distinct pairs had a verified commercial tie. The blend recovered three, Pearson and shock response each recovered two, and uniform selection recovered zero. The results support a ranking workflow followed by documentary verification.

## 1 Research question and related work

When news moves one company's stock, other firms' prices can move because of supply contracts, shared industry exposure, common customers, or changes in expected demand. This paper asks whether the timing and sign of a price response after an unusually large customer return help recover commercial ties that were withheld from scoring. The target is a prioritized list for investigation. Commercial validation comes from filings, contracts, or operating records.

Cohen and Frazzini (2008) used known customer–supplier relationships to study cross-firm return predictability. We start with the return history and evaluate whether a ranking recovers separately documented relationships. Diebold and Yılmaz (2014) derive directed measures of financial connectedness from forecast-error variance decompositions. We distinguish statistical connectedness from the identity of an economic counterparty. Our use of abnormal returns, explicit event windows, and horizon-specific responses draws on event-study and local-projection methods. The stock-price score here is an association statistic because price-threshold events can have multiple causes. [Cohen and Frazzini (2008)](https://pages.stern.nyu.edu/~afrazzin/pdf/Economic%20Links%20and%20Predictable%20Returns%20-%20Cohen%20and%20Frazzini.pdf) · [Diebold and Yılmaz (2014)](https://doi.org/10.1016/j.jeconom.2014.04.012) · [MacKinlay (1997)](https://www.jstor.org/stable/2729691) · [Jordà (2005)](https://www.aeaweb.org/articles?id=10.1257%2F0002828053828518)

## 2 Model and identification

Let $r_{i,t}$ be the adjusted close-to-close log return of firm $i$. We regress each stock's returns on an intercept and a broad-market benchmark in the calendar year preceding the evaluation window. The standardized residual $z_{i,t}$ divides the excess return by the calibration residual standard deviation. Each stock requires at least 230 usable calibration observations and at least 90% evaluation coverage. In the daily blend we clip standardized residuals at eight standard deviations. Missing prices are left missing.

Define the source signal as $s_{i,t}=\operatorname{sign}(z_{i,t})$ when $|z_{i,t}|\geq2$ and zero otherwise. For a response horizon $h$, let $T_{ijh}$ contain the source shock sessions for which the candidate return $z_{j,t+h}$ is observed. The empirical response score is

$$
E_{ijh}=\frac{\left|\sum_{t\in T_{ijh}}s_{i,t}\,z_{j,t+h}\right|}{5+|T_{ijh}|}.
$$

The denominator shrinks small-event estimates toward zero. The sign in the numerator aligns responses to positive and negative source moves. The absolute value scores consistent movement in either direction. The candidate-specific response is evaluated on the shock session ($h=0$) and the next session ($h=1$). Let $P_i(\cdot)$ denote a within-origin percentile and let $C_{ij}$ be the absolute same-session correlation of the clipped residuals. The daily screening score is

$$
B_{ij}=0.90P_i(C_{ij})+0.05P_i(E_{ij0})+0.05P_i(E_{ij1}).
$$

The percentile representation makes the ranking depend on the candidate universe. The fixed 90/5/5 rule came from first-half 2025 development among non-index suppliers. The separate index experiment selected a delayed ten-session cumulative response. The overnight, issuer-dated earnings, and nonlinear tail-response experiments vary the timing rule while retaining correlation as an explicit benchmark. [Screening implementation](../../../src/link_screen.py) · [Protocols and acquisition](DATA.md)

### Observational equivalence

Consider an observed source return $X_t=U_t$. With a commercial transmission edge, suppose the responder obeys $Y_{t+1}=bX_t+\epsilon_{t+1}$. In a second model, shared news $U_t$ affects both firms at different delays and the responder obeys $Y_{t+1}=bU_t+\epsilon_{t+1}$. There is no commercial edge in the second model. Give $(U,\epsilon)$ the same joint law in both models. Then $(X,Y)$ has the same distribution under both mechanisms for any sample length, even if $b\ne0$. Since any estimator computed from observed returns has the same output distribution in the two models, its average accuracy under equal prior probabilities is exactly one half. An economic identification claim therefore needs independent evidence, such as a documented contract or a suitably isolated intervention.

## 3 Data and evaluation

The public historical price snapshot contains 12.31 million rows across 1,896 ticker labels, including former index constituents and some funds. The separate Mendeley benchmark provides adjusted closing prices for 465 continuously observed stocks over 2,500 sessions. Membership history defines the index sample. The filing network contains 322 listed relationship records in the archived snapshot. Additional historical charts cover firms outside the index sample. The price snapshot and filing archive have separate provenance, and the study uses filings as retrospective evidence of fiscal-year relationships. [Historical price release](https://github.com/Johnbrick123/sp500-data/releases/tag/data) · [Mendeley benchmark](https://data.mendeley.com/datasets/kc5chp4tzd/2) · [Filing edge dataset](https://github.com/GerritPro/edgar-supply-chain) · [Source-verified FY2025 subset](../../../data/real/verified_fy2025_links.csv)

The first 2025 test reserved second-half prices and a disjoint set of customers for evaluation. The second test reserved second-half prices and a disjoint set of non-index suppliers, with some customers recurring across development and evaluation. Its candidate pool consists of firms appearing as suppliers in the reference file. The FY2026 test uses fresh fiscal-year labels and separate return windows. Most follow-ups reuse data or links from a prior test. The different experiments are therefore evaluated individually.

For each documented pair, the model is compared with up to ten unlabeled firms selected using a sector ETF proxy, pre-period volatility and dollar turnover. A pair wins if the documented supplier scores above a comparison firm, with ties counting half. We average first over comparison firms and known links for each customer, then equally across customers. Confidence intervals resample customers 10,000 times. They can understate uncertainty from suppliers or market dates shared across customers. Because the label file is incomplete, matched win rates measure relative ranking and cannot calibrate a probability that an unfamiliar pair has a contract. [Test procedure](DATA.md) · [Second-half 2025 link-level evidence](heldout_evidence.csv)

## 4 Results

### Recovery with known network support

In the main simulator, a company transmits to its outgoing neighbors when it receives a localized shock. The base setting has 12 firms, 12 links, 450 observations and delays of one or two steps. Across 20 networks in each of 13 regimes, scores used the true or imperfectly observed shock calendar and were compared with alternative return-based estimators. Average precision (AP) summarizes recovery of planted edges.

| Simulation condition | Source-aware AP | Same-session correlation AP | Dominant-delay accuracy |
|---|---:|---:|---:|
| Base | 1.000 | 0.138 | 100.0% |
| Weak edges | 0.759 | 0.113 | 96.2% |
| Infrequent shocks | 0.899 | 0.129 | 97.5% |
| Half the source firms unshocked | 0.496 | 0.133 | 73.3% |
| Corrupted event dates | 0.456 | 0.138 | 34.6% |
| Four-step delay outside the scoring window | 0.143 | 0.102 | 0.0% |

In the base case, substituting shocks inferred from large returns for the reported source calendar reduced AP from 1.000 to 0.967. For infrequent shocks, inferred-event AP was 0.384. With reciprocal effects set to 90% of their forward counterparts, accuracy in identifying the stronger direction dropped from 100.0% to 69.6%. Controlled performance depends on excitation at the source and on the relationship between the actual and fitted delay. [Simulation results by seed](recovery_diagnostics.csv)

### Commercial-link rankings

The index test ranked 242,556 ordered pairs among 493 stocks. In the non-index supplier test, the blend ranked 30 of 79 documented links in the first ten and gave a median rank of 31. OneSpaWorld ranked first for both Carnival and Royal Caribbean among 146 screened suppliers. Its annual filing attributes 39.6% and 28.2% of 2025 revenues to the two cruise groups, respectively, aggregating contracts held with individual cruise brands. The FY2026 test ranked 678–680 candidate stocks per origin and reporting window. [OneSpaWorld FY2025 filing](https://www.sec.gov/Archives/edgar/data/1758488/000119312526062456/osw-20251231.htm)

| Evaluation | Known links / customers | Shock method | Correlation | Difference in percentage points [95% interval] |
|---|---:|---:|---:|---:|
| H2 2025 index stocks, delayed response | 19 / 11 | 39.2% | 77.7% | −38.5 [−60.9, −16.4] |
| H2 2025 non-index suppliers, daily blend | 79 / 54 | 62.4% | 62.2% | +0.2 [−1.6, +1.9] |
| FY2026, overnight blend | 33 / 16 | 78.2% | 79.2% | −1.0 [−3.6, +1.5] |
| 2025 earnings replication, delayed response | 71 / 51 | 48.4% | 64.2% | −15.8 [−27.6, −3.8] |

![Differences in matched win rate and paired 95% customer-bootstrap intervals for the four filing-based evaluations](manuscript_comparisons.png)

Figure 1. Each dot is the shock method's matched win rate minus the correlation win rate in the same cohort. Intervals use paired customer resampling. The cohorts share some market observations and counterparties. The figure compares study results individually.

Additional factor removal did not improve the 90/10 blend in either test. In FY2026, an event-only score improved from 47.1% under market adjustment to 58.8% with sector adjustment, compared with 79.2% for market-adjusted correlation. A nonlinear score orthogonalized against the continuous source return recovered planted nonlinear effects. When weighted at 10% in the real-data blend, it added 1.4 percentage points in H2 2025 (95% interval −0.5 to +3.4) and lost 0.6 points in FY2026. [Reference factor comparison](reference_factor_test_summary.csv) · [Incremental tail comparison](incremental_shock_test_summary.csv)

A further test gives more weight to customer shocks shared by fewer pre-period peers. The supplier is excluded from the breadth calculation. The 10% peer-weighted blend chosen on H1 2025 gave matched win rates of 62.3% in H2 2025 and 78.4% in FY2026. The gains relative to correlation were +0.14 and −0.83 percentage points, respectively, with both paired intervals spanning zero. The two tests reuse the established filing cohorts. [Shock breadth protocol](SHOCK_BREADTH_PROTOCOL.md) · [Shock breadth results](shock_breadth_test_summary.csv)

### External networks and verification

External customer-side disclosures produced weaker rankings. The daily blend recovered zero of 15 eligible Apple manufacturing suppliers among the top 25 of 502 candidates. It recovered zero of five mapped General Motors award recipients among the top 25 of 464 candidates. The five GM labels cover only a small portion of the award list. A follow-up found independent evidence for fifth-ranked BorgWarner outside those labels. BorgWarner's annual filing calls GM one of its primary North American customers. Correlation ranked BorgWarner second. [Apple supplier disclosure](https://www.supplychainreports.apple/files/doc_downloads/2024/04/Apple-Supplier-List.pdf) · [GM award disclosure](https://news.gm.com/home.detail.html/Pages/news/us/en/2023/mar/0324-soy.html) · [BorgWarner filing](https://www.sec.gov/Archives/edgar/data/908255/000090825523000013/bwa-20221231.htm)

Two aircraft incidents gave a stronger within-industry example. A two-session market-adjusted response put affected airlines above unaffected airline peers in 11 of 12 comparisons. Prior correlation won five comparisons. These observations reuse five airlines and two events. In a different industry, the same response statistic won 14 of 30 comparisons between documented Silicon Valley Bank depositors and same-industry firms explicitly reporting zero exposure. The two cases show that known event timing alone leaves wide variation in detectability. [Boeing event results](boeing_grounding_summary.csv) · [SVB event results](svb_2023_summary.csv) · [FAA 2024 chronology](https://www.faa.gov/newsroom/updates-boeing-737-9-max-aircraft) · [FDIC chronology](https://www.fdic.gov/about/financial-reports/reports/2023annualreport/2023-arfinal.pdf)

Announced mergers provide a test where an authority can change the expected value of a particular deal. In a simple cash-deal valuation, the target price depends on the completion probability and the difference between the bid and its standalone value. This motivates ranking responses by the sign of the decision. Across eight usable decisions in seven deals, the two-session response and prior correlation each ranked four targets in the top five among approximately 500 stocks. The decision score placed Activision fifth after the UK prohibition and first after a favorable US court ruling, against correlation ranks of 484 and 485. Capri ranked first after an injunction versus 69th under prior correlation. The decision dates and the target identities were public, so these results establish sensitivity to a well-defined exposure in selected cases. [Merger decision benchmark](merger_decision_summary.csv) · [UK CMA record](https://www.gov.uk/guidance/the-cma-investigation-into-the-microsoft-and-activision-blizzard-merger) · [US court ruling](https://www.govinfo.gov/app/details/USCOURTS-cand-3_23-cv-02880/USCOURTS-cand-3_23-cv-02880-0)

The staggered 2023 UAW walkouts test quantitative commercial exposure. Pre-strike filings give 21 automaker revenue shares across eight suppliers. The one-session event score agreed with the ordering of unequal disclosed shares in 34.3% of comparisons averaged across Ford and Stellantis, compared with 46.0% for prior correlation. Fifty-four of 60 shifted pre-strike calendars matched or exceeded the actual score. A third event at GM is reported separately because earnings were released on the same day. A customer's share of supplier revenue measures firm-wide dependence. The strike affected a specific plant, and all three announcements came during the same bargaining episode. [Strike protocol](UAW_PROTOCOL.md) · [Strike results](uaw_strike_summary.csv) · [Exposure data](../../../data/real/uaw_supplier_exposures.csv)

Two supplier-site fires give a paired comparison of the physical incident date and the date when the operational impact was disclosed. Ford filings establish the link to Meridian Magnesium in 2018 and to Novelis in 2025. Ford's market-adjusted rank improved from 352 to 266 of 504 in 2018 and from 278 to 10 of 500 in 2025 when using the later information date. The 2025 sector-adjusted rank was 11, and its historical-tail score tied 11 other stocks for first. The episodes share Ford as the validated customer and the 2025 case was already reported in financial coverage. This is descriptive evidence for using an information calendar when the physical event and the financial disclosure occur on different dates. [Facility-disruption protocol](PLANT_DISRUPTION_PROTOCOL.md) · [Facility-disruption results](plant_disruption_summary.csv)

In a larger independent timing comparison, the original component-manufacturer disclosures for 95 federal recall campaigns provided 14 verified links with US exchange-listed suppliers. The fixed score ranks firms by their negative standardized return over two sessions. On the 11 later cases across eight event groups, mean supplier rank percentiles were 47.1% after agency upload, 29.3% after report receipt and 87.5% under prior correlation. Neither event score placed a verified supplier in the top ten, and prior correlation placed six there in scans of about 500 stocks. Administrative dates and supplier identities establish the reported episode and business roles. They leave public anticipation and the eventual allocation of recall costs uncertain. [Recall protocol](RECALL_PROTOCOL.md) · [Recall results](recall_supplier_summary.csv)

The May 2019 Huawei Entity List addition supplied a distinct test with an independently dated policy event and supplier relationships documented in issuer records. Seven of 11 priced suppliers were in the top ten among 507 stocks. The score won 89.1% of matched comparisons using market adjustment and 87.3% with a semiconductor factor. The two later tightening announcements in 2020 gave market-adjusted win rates of 50.0% and 61.0%. All these events concerned one customer, and the documented economics differed across suppliers and announcements. [Huawei results and coverage](FINDINGS.md#huawei-suppliers-and-us-export-restrictions)

In one public-record audit, three of four selected leads outside the reference network had independent evidence of a relationship. Correlation ranked those same three highly. In a separate equal-budget audit, we searched four previously unlabeled leads promoted into the top 25 by the shock model and four promoted by correlation alone. All eight remained unresolved under the in-window direct-commercial-link definition. A separate filing audit corroborated fiscal-year commercial ties for 16 sampled test pairs and refined four records, including a reciprocal licensing relationship originally labeled as a supplier link. These audits document particular recoveries and the limits of verification from public records. [Stability shortlist audit](chronological_stability_audit.csv) · [Shock-promotion audit](shock_promoted_audit.csv) · [Verified filing pairs](../../../data/real/verified_fy2025_links.csv)

### Daily screening in a broader universe

At a fixed budget of ten reviews per list, the H2 2025 supplier-only roster yielded 30 Pearson recoveries for 76 covered labels. Broadening the roster to 674 candidates with scores and labels held fixed reduced this to 15. Across the broader H2 and FY2026 tests, Pearson recovered 15 and five, Spearman 15 and six, the blend 12 and three, and shocks alone three and zero. The 28 FY2026 lists share 16 customers. A 50-name early-shock gate lost recoveries on independently dated evaluation returns. [Correlation review](../correlation_review/MEMO.md)

For a test with fresh filing evidence, we hash-selected twelve origins from 346 eligible companies and froze ten leads per origin per method. The four rankings yielded 292 distinct pairs. A uniform control added 120. A single reviewer searched each origin's original annual filing for candidate names without method or rank and locked the decisions before joining them to the rankings. Five ties across three origins were confirmed, with 407 unresolved and no explicit contradictions. The blend recovered three ties in 120 slots, compared with two each for Pearson, Spearman and shocks, and zero for the control. The paired difference between blend and Pearson was +0.08 confirmations per ten [0.00, +0.25]. The experiment had limited power and its one-sided filing search misses business ties documented elsewhere. [Frozen protocol, results and case ledger](../discovery_pilot/RESULTS.md)

Shock response alone ranked Oracle first for Paramount Skydance, whose filing reports $12 million paid to Oracle for software in the August–December 2025 successor period. At Merck, Pearson recovered two independently documented drug commercialization partners, AstraZeneca and Bristol Myers Squibb. The findings establish recoveries of particular ties. Merck accounts for three of the five, and the Paramount return window spans a change of control. [Paramount filing](https://www.sec.gov/Archives/edgar/data/2041610/000204161026000011/psky-20251231.htm) · [Merck filing](https://www.sec.gov/Archives/edgar/data/310158/000031015826000063/mrk-20251231.htm)

The five-name Huawei follow-up verified three previously unlabeled suppliers. Prior semiconductor affinity selected all three. The initial policy response selected one of the three and two unresolved firms with contemporaneous company-specific news. [Follow-up evidence](huawei_policy_audit.csv)

### Nonlinear distribution responses

A separate experiment measured next-session changes in a candidate's return distribution conditional on large or small origin moves, using replication across two chronological blocks. In 280-firm simulations, the score recovered 145.45 out of 240 planted links at 504 evaluation sessions and 238.00 at 2,016 sessions. Pearson at the true lag recovered 22.35 and 20.65 at the same review budget. The 11.53× long-panel gain applies to a scale-response mechanism with zero population linear correlation. Across the archived H2 2025 and FY2026 real-company cohorts, the score recovered one and zero documented ties, compared with 15 and five for full-window Pearson. The covered labels cap the maximum observable gain in those cohorts at 5.07× and 6.60×. [Design and results](../distribution_recovery/RESULTS.md)

We construct observationally equivalent structural models in which the same prices arise from direct transmission and from latent common shocks. Independent interventions distinguish the models under the stated exclusion and propagation assumptions. The construction makes the interpretation of H3 and H5 precise. Even a score that detects a nonlinear return response can leave the direct economic link and its direction unidentified from observed returns. [Identification and finite-budget bounds](../distribution_recovery/IDENTIFICATION.md)

A separate federal subcontract benchmark froze price-only top-ten lists before opening the 2025 contract records. The dated ownership crosswalk linked 76 sampled award records to 32 distinct directed commercial relationships across eight origins in a 494-company price roster. Full-window Pearson recovered ten. A lagged Pearson comparison and an out-of-block volatility predictor each recovered two, and the distribution score recovered one. The last score and full-window Pearson both identified the 2025 RTX–Howmet tie. The test uses independent documentary labels, with a ceiling of 3.20× Pearson because of label coverage. [Federal subcontract benchmark](../distribution_recovery/SUBAWARD_COHORT.md)

An operating-data experiment shows how a direct supply link can disappear from the aggregate outcome even when the source's output collapses. We reconstructed 3,517 physical mine-to-plant ties from fuel receipts. Across 22 held-out production collapses, aggregate delivery shortfalls recovered four documented links, a historically standardized score recovered two, and prior-quarter Pearson recovered five at the same ten-review budget per event. Among 26 comparable verified links that lost at least a tenth of focal-mine receipts, six gained enough coal from other sources to offset the entire measured focal loss. Unknown substitution therefore limits what aggregate receipts can identify. We derive sharp exposure intervals under explicit bounds on substitution and other changes. This experiment uses verified physical deliveries and quarterly production data. It supplies a mechanism for weak return signals without establishing stock-price causality. [Fuel network and exposure bounds](../fuel_network/RESULTS.md)

### Limits of combining the nonlinear signals

A retrospective analysis of the original subcontract scores rules out an entire class of reweightings in this sample. Require only that a candidate scoring higher on both the distribution and volatility measures precede the weaker candidate. Of 32 covered test ties, 27 had at least ten such competitors for the same origin. Even an oracle using the true labels and a different admissible ranking for each origin could place at most five ties in the ten-name lists. The five remaining ties are individually feasible and have distinct origins, so this upper bound is sharp. Full-window Pearson recovered ten. The corresponding development ceiling was one versus eleven observed Pearson hits. The result concerns these fixed features, candidate panels, labels and budget. [Proof and pair-level audit](../distribution_recovery/SUBAWARD_COHORT.md#how-far-could-combining-the-two-nonlinear-scores-go)

### Public outage announcements

We fixed two news dates per outage before measuring stock responses in a retrospective study of Freeport LNG and Lila Canyon. We compared two-session market-adjusted losses with each security's own earlier losses and averaged the calibrated upper-tail evidence. The two Freeport customers ranked 297th and 385th among 514 securities. The listed parent exposed to Lila Canyon through a utility subsidiary ranked 497th among 513. Sector adjustment preserved the zero-hit result. The cases and expanded roster were selected with knowledge of the documented exposures. Neither facility had a separately traded source stock.

A subsequent dominance analysis established a limit for this family of methods. Any score strictly increasing in both losses must rank every candidate with at least as large a loss on each date and a strictly larger loss on one ahead of the target. Counting these competitors gives sharp best possible ranks of 96, 187 and 325 on the two raw adjusted losses. The restriction concerns the direction and timing of the assumed response. Other features or a different economic mechanism can escape it. [Event evidence, ranks and proof](../infrastructure_clocks/RESULTS.md)

### Transfer to a later year of physical shipments

We tested whether observations of a product can identify a supplier when aggregate quantities obscure the link. We built reference distributions of mine heat, sulfur and ash from receipts at plants outside each target plant's fold. For each boiler observation we measured the log decline in total kernel intensity when omitting one supplier, with a fixed outside contribution and supply weights proportional to the square root of external tons. A plant's score for that supplier averages these declines by tons burned. We selected bandwidth and supply exponent on 2022 outcomes. Before collecting the 2025 annual receipt file we froze all 20,098 rankings of possible plant–mine pairs using 2022–2024 measurements.

Among 245 plants the first choice was verified 101 times versus 14 for absolute production–consumption correlation. Giving a correlation comparator fuel composition histograms and a size adjustment reduced the difference to 101 versus 95, or +2.45 percentage points [−0.82, +6.12] under paired plant resampling. Simple size-weighted kernel similarity reached 105. At ten checks per plant the proposed score recovered 349 of 407 covered pairs, including 14 of 18 first observed in 2025. The survey contained 626 identified pairs, including 54 first observed relative to 2014–2024. Access to the target's own prior purchase records raised overall top-ten recovery to 375 but recovered zero first appearances. These results support the information content of physical measurements. They cannot establish a tenfold gain on equities or consistent improvement from the deletion operation. [Method, holdout results and coverage](../fuel_signatures/RESULTS.md)

## 5 Evaluation of the six hypotheses

| Hypothesis | Answer |
|---|---|
| H1. Shock conditioning improves planted-edge recovery | Supported when source events are observed. Base directed AP was 1.000 versus 0.138 for correlation. |
| H2. Recovery responds to signal, shock count, density and noise | Partly supported. Weak edges and missing source shocks caused large losses. Heavy-tailed innovations and doubling density had smaller effects in the studied simulator. |
| H3. Event conditioning contributes information beyond correlation | Supported in the controlled localized-shock model. A general incremental benefit remains unverified in the filing-based and external tests. |
| H4. Documented links outrank comparable firms | Supported in the H2 2025 non-index cohort. The blended win rate was 62.4% [53.6, 70.8]. Correlation recovered similar enrichment. The Apple and GM tests show that recovery depends on the origin and label source. |
| H5. Direction can be recovered under asymmetric propagation | Supported for simulated one-way links. Strong reciprocal effects lowered directional accuracy to 69.6%. Commercial documentation verifies business roles, while direction of price transmission remains unidentified. |
| H6. Stable edges are more likely to be documented | Resampling gave greater stability for planted edges and a higher top-decile frequency for documented partners. Agreement across adjacent time blocks produced mixed recovery at equal review budgets. |

## 6 Eight experiment families

| Family | Intervention and result |
|---|---|
| 1. Firm identity | Correct labels, rotated labels and a shared calendar gave base AP of 1.000, 0.166 and 0.723. Synchronized source events removed the information contained in identity rotation. |
| 2. Estimator baselines | On weak undirected links, the source score reached AP 0.787 versus 0.374 for the Phase A score, 0.585 for lag correlation and 0.586 for pairwise Granger-style scores. Sparse VAR reached 0.506 on the directed weak-edge task. |
| 3. Information requirements | Reducing history from 450 to 150 sessions lowered base source-aware AP to 0.970. Leaving half the sources unshocked reduced AP to 0.496. With no events at a source, changes to its outgoing coefficients make no contribution to observed responses in the gated model. |
| 4. Misspecification | Corrupted event dates and out-of-window delays reduced AP to 0.456 and 0.143. Additional regimes changed tail thickness, common factors and event overlap. |
| 5. Direction and delay | Correct delay was recovered on all base links and 34.6% with corrupted dates. The strong-reciprocity setting weakened direction identification. |
| 6. Uncertainty | Base planted edges entered the fixed selection budget in 96.4% of resamples versus 0.4% for absent edges. In the real resamples, known partners entered the top decile in 44.5% versus 26.0% for matched firms. We also used shifted event calendars and paired customer intervals. |
| 7. Real-data development | The NVIDIA event pilot preceded tuning on pre-period-adjusted 2025 returns. Development selected market adjustment and a small event weight for the non-index blend. |
| 8. Holdout and verification | Later dates, withheld customers or withheld suppliers defined the main holdouts. Separate checks used FY2026 links, independent customer disclosures and audited primary records for unfamiliar leads. |

## 7 Interpretation

An observed lead has two distinct evidentiary steps. Return association prioritizes a pair under a chosen universe and observation window. Independent commercial records establish the relationship and, where available, its direction, timing and materiality. The strongest evidence for event conditioning comes from controlled networks with known source excitation. In the available filing data, most of the useful ranking signal is already captured by market-adjusted correlation. Common factor removal, nonlinear tail isolation, finer daily timing, and external earnings dates each tested a plausible mechanism for improving this result. None yielded a repeatable recovery advantage across the evaluated networks.

The main filing test samples publicly listed firms and favors substantial, named relationships. Annual disclosures measure a reporting period and can conceal within-year changes in ownership or exposure. The customer-side tests capture different commercial populations. Label coverage, sector overlap, reused cohorts and the small number of fully verified external event networks limit generalization. In practical use, the screen produces an ordered shortlist. Estimates of commercial precision require a defined verification protocol applied to a broader sample of leads and comparison pairs.

## Reproduction

The repository stores the acquisition requirements, archived datasets' checksums, exact experiment entry points and test output tables. To reproduce the main tables, follow the input and environment instructions, then run the simulation, the two 2025 filing experiments, the FY2026 overnight test and the summary script. The final command draws Figure 1 from the stored comparisons. [Input provenance and replication commands](DATA.md) · [Full research findings and case-level outputs](FINDINGS.md)

```sh
python -m experiments.recovery_limits
python -m experiments.large_network
python -m experiments.supplier_replication
python -m experiments.overnight_links
python -m experiments.summarize_link_tests
python -m experiments.plot_manuscript_comparisons
```
