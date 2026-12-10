# Recovering disclosed commercial links from daily stock returns

## Main finding

In the second held-out test, the selected screening model placed 30 of 79 filing-documented partners among the first ten candidates. Median rank was 31. For both Carnival and Royal Caribbean, OneSpaWorld ranked first among 146 screened suppliers. The supplier reported that these cruise groups accounted for 39.6% and 28.2% of its 2025 revenue respectively. Other links were difficult to recover. For Walmart, Newell Brands ranked 140th. The filings corroborate relationships during the observation period; this experiment does not establish when the relationships first became publicly known. [OneSpaWorld annual filing](https://www.sec.gov/Archives/edgar/data/1758488/000119312526062456/osw-20251231.htm)

The second model uses market-adjusted returns. Within each customer’s candidate pool it combines three percentile rankings: 90% absolute correlation, 5% signed response on a two-standard-deviation customer shock day and 5% signed response one session later. Response magnitudes aggregate both positive and negative shocks, with five pseudo-observations of shrinkage. Development selected the smallest event weight in the grid. Candidate enrollment uses the supply-chain dataset; the specific test relationships were withheld from parameter selection. This is a retrospective ranking study among possible counterparties.

## Real test results

Win rate is the probability that a labeled supplier scores above an unlabeled matched candidate, averaging first within customer and then across customers. A tie contributes half a win. Intervals resample whole customers 10,000 times and do not account for every dependency involving shared suppliers.

| Test | Documented pairs / customers | Selected method | Correlation | Difference [95% interval] |
|---|---:|---:|---:|---:|
| Index companies, delayed shocks | 19 / 11 | 39.2% | 77.7% | −38.5 pp [−60.9, −16.4] |
| Suppliers outside the index panel, blended score | 79 / 54 | 62.4% | 62.2% | +0.2 pp [−1.6, +1.9] |

The first test scored 242,556 ordered pairs among 493 covered securities. The second tested distinct supplier labels on the same calendar half, so the two tests share market conditions. Comparison firms were matched on a sector ETF proxy, volatility and dollar turnover. True industries, business mix and market capitalization can still differ. A strong score can arise from common exposures. The 2025 sample favors disclosed major customers, firms with retrievable prices and sufficiently complete histories.

## Six hypotheses

**Identifiability limit.** Consider two possible markets. In the first, a customer shock determines its observed return (X_t=Z_t), and a commercial link transmits that shock to the supplier with (Y_{t+1}=bX_t+e_{t+1}). In the second, there is no link: external news (Z_t) moves the first firm immediately and the second one session later, with (Y_{t+1}=bZ_t+e_{t+1}). Give the innovations the same joint law in both markets. Every observed pair of return paths then has the same distribution, even with a nonzero lagged response and unlimited observations. Any rule using only these returns therefore makes the same decision in distribution in both worlds. With equal prior probabilities its average accuracy for distinguishing these two worlds is exactly one half. Observing a valid firm-specific intervention or checking external commercial records can supply information missing from prices. This explains why a perfect return-only detector is mathematically unavailable and why success here is measured through independently corroborated rankings.

| Hypothesis | Answer from these experiments |
|---|---|
| H1. Recover planted connections better than correlation | Supported in the source-triggered simulator. Across 20 base networks, source-aware average precision was 1.000 versus 0.138 for correlation. The real-data comparison above shows the advantage does not transfer directly. |
| H2. Sensitivity to signal, shocks, density and noise | Partly supported. Weakening edges reduced source-aware AP to 0.759; rare events to 0.899; leaving half of sources unshocked to 0.496. Doubling edge count barely changed base AP, and heavy-tailed innovations gave 0.988. |
| H3. Event conditioning adds predictive information | Supported under known localized propagation. In filing-labeled cohorts, ordinary, dated and incremental tail-response variants have not shown a reliable gain over correlation. The fixed 10% incremental tail blend gained 1.4 percentage points in H2 2025 with a paired interval of −0.5 to +3.4 points, then lost 0.6 points in FY2026. The result for specific externally dated operating exposures varies by case. |
| H4. Documented links rank above matched controls | Supported for the blended real-data screen in the non-index supplier cohort: 62.4%, 95% interval 53.6–70.8%. Correlation produced a similar result. Controls may contain genuine undocumented links. |
| H5. Direction is recoverable under asymmetry | On one-way synthetic edges the stronger direction was recovered in 100% of base cases. Adding reverse effects at 90% of the forward strength reduced accuracy to 69.6%. A dated commercial link confirms neither price-transmission direction nor causation. |
| H6. Stable edges contain more true connections | Supported in synthetic and bootstrap comparisons, with mixed chronological evidence. Synthetic true edges entered the selection budget in 96.4% of resamples versus 0.4% for absent edges. Documented partners reached the top decile in 44.5% of real-data resamples versus 26.0% for matched controls. Agreement across disjoint time blocks failed to improve known-link recovery at an equal review budget in 2025 and added one hit in FY2026. |

## Eight experiment families

1. **Firm identity.** Correct source labels produced base AP 1.000; rotating firm identities gave 0.166; using a common event calendar gave 0.723. When shocks occurred simultaneously across all firms, identity rotation had no effect.
2. **Baselines.** On the weak-signal synthetic undirected skeleton, source scoring gave AP 0.787, Phase A scoring 0.374, lag correlation 0.585 and pairwise Granger-style scoring 0.586. The directed sparse VAR gave AP 0.506 on the directed task. Real-data results favor a correlation-led screen.
3. **Information requirements.** The 13 synthetic regimes include 150 versus 450 sessions, 12 versus 30 nodes, weak versus strong edges, sparse coverage, and dense networks. In this gated model an origin with zero shocks contributes exactly zero to every response; changing its outgoing coefficients leaves the observations identical. Thus no algorithm can universally recover all links from these observables.
4. **Misspecification.** Corrupting event dates reduced AP to 0.456. A four-step propagation delay with a two-step fitted horizon gave 0.143. The study also includes heavy tails, common omitted factors and overlapping shocks.
5. **Direction and delay.** Base dominant-delay accuracy was 100%; it fell to 34.6% with corrupted dates and zero outside the fitted horizon. Direction and timing are separately scored on known synthetic edges.
6. **Uncertainty.** Synthetic edge-selection votes use within-block lag products; real stability uses 80 moving-block resamples per test origin. Shifted-calendar controls and paired customer bootstrap intervals accompany the real rankings.
7. **Real-data development.** The dated NVIDIA pilot preceded the larger studies. Pre-2025 data determined normalization and factor exposures. First-half 2025 development selected parameters. Annual filings supplied retrospective labels. Matching and coverage rules are in DATA.md.
8. **Held-out test.** The initial study held out customers and later dates. The replication held out non-index suppliers and later dates. Every replication pair has a rank, stability estimate, matched comparison set and filing URL in heldout_evidence.csv. A source-level audit verified the fiscal-year ties for 16 of those 79 archived pairs and refined four rows. The remaining 63 retain their original extracted labels.

The evidence supports screening for candidate economic links. Further evidence for the shock-specific contribution requires an untouched period or independently sourced network and more precise event timing. Optimizing on either reported test would invalidate its held-out interpretation.

## Follow-up on fresh FY2026 links

The overnight experiment separates a customer's previous-close-to-open gap from a candidate supplier's ensuing open-to-close return. It uses 2025 estimates for market adjustment and scale, and examines 2026 prices through each supplier's fiscal year-end. The model retains the 90% correlation and 10% event weight from development; the event component now uses the ordered within-day measurements. A shock requires an absolute standardized gap of at least two. Some origins have few shocks: the median across evaluated links is five. Opening prints are daily vendor observations and can occur asynchronously.

Of 43 FY2026 filing-derived labels, 33 links across 16 customers met the data, period and matched-control requirements. Each search included 678–680 candidates. Correlation won 79.2% of the matched comparisons; the blend won 78.2%; the shock-only score won 41.6%. A continuous overnight-to-intraday association scored 55.3%, and shifting the shock calendar scored 52.1%. The blend's improvement over correlation was −1.0 percentage point, with a paired customer-bootstrap interval of −3.6 to +1.5. A later observation period and finer time ordering again support the correlation-led screen while leaving the incremental timing hypothesis unsupported.

The blend ranked Mercury Systems 10th of 678 candidates for RTX, 17th for Northrop Grumman, and 20th for Lockheed Martin. Mercury reported these firms accounted respectively for 15%, 10% and 11% of fiscal 2026 revenue. The filing identifies actual business ties; similar industry exposure could also explain some of the statistical ranking. [Mercury Systems FY2026 Form 10-K, Customers](https://www.sec.gov/Archives/edgar/data/1049521/000104952126000045/mrcy-20260703.htm)

Run `python -m experiments.overnight_links` to regenerate `overnight_fy2026.csv`, which records each method's rank, eligible candidate count, observation days, shock count, controls and source filing. Because fiscal ends differ, scores are retrospective over windows of 59–145 trading days. Candidate and control availability depend on coverage. The year-end dates come from annual filing filenames, and annual revenue amounts do not measure daily exposure.

## Checking predictions absent from the reference network

We took the first six customer tickers alphabetically in the archived second-half 2025 rankings. For each, we selected the highest-ranked supplier remaining after excluding known filing and H100 links in both directions. All six were originally rank one. We froze the resulting rows before searching for new evidence (SHA-256 d4c00e44ccb8120af46c6ad611fe70f58e463edbba4618d0adff6759a1f25584). This small alphabetical sample screens for candidates outside the edge list; the supplier universe was previously screened for participation in a supply chain.

| Origin | Candidate | Evidence from the public-record search |
|---|---|---|
| American Airlines | Hillman Solutions | Unverified. Hillman's filing names Home Depot and Lowe's as major customers. [Hillman 2025 annual filing](https://ir.hillmangroup.com/financial-information/sec-filings/content/0001822492-26-000019/hlmn-20251227.htm) |
| Apple | Astronics | Unverified. The product and customer material reviewed did not establish this pair. [Astronics Test Systems](https://www.astronics.com/subsidiary?subsidiaryItem=astronics+test+systems) |
| AbbVie | Kontoor Brands | Unverified. Kontoor's annual report describes retail customers including Walmart. [Kontoor annual report](https://d1io3yog0oux5.cloudfront.net/_5d273dbdf9aeab9a2f405cb37417386c/kontoorbrands/db/700/41109/annual_report/KONTOOR-BRANDS-INC_AR_2025_final.pdf) |
| Adient | MasterBrand | Unverified. MasterBrand describes a dealer, retail and builder distribution network. [MasterBrand annual report](https://s201.q4cdn.com/943623151/files/doc_financials/2025/ar/2025_MasterBrand_AR-bmk-03.pdf) |
| Amazon | John B. Sanfilippo & Son | Unverified. A product appearing on a marketplace would require separate evidence identifying the contracting buyer. |
| Avnet | Silicon Labs | Corroborated distribution relationship through Premier Farnell. Silicon Labs lists Farnell as a distributor, and Avnet includes Premier Farnell in its FY2025 filing. The directory has no effective date and does not quantify sales during the evaluation window. [Silicon Labs directory](https://www.silabs.com/about-us/find-a-distributor) · [Avnet filing](https://ir.avnet.com/static-files/438048be-53d7-4311-96e9-e276d329e73c) |

One candidate has independent commercial corroboration; five remain unresolved. None met a stricter requirement for a dated, quantified FY2025 exposure in this search. Public disclosure is incomplete, so five unresolved pairs cannot be counted as five false predictions. Likewise the earlier 62.4% matched win rate cannot be read as the probability that a top-ranked unfamiliar pair is a real supplier. Run `python -m experiments.freeze_discovery_candidates` to regenerate the shortlist.

## External customer-side test: Apple's FY2023 manufacturing suppliers

Apple's own list covers 98% of direct materials, manufacturing and assembly spending by value. This differs from the earlier supplier filings, which preferentially identify customers important to the reporting supplier. Only the intersection with the price universe is evaluated. The hand crosswalk records 26 supplier names with page numbers; 15 qualified for the end-2022 index universe and price coverage. Other candidates are unlabeled. [Apple FY2023 supplier disclosure](https://www.supplychainreports.apple/files/doc_downloads/2024/04/Apple-Supplier-List.pdf)

We applied the frozen 90/5/5 model to 502 candidates on January–September 2023 trading sessions, fitting the market model and scales on 2022. Across the 15 disclosed suppliers the median rank was 377 of 502 and none reached the top 25. The highest was 3M (75); Broadcom was 489th. The blended model won 44.7% of comparisons against unlabeled candidates with the same 2022 sector-ETF proxy. Correlation alone won 44.9%. The immediate response won 51.4%, and the next-session response won 55.4%. Seven Apple shocks met the frozen threshold. In a subsequent timing check, 78 of 185 nonzero rotations of the signed event calendar matched or exceeded the actual next-session win rate. Rotations are dependent and this diagnostic is exploratory.

This single-customer network provides a counterexample to broad claims of reliable supplier recovery. It also illustrates why matched enrichment in the earlier filing cohorts cannot be extrapolated to every origin or supplier list. Same-sector comparisons here do not additionally match volatility and turnover, so differences between cohorts cannot be attributed to disclosure type alone.

Run `python -m experiments.apple_supplier_recovery` to regenerate `apple_fy2023_rankings.csv` and `apple_fy2023_calendar.csv`.

## Does stronger revenue dependence make a link easier to detect?

This exploratory analysis uses the existing locked predictions for 131 held-out links and the supplier-reported revenue or sales share in the filing-derived dataset. Purchases and customer-reported shares are ineligible. The 25% threshold was chosen for this diagnostic after the original studies. Each entry below averages the links' matched-control win fractions equally. Earlier headline results instead give customers equal weight.

| Cohort | Below 25% of supplier revenue | At least 25% of supplier revenue |
|---|---:|---:|
| 2025 index, delayed-shock screen | 45.7% (14 links) | 48.0% (5 links) |
| 2025 non-index suppliers, blended screen | 58.6% (57 links) | 58.6% (22 links) |
| 2026 overnight study, blended screen | 68.5% (26 links) | 82.9% (7 links) |

Within each supplier with multiple labeled customers, we compared the matched-control win fractions for customers with unequal revenue shares. A tie earns half credit, and each supplier has equal weight across its eligible comparisons. In the largest cohort, the customer with the greater revenue share had the better result 50.3% of the time (40 comparisons across 25 suppliers; 95% supplier-bootstrap interval 34.7–65.7%). The event component alone gave 52.7%. The other cohorts yielded only three and six comparable suppliers. Each customer's comparison set can differ, and reported revenue shares are annual aggregates.

The apparent exposure gradient in the 2026 blend has little support across cohorts. It provides no validated revenue threshold for deploying the screen. High scores can generate leads for verification; score differences have not been shown to measure dependence in dollars or percentage of revenue. Run `python -m experiments.customer_exposure` for the per-link and within-supplier results.

## Sector-adjusted shocks on previously excluded fiscal-year links

We evaluated FY2025 labels with a dated fiscal end other than December 31 and at least 60 available trading sessions in 2025 by fiscal end. The earlier calendar-year validation excluded these edges. The follow-up shares the underlying market period and may reuse firms. Each stock's 2024 returns selected the most correlated of 11 sector ETFs. Regression on that ETF and SPY, plus pre-period residual scaling, defined each firm's abnormal return. The original market-only calculation served as a paired control. Across 47 evaluable links from 24 customers, each search ranked 679–680 candidates. The median link had 17 qualifying origin shocks.

The standalone event score equally weights the within-origin percentile ranks of signed same-session and next-session responses to absolute two-standard-deviation origin shocks. The peer comparisons use up to ten unlabeled candidates matched on sector proxy, pre-period volatility and dollar turnover.

| Adjustment | Event-only matched win | Correlation | 90% correlation + 10% response |
|---|---:|---:|---:|
| Broad market | 57.9% | 71.4% | 69.8% |
| Broad market and sector ETF | 63.3% | 72.9% | 72.3% |

For Lam Research, the sector-adjusted event score ranked Ichor Holdings first out of 679 candidates; for Applied Materials it ranked Ichor sixth. Ichor's annual filing names both companies among its three largest customers by 2025 sales. [Ichor annual filing](https://www.sec.gov/Archives/edgar/data/1652535/000165253526000012/ichr-20251226.htm)

The sector-adjusted event-only win rate had a 95% customer-bootstrap interval of 50.4–75.4%. The paired increase from sector adjustment was 5.4 percentage points, interval −4.2 to +14.6. The adjusted blend trailed adjusted correlation by 0.6 points, interval −2.0 to +0.5. Seven of 99 rotated calendars matched or exceeded the actual event-only result. The rotations use common fractional shifts across windows and are dependent; this follow-up is a timing sensitivity check. The two-session score includes contemporaneous co-movement. It cannot establish causal ordering.

Run `python -m experiments.sector_shock_holdout`. The output files retain peer tickers, each method's full-universe rank, dated filing URL, shock counts and calendar checks. The endpoint and sector-proxy selections introduce assumptions; this is evidence that the event-only screen can prioritize real links in one cohort, with substantial uncertainty about improvement over simpler alternatives.

## Issuer-dated earnings and delayed supplier responses

The 2025 calendar-year evaluation has three customers with at least seven held-out supplier links across its index and non-index cohorts: Cardinal Health (eight), McKesson (seven) and Walmart (seven). We recorded all four 2025 quarterly earnings release dates for each from issuer publications or SEC exhibits. The source URLs are in `data/real/customer_earnings_2025.csv`. The study reuses previously evaluated links and matched controls, so it is exploratory. The event dates come from outside the price data.

The origin signal is the sign of its summed standardized market- and sector-adjusted returns on the release date and next trading session. This two-session convention accommodates both before-open and after-close releases. We measure each supplier's response over those same two sessions and separately over the next two sessions, after the origin window closes. Link strength is the absolute mean of signed responses. Benchmarks use full-year absolute adjusted-return correlation and the four largest nonoverlapping absolute two-session origin moves scored in the same manner. The latter is a retrospective equal-event-count comparison. Match wins average first within customer and then equally across the three customers.

| Calendar or benchmark | Concurrent response | Delayed response |
|---|---:|---:|
| Issuer earnings dates | 35.1% | 58.8% |
| Four largest origin price moves | 35.3% | 43.8% |
| Full-year correlation | 41.1% | 41.1% |

The delayed earnings result was 56.3% for Cardinal Health, 57.1% for McKesson and 62.9% for Walmart. Omitting the same calendar quarter for each origin gave delayed win rates of 52.0–58.0%. Of 246 nonzero common session offsets, 17 matched or exceeded the delayed earnings score; 239 matched or exceeded the concurrent score. The shifted control recalculates the sign of the origin's actual return at each pseudo-event. The offsets share data, so this is a sensitivity check. Industry concentration, a previously analyzed price period and only three issuers limit generalization. The observation supports testing delayed responses to public news on an untouched cohort. It does not establish that earnings caused supplier moves.

Run `python -m experiments.customer_earnings_windows`. The files `customer_earnings_links.csv` and `customer_earnings_calendars.csv` retain link-level results and all timing controls.

## Replicating the earnings result on the remaining issuers

The same two-session response rule gave a 48.4% matched win rate on 51 other customers, compared with 58.8% on the three pilot customers. We checked all 250 trading-session calendars against Nasdaq's reported EPS field; the calendar reproduced all 12 pilot release dates. Of the 54 remaining customers with originally held-out links, 51 had four distinct reported quarters with eligible dates. This yielded 204 events and 71 distinct documented links. Issuers were disjoint from the earnings pilot. Prices, relationship labels and matched controls had appeared in earlier non-earnings experiments, so this is a replication of the timing rule within 2025.

| Measure | Matched win rate | 95% customer-bootstrap interval |
|---|---:|---:|
| Delayed response after earnings, signed by origin return | 48.4% | 40.0–57.1% |
| Delayed response after four largest price moves | 43.7% | 35.7–51.8% |
| Full-year adjusted correlation | 64.2% | 54.9–73.2% |
| Pre-announcement response signed by subsequent origin return | 47.0% | 39.8–54.2% |
| Delayed response signed by reported EPS surprise (44 customers) | 48.0% | 39.1–56.8% |

The primary earnings score trailed correlation by 15.8 percentage points (paired interval −27.6 to −3.8). Its 4.7-point advantage over extreme price moves had a paired interval of −5.5 to +15.3 points. The post-announcement advantage over the pre-announcement control was 1.5 points (−8.5 to +11.5). Moving the earnings calendar matched or exceeded the actual delayed score in 144 of 246 offsets. Omitting one quarter at a time produced delayed rates from 43.0% to 51.4%. These comparisons give no reliable evidence of a general delayed-earnings advantage under this protocol. Sparse quarterly sampling, shared suppliers and common market dates limit inference.

![Matched win rates and customer-bootstrap intervals](earnings_replication.png)

Run `python -m experiments.customer_earnings_windows --replication`. The coverage table records all exclusions; the summary and link-level files preserve paired estimates and results for each origin. The separate data notes describe the date source and spot checks.

## General Motors and the 465-company academic price panel

We ranked 464 potential counterparties using GM's eight market-adjusted shocks over 251 trading sessions in 2022. The model and five parent-company labels were fixed before scoring (commit `34289a4`). GM identified the suppliers in March 2023. Only five distinct supplier groups were mapped conservatively to this US large-company panel. The result concerns one buyer and this subset of its award recipients. [GM's 2022 supplier awards](https://news.gm.com/home.detail.html/Pages/news/us/en/2023/mar/0324-soy.html) · [Mendeley adjusted prices](https://data.mendeley.com/datasets/kc5chp4tzd/1)

| Disclosed supplier group | Blended rank | Correlation rank | Event-only rank |
|---|---:|---:|---:|
| Interpublic (Jack Morton) | 49 | 35 | 317 |
| Microsoft | 105 | 82 | 463 |
| Qualcomm | 276 | 280 | 171.5 |
| Nucor | 423 | 443 | 55.5 |
| ExxonMobil | 438 | 422 | 452 |

All three methods recovered zero of the five in the top 25. The blend's median rank was 276. Each supplier was compared with 20 unlabeled firms matched on prior-year volatility and co-movement with GM. The blend won 36% of those comparisons, event-only won 36%, and correlation won 41%. All comparisons share the same GM history. Removing any single shock while holding correlation fixed still gave zero top-25 recoveries. The award list is selective, and the workbook selects stocks with long price histories that were index members in March 2023. This limits both label coverage and generalization.

Delta, United and Alaska Air Group occupied the first three blended ranks. A follow-up search found no dated primary evidence establishing any of those carriers as a direct GM supplier in 2022. All three remain unresolved. A separately selected example illustrates the limits of award labels. BorgWarner ranked fifth, and its 2022 annual filing explicitly identifies GM as a primary North American customer. Correlation ranked BorgWarner second and event-only ranked it 111th. The filing verifies a commercial link outside the five frozen labels. This post-scoring check does not change the primary endpoint or establish an advantage from shocks. [BorgWarner 2022 Form 10-K, risks related to customers](https://www.sec.gov/Archives/edgar/data/908255/000090825523000013/bwa-20221231.htm)

Run `python -m experiments.gm_supplier_recovery` to reproduce [all candidate ranks](gm_2022_rankings.csv), [the matched comparisons](gm_2022_comparisons.csv) and [the eight leave-one-shock-out rankings](gm_2022_leave_one_shock_out.csv).

## Dated Boeing shocks and airline fleet exposure

Two aircraft incidents gave us external event timing and independently verifiable exposure. We froze the same five-airline peer group, dates, fleet records and the primary ranking rule before looking at returns (commit `ed68b73`). The score is the negative sum of a stock's standardized market-adjusted returns over the first two US trading sessions following the incident. Boeing's own first-session residual was −5.35 standard deviations in 2019 and −6.64 in 2024. The 2019 window precedes the March 13 US order and captures the crash news and anticipation of a possible grounding. The January 2024 window begins after the FAA order. [2019 FAA order and timeline](https://www.govinfo.gov/content/pkg/FR-2019-03-18/html/2019-05067.htm) · [2024 FAA chronology](https://www.faa.gov/newsroom/updates-boeing-737-9-max-aircraft)

| Incident | Exposed airline outranks unaffected peer | Prior Boeing correlation | Two sessions, adding industrial factor | Other windows matching or exceeding event |
|---|---:|---:|---:|---:|
| 2019 737 MAX | 6/6 | 3/6 | 5/6 | 4/48 |
| 2024 737-9 | 5/6 | 2/6 | 5/6 | 12/49 |

In 2019, United, Southwest and American ranked fourth, fifth and seventh among 504 stocks. Alaska, which had no grounded aircraft that year, ranked ninth. Adding the XLI industrial factor moved the three exposed carriers to 10th, 24th and 34th. In 2024, Alaska and United ranked 92nd and 470th among 501 stocks. United had 79 affected aircraft and a positive two-session market-adjusted return despite the grounding. First-session-only comparisons yielded 4/6 in 2019 and 5/6 in 2024. Next-session-only yielded 6/6 and 3/6. [2019 carrier fleet counts](https://www.airlines.org/wp-content/uploads/2019/11/Heimlich-MediaBriefing-19Nov2019.pdf#page=5) · [Alaska fleet and grounding update](https://news.alaskaair.com/emergency-response/as-1282/) · [United annual filing](https://www.sec.gov/Archives/edgar/data/319687/000010051724000027/ual-20231231.htm)

This result supports testing externally dated product shocks when looking for specific operating exposures within an industry. The 12 comparisons reuse five airlines and two common events, and the comparison windows overlap. Market-wide precision is unknown because fleet labels were adjudicated only for the five carriers. The Alaska incident directly affected both Alaska and Boeing. A common event can generate the observed reaction without price transmission from Boeing stock to Alaska stock. Results do not establish a common best delay across the two incidents or generalization to other products and industries.

Run `python -m experiments.boeing_grounding` for the [event summary](boeing_grounding_summary.csv) and [all stock ranks](boeing_grounding_rankings.csv). The fleet and event sources are attached to the input rows.

## Silicon Valley Bank and disclosed depositors

We tested the same two-session directional score in a different industry using the run on Silicon Valley Bank and its closure on March 9–10, 2023. SVB Financial Group's first-session market-adjusted loss was 27.4 times its 2022 residual standard deviation. We froze the dates, candidate rules and the disclosure crosswalk before scoring (commit `2d18464`). Five life-sciences depositors and six life-sciences firms that explicitly disclosed no exposure had usable prices. The primary comparison covered all 30 depositor–control pairs and shared a common two-day window. [FDIC chronology](https://www.fdic.gov/about/financial-reports/reports/2023annualreport/2023-arfinal.pdf) · [Vir deposit disclosure](https://www.sec.gov/Archives/edgar/data/1706431/000119312523067978/d409774d8k.htm) · [PDS control disclosure](https://www.sec.gov/Archives/edgar/data/1472091/000114036123011300/brhc10049614_8k.htm)

| Life-sciences comparison | Run score | Run score with biotech adjustment | March 13 rebound | Prior correlation |
|---|---:|---:|---:|---:|
| Five depositors versus six controls | 14/30 | 16/30 | 15/30 | 12/30 |
| Excluding Savara's March 30 balance | 8/24 | 10/24 | 12/24 | 8/24 |

Half of the other windows (24/48) matched or exceeded the main run score. In the 513-stock search Savara placed 14th, but its filing dates the balance to March 30, after the run. The next verified depositor, Sangamo, placed 213th. Vir disclosed about $220 million at the bank on March 10 and placed 481st. Adding biotech adjustment left Savara in the top 25 and moved Vir to rank 502. Rocket Lab had usable prices and was included in the broad search. Roku was omitted due to unavailable usable history. [Savara annual filing](https://www.sec.gov/Archives/edgar/data/1160308/000095017023010967/svra-20221231.htm) · [Sangamo deposit disclosure](https://www.sec.gov/Archives/edgar/data/1001233/000162828023007777/sgmo-20230313.htm) · [Vir deposit disclosure](https://www.sec.gov/Archives/edgar/data/1706431/000119312523067978/d409774d8k.htm)

The event did not reliably distinguish actual depositors even within the industry. The sampled firms may have differed in deposit size relative to cash, uninsured share and access to backup liquidity, and competing news hit stocks during a broader banking crisis. Unlike the fleet comparisons, this sample showed little directional separation despite an extreme and externally dated source shock. These tests suggest that validating the nature of the exposure matters as much as locating the event.

Run `python -m experiments.svb_deposit_recovery` to regenerate the [ranks](svb_2023_rankings.csv), [coverage](svb_2023_coverage.csv), [pairwise summary](svb_2023_summary.csv) and [placebo results](svb_2023_placebo.csv). Use `--download` to populate the local chart cache. The chart provider stores earlier prices for Sangamo under SGMOQ following a documented ticker change. [Sangamo SEC ticker disclosure](https://www.sec.gov/Archives/edgar/data/1001233/000110465926105905/tm2624942d1_8k.htm)

## Chronological stability and independent verification

The daily-return screen was tested on two disjoint halves of each existing evaluation window. In the 2025 holdout, requiring a top-ten rank in both blocks gave 12 known links in 148 blended leads. The full-window blend found 13 at the same number of leads per customer. In the broader FY2026 test the agreement rule found one known link in 27 leads, compared with zero for the full-window blend at that review budget. Results count only the archived filing labels. The FY2026 test has 28 customer-by-end-date windows for 16 distinct customers, so several lists share both dates and stocks.

| Cohort | Known links | Full-window blend, 10 per list | Worst-block blend, 10 per list | Both blocks top ten | Full-window blend at the agreement rule's count |
|---|---:|---:|---:|---:|---:|
| 2025 H2 | 79 | 30/540 | 23/540 | 12/148 | 13/148 |
| FY2026 | 33 | 3/280 | 3/280 | 1/27 | 0/27 |

Plain correlation gave 30/540 and 5/280 at ten leads per list. For its own agreement shortlist and matched review count, the corresponding results were 14/151 versus 15/151 in 2025 and 0/42 versus 0/42 in FY2026. Chronological agreement made fewer suggestions. Its effect on recovery at the same review budget varied and gives no reliable improvement by itself.

The four highest-priority FY2026 pairs outside the reference lists were fixed at commit `382d5e4` before searching issuer records. We found evidence of a business tie for three. These are four deliberately selected leads, two of which involve the same candidate, so the fraction gives no estimate of overall precision.

| Pair | Full-window blend / correlation rank | Independent evidence |
|---|---:|---|
| Lockheed Martin and L3Harris | 3 / 2 of 678 | L3Harris described joint supply-chain work with Lockheed Martin in May 2026 during the scoring window. A separate September announcement explicitly named Lockheed Martin as a contracting customer. [May operating relationship](https://www.l3harris.com/newsroom/press-release/2026/05/l3harris-strengthens-global-srm-supply-chain-new-pac-3-supplier) · [September contract announcement](https://investors.l3harris.com/news/news-details/2026/L3Harris-Receives-Landmark-PAC3-MSE-Propulsion-Contract-to-Power-Americas-Arsenal-of-Freedom/default.aspx) |
| Northrop Grumman and L3Harris | 4 / 1 of 678 | L3Harris reported that its Australian subsidiary received a services contract from Northrop Grumman Australia in 2024. The published three-year term covers the scoring window, although the source does not confirm invoices or delivery in 2026. [Contract announcement](https://www.l3harris.com/newsroom/editorial/2024/04/strengthening-australian-industry-capability-through-sovereign) |
| CVS Health and UnitedHealth | 1 / 1 of 680 | UnitedHealthcare's 2026 Florida community-plan catalog documents CVS providing pharmacy benefit fulfillment to plan members. This corroborates the pair in the reverse commercial direction from the screening convention. [2026 plan catalog](https://prd-uhccommunityplan.uhc.com/assets/plandocuments/memberinformation/FL-OTC-Benefit-Catalog-HAT.pdf#page=1) |
| McDonald's and Yum Brands | 3 / 1 of 678 | A direct commercial agreement remains unresolved after checking announcements and quarterly filings from both issuers. [McDonald's filing](https://www.sec.gov/Archives/edgar/data/63908/000006390826000051/mcd-20260331.htm) · [Yum filing](https://www.sec.gov/Archives/edgar/data/1041061/000104106126000119/0001041061-26-000119-index.htm) |

Correlation alone also placed all three corroborated pairs in the top three in both blocks. Their sources establish the business ties. Their rankings supply little evidence for a distinct contribution from the shock component.

Run `python -m experiments.chronological_link_stability` for the [full summary](chronological_stability_summary.csv), [window-level comparison](chronological_stability_windows.csv) and [frozen shortlist](chronological_stability_shortlist.csv). The [audit table](chronological_stability_audit.csv) carries the evidence record for each pair.

## Incremental response beyond linear co-movement

We fitted a two-standard-deviation hinge to the origin return. For each candidate and horizon, we measured the association with the hinge after removing the linear effect of the origin return from both variables. In the next-session model, we also removed the origin's return on the response date. In a planted example with 3,000 sessions, the new statistic scored the nonlinear same-session and next-session responses 0.611 and 0.627 at their true horizons. The corresponding pure linear responses scored 0.009 and 0.026. The regression test reproduces this separation. [Partial regression method](https://elischolar.library.yale.edu/cowles-discussion-paper-series/380/)

In development on 69 links across 48 customers, the 25% tail blend had the highest matched win rate in the fixed grid. It led correlation by only 0.09 percentage points and placed 19 known suppliers in the top ten versus 24 for correlation. We saved its weight before running the two test cohorts (commit `1a3c5cb`). Both cohorts have been used in earlier experiments.

| Method | H2 2025 win rate, 79 links | FY2026 win rate, 33 links | Top-ten hits, H2 2025 / FY2026 |
|---|---:|---:|---:|
| Correlation | 62.2% | 79.2% | 30 / 5 |
| Existing daily blend | 62.4% | 77.3% | 30 / 3 |
| Incremental tail alone | 56.3% | 51.3% | 10 / 0 |
| Linear lag alone | 55.4% | 43.3% | 9 / 0 |
| Fixed 10% incremental tail blend | 63.6% | 78.6% | 31 / 2 |
| Development-selected 25% incremental tail blend | 61.3% | 76.6% | 25 / 1 |

The 25% blend's paired differences versus correlation were −0.9 points in H2 2025 (95% customer-bootstrap interval −4.1 to +2.3) and −2.6 points in FY2026 (−7.3 to +1.0). The 10% blend's differences were +1.4 points (−0.5 to +3.4) and −0.6 points (−3.6 to +1.3). The six methods use the same archived controls within each analysis. Different cohort windows and candidate universes limit direct comparison between years. These results address whether a nonlinear stock-price response adds ranking information, even with the ordinary linear response removed. They do not establish an incremental advantage.

Run `python -m experiments.incremental_shock_response` for the [test summary](incremental_shock_test_summary.csv) and [link-level results](incremental_shock_test_links.csv). The [development table](incremental_shock_development.csv) records every weight considered.

## Do shocks uncover leads correlation would miss?

The development-selected 25% tail blend moved 286 unlabeled candidate-window pairs into the top 25 from below the correlation cutoff. Correlation alone placed 265 unlabeled candidate-window pairs above that cutoff that the blend left below it. Both kinds of candidate were available in 26 of 28 windows and for all 16 customers. We took the four largest distinct-customer promotions and matched each to a correlation-only lead at a comparable review position for the same customer and time window. All eight names were fixed before looking up commercial evidence (commit `843277e`). Each focal window contained 678 candidates.

| Origin | Promoted lead, correlation → blend rank | Correlation-only lead, correlation → blend rank |
|---|---|---|
| CVS Health | Johnson & Johnson, 111 → 24 | Snap-on, 24 → 85 |
| Target | Nike, 94 → 18.5 | Zoetis, 18 → 62 |
| Cisco | Constellation Brands, 100 → 25 | Avery Dennison, 25 → 48 |
| Deutsche Bank | Newmont, 91 → 17 | Suncor, 17 → 76 |

The primary-source audit confirmed **zero in-window direct commercial ties in four promoted leads and zero in four correlation-only leads**. All eight are unresolved under the frozen definition. Several have other documented connections. CVS reported direct Johnson & Johnson purchases in 2012 and announced a change involving a Johnson & Johnson product in 2026. The recent announcement does not identify who sold the product to CVS. Target's January 2026 announcement confirms that it appointed a former Nike executive to its board. Cisco identifies Avery Dennison as a technology partner in 2026 without specifying a bilateral contract for the period. Deutsche Bank's June 2026 13F reports investment discretion over positions in both Newmont and Suncor. An institutional holding does not identify a service or lending contract. [CVS historical filing](https://www.sec.gov/Archives/edgar/data/64803/000119312513134512/d511531d8k.htm) · [CVS 2026 announcement](https://investors.cvshealth.com/news/news-details/2026/CVS-Caremark-Expands-Biosimilar-Adoption-Through-Formulary-Updates-to-Improve-Affordability-and-Access/default.aspx) · [Target appointment](https://corporate.target.com/press/release/2026/01/target-appoints-former-nike-and-hanesbrands-executives-to-board-of-directors) · [Cisco partner overview](https://www.cisco.com/c/dam/en_us/about/company-store/ctia-through-cisco-store-overview.pdf#page=6) · [Deutsche Bank holdings](https://www.sec.gov/Archives/edgar/data/948046/000094804626000042/xslForm13F_X02/infotable.xml)

This audit tests the leads most strongly promoted by the 25% tail blend outside the original label file. A lack of corroboration in eight deliberately selected cases gives no estimate of an overall false-positive rate. It does limit the evidence for incremental commercial-link discovery in the cases where shocks changed the rankings most.

Run `python -m experiments.freeze_shock_promoted_leads` for the [frozen pairs](shock_promoted_shortlist.csv) and [window coverage](shock_promoted_coverage.csv). The [audit records](shock_promoted_audit.csv) preserve the source and outcome for all eight leads.

## Primary-source audit of the held-out test labels

Fourteen SEC filings corroborate fiscal-2025 commercial ties for all 16 pairs in the frozen audit sample. The first eight were selected by their high stock-model ranks. The second eight were selected by ticker-pair hash from the remaining 71. The sample was frozen at commit `8e6556b` before the source-level decisions. The verified dataset records filing sections, legal entities where relevant, commercial direction and disclosed revenue measures. [Verified FY2025 links](../../../data/real/verified_fy2025_links.csv)

Four records required refinements. Chord's 12% share from Marathon Petroleum's subsidiary uses total product sales, and Gentherm's 11% from Adient uses product revenues. Ironwood–AbbVie is a reciprocal licensing and development collaboration. Ironwood's reported 100% is a rounded concentration of recognized revenue from the collaborative partner. PennyMac Financial Services' filing verifies servicing and management agreements with PennyMac Mortgage Investment Trust as well as reciprocal loan transactions. The archived 9% aggregate remains unverified and the audited share is blank. Ducommun's fiscal-year customer table reports 17.9% of net revenue from RTX and notes an October 2025 divestiture of an RTX business. That example illustrates the limits of using annual exposure data for a daily-price test. [Chord filing](https://www.sec.gov/Archives/edgar/data/1486159/000148615926000005/chrd-20251231.htm) · [Gentherm filing](https://www.sec.gov/Archives/edgar/data/903129/000119312526059602/thrm-20251231.htm) · [Ironwood filing](https://www.sec.gov/Archives/edgar/data/1446847/000110465926020489/irwd-20251231x10k.htm) · [PennyMac filing](https://www.sec.gov/Archives/edgar/data/1745916/000110465926018142/pfsi-20251231x10k.htm) · [Ducommun filing](https://www.sec.gov/Archives/edgar/data/30305/000162828026011952/dco-20251231.htm)

In the eight-pair hash sample, the blend placed three verified links in the top ten and won 57.1% of its matched comparisons. Correlation won 61.4%. Keeping only the seven directional supplier or service links in that group gave 63.7% and 68.6%, respectively. The audit distinguishes licensing and collaboration revenue, product sales and total revenue for future comparisons of exposure magnitude.

Run `python -m experiments.freeze_filing_label_audit --summarize` to check the audit against the frozen sample and regenerate the [summary](filing_label_audit_summary.csv).

## Removing common moves learned from other stocks

We tested whether common exposures were masking useful pair-specific responses. The adjustment estimates principal components of standardized market residuals from reference stocks. Both companies being scored are excluded from the reference panel. Fit weights, coefficients and residual scales on the preceding year, then use the reference stocks' contemporaneous returns to measure the common moves during the test period. A synthetic check confirmed that a future return can change that day's factor score without shifting the fitted historical factor scores. [Connor and Korajczyk on statistical factors in asset returns](https://www.kellogg.northwestern.edu/faculty/korajczyk/htm/ConnorKorajczykJFE1988.htm)

H1 2025 development selected the original market-only adjustment (71.5% matched wins) over three additional factors (65.4%) and ten (62.7%). This choice was saved before running the holdouts (commit `8f8220a`). Each holdout used the same filing labels, candidate universe and matched firms across adjustments. Test cohorts were reused from earlier experiments.

| Adjustment for the 90% correlation and 10% event blend | H2 2025 matched win rate | FY2026 matched win rate | Top-ten hits, H2 2025 / FY2026 |
|---|---:|---:|---:|
| Market only | 62.4% | 77.3% | 30 / 3 |
| Market and sector ETF | 57.1% | 72.3% | 20 / 2 |
| Market and three reference factors | 60.6% | 72.2% | 28 / 2 |
| Market and ten reference factors | 60.2% | 71.1% | 20 / 2 |
| Market-adjusted correlation alone | 62.2% | 79.2% | 30 / 5 |

FY2026 event-only wins rose from 47.1% with market adjustment to 55.8% with ten additional factors and 58.8% with the sector ETF. The blended ten-factor score was 8.1 points below market-adjusted correlation in FY2026 (95% paired customer-bootstrap interval −12.8 to −3.6 points). The H2 2025 difference was −1.9 points (−8.0 to +4.5). Common variation appears useful for ranking this filing sample. Shared industry risk and real relationships can both contribute to that variation. The adjustment does not fully disentangle the two.

Run `python -m experiments.reference_factor_recovery` for the [test summary](reference_factor_test_summary.csv) and [link-level scores](reference_factor_test_links.csv). The [development results](reference_factor_development.csv) preserve the factor selection.

## Regulatory shocks and announced merger targets

We froze 12 public decisions on announced deals and the expected response sign before scoring. Eight dates across seven deals had sufficient bulk-price coverage. The test ranked 497–503 candidate stocks by their two-session standardized abnormal return in the direction indicated by the ruling. The prior-correlation and event variants each put four targets in the top five, with different cases accounting for the hits. The same score placed zero targets in the top five on the immediate pre-decision window or on the largest recent two-session acquirer move. Both methods used the same candidate counts across each of the eight decisions. The signed target return agreed with the expected direction in five of eight cases.

| Acquirer and target | Decision | Event rank | Prior-correlation rank |
|---|---|---:|---:|
| Anthem and Cigna | Block, February 2017 | 201 | 2 |
| IBM and Red Hat | Clearance, June 2019 | 380 | 12 |
| Aon and Willis Towers Watson | Conditional clearance, July 2021 | 388 | 1 |
| AMD and Xilinx | Clearance, January 2022 | 334 | 1 |
| Microsoft and Activision Blizzard | UK prohibition, April 2023 | 5 | 484 |
| Microsoft and Activision Blizzard | US preliminary injunction denied, July 2023 | 1 | 485 |
| Tapestry and Capri Holdings | Preliminary injunction granted, October 2024 | 1 | 69 |
| Hewlett Packard Enterprise and Juniper Networks | US settlement, June 2025 | 2 | 4 |

Activision's market-adjusted return was negative after the UK prohibition and positive after the denial of the US injunction. The signs were specified from the decisions. Sector adjustment placed Activision sixth and first, respectively. Capri remained first after sector adjustment. The two Microsoft events concern the same deal, Microsoft also reported earnings near the April decision, and HPE's second session was Juniper's last listed trading day. The approval cases that ranked poorly show how anticipation, other approvals and transaction structure can reduce the event signal. [UK inquiry chronology](https://www.gov.uk/cma-cases/microsoft-slash-activision-blizzard-merger-inquiry) · [US court order](https://www.govinfo.gov/app/details/USCOURTS-cand-3_23-cv-02880/USCOURTS-cand-3_23-cv-02880-0) · [Microsoft earnings release, April 25, 2023](https://www.microsoft.com/en-us/Investor/earnings/FY-2023-Q3/press-release-webcast) · [Capri filing](https://www.sec.gov/Archives/edgar/data/1530721/000153072125000015/cpri-20241228.htm)

A separate Albertsons price supplement ranked Albertsons third of 497 after the ruling enjoining Kroger's proposed acquisition. Prior correlation also ranked Albertsons in the top five, at fourth. The three other unavailable bulk cases remained outside the scored set. The main test shows that a named, externally timed change in deal value can identify a counterparty that ordinary correlation sometimes misses. The merger relationships were public at the time and the outcomes come from a small convenience sample. The result concerns state-dependent price exposure around decisions rather than the unknown commercial network studied in the main filing experiments. [Kroger–Albertsons order](https://www.govinfo.gov/app/details/USCOURTS-ord-3_24-cv-00347/USCOURTS-ord-3_24-cv-00347-7/context)

Run `python -m experiments.merger_decision_recovery` for the [bulk summary](merger_decision_summary.csv), [coverage](merger_decision_coverage.csv) and [rankings](merger_decision_rankings.csv). Add `--supplement` for the [Albertsons case](merger_decision_supplement_summary.csv).

## Staggered auto strikes and supplier revenue exposure

The 2023 UAW strike supplied dated walkouts at plants operated by Ford, Stellantis and GM. Filings available before the walkouts give 21 quantitative customer exposures across eight suppliers. We fixed the dates, the negative response direction and the evaluation rules before scoring. For each date, the outcome measures how often the supplier with the higher disclosed automaker revenue share had the stronger negative one-session standardized abnormal return. Pairs with equal disclosed shares are excluded. [Frozen protocol](UAW_PROTOCOL.md) · [Filed exposure records](../../../data/real/uaw_supplier_exposures.csv) · [Strike dates and sources](../../../data/real/uaw_strike_events.csv)

| Walkout and first reaction session | Verified supplier exposures | Unequal exposure comparisons | Event ordering | Prior-correlation ordering |
|---|---:|---:|---:|---:|
| Ford Kentucky Truck, October 12 | 7 | 20 | 50.0% | 55.0% |
| Stellantis Sterling Heights, October 23 | 8 | 27 | 18.5% | 37.0% |
| GM Arlington, October 24 | 6 | 15 | 53.3% | 53.3% |
| Primary mean across Ford and Stellantis | | | 34.3% | 46.0% |

Adding the consumer discretionary ETF left all three concordances unchanged. Fifty-four of 60 shifted pre-strike calendars equaled or exceeded the actual Ford–Stellantis concordance. These windows overlap, and the supplier comparisons reuse companies. Neither dimension provides independent replications. GM released earnings before trading on October 24, so Arlington is descriptive. The primary estimates address dependence on the whole automaker. They cannot isolate exposure to a struck plant or resolve anticipation during the bargaining episode. [GM earnings schedule](https://investor.gm.com/events/event-details/general-motors-company-q3-2023-earnings-conference-call) · [Date comparisons](uaw_strike_placebo.csv)

Each broad scan used 505 candidates. The event score put zero of the 21 documented exposures in the top ten across the three scans. Prior correlation put 17 in the top ten. The test deliberately added the verified suppliers to the point-in-time index universe. Other candidates have unknown exposure. The strike-date response showed little ability to order the documented exposures, even though the commercial links themselves are established by public filings. [Rankings](uaw_strike_rankings.csv) · [Price coverage](uaw_strike_coverage.csv) · [Event-level scores](uaw_strike_summary.csv)

The follow-up located program-level records for specific suppliers. STRATTEC identifies part sales for the Super Duty and Ram 1500. Ford assembled the 2023 Super Duty at two plants, including Kentucky Truck. Adient disclosed a replacement Ram 1500 seat award, and Stellantis lists the Ram 1500 at Sterling Heights separately from the Ram 1500 Classic. A Tarrant County tax-abatement record links Lear's operations to GM's Arlington plant historically. These records verify program links or a historical facility link. They leave the suppliers' October 2023 shipments and revenue by plant unresolved, so no plant-level exposure ordering was scored from them. [STRATTEC FY2023 filing](https://www.sec.gov/Archives/edgar/data/933034/000095017023046852/strt-20230702.htm) · [Ford 2023 assembly sites](https://www.fromtheroad.ford.com/us/en/articles/2023/2023-ford-f-series-super-duty---the-most-powerful-and-connected) · [Adient program award](https://investors.adient.com/~/media/Files/A/Adient-IR/documents/q1-fy22-earnings-presentation.pdf#page=7) · [Stellantis facility roster](https://stellantisnegotiations2023.com/wp-content/uploads/2023/07/2023_Stellantis_NA_Manufacturing.pdf#page=1) · [Tarrant County record](https://www.tarrantcountytx.gov/content/dam/main/OpenBooks/2026_transparency_stars/tax-abatement-agreements/CO110422_GeneralMotorsRetooling_accessible.pdf#page=1)

## Supplier facility fires and disclosure timing

Ford filings document production effects from fires at two supplier sites, the Meridian Magnesium facility in May 2018 and Novelis's Oswego hot mill in September 2025. We fixed dated windows for the first physical incident and a later disclosure describing the operational impact. The same stocks were ranked on both dates within each episode. [Case protocol](PLANT_DISRUPTION_PROTOCOL.md) · [Meridian filing](https://www.sec.gov/Archives/edgar/data/37996/000003799618000043/exhibit99to59188k.htm) · [Novelis exposure in Ford's filing](https://www.sec.gov/Archives/edgar/data/37996/000003799625000186/f-20250930.htm)

| Episode | Candidates | Ford rank after the fire | Ford rank after operational disclosure | Pre-incident windows that matched or beat disclosure rank |
|---|---:|---:|---:|---:|
| Meridian Magnesium, 2018 | 504 | 352 | 266 | 37 of 78 |
| Novelis, 2025 | 500 | 278 | 10 | 0 of 90 |

Adding the sector ETF gave disclosure ranks of 306 in 2018 and 11 in 2025. Calibrating each company's score to its own prior return distribution placed Ford in a 12-way tie for first at the 2025 disclosure. The reported midrank of 6.5 therefore describes the whole tied group. At the November 20 Oswego fire, when Ford's exposure was already public, Ford ranked 54th by market-adjusted return and 38th by the historical-tail score. At the October earnings release, Ford's response had the opposite sign to the one assigned to the guidance cut. The earnings release bundled company news with the supply disruption. [Event results](plant_disruption_summary.csv) · [All ranks](plant_disruption_rankings.csv) · [Historical date checks](plant_disruption_placebo.csv) · [Joint Ford–Novelis statement](https://www.sec.gov/Archives/edgar/data/37996/000003799625000210/exhibit99tonovember21202.htm)

The later disclosure ranked Ford higher in both episodes. The 2018 improvement was weak on its own historical comparison, and the 2025 disclosure case had contemporaneous coverage of Ford's reaction. The convenience sample has two facilities and one validated stock endpoint. It gives an example of a documented economic link whose price reaction depended substantially on the information date. A general discovery advantage needs event selection and outcome measurement separated across cases.

## Federal recall filings and documented component manufacturers

The 2024–25 DOT register contained 396 vehicle campaigns from Ford, GM, Stellantis and Tesla. We selected the largest campaigns by reported scope in each automaker-year group. The resulting sample has 95 campaigns. All 95 original indexed Part 573 reports were downloaded, and 79 had text in the component manufacturer name field. Manual checks identified 14 campaign–supplier links with eight US exchange-listed suppliers. The reference labels come from the reports and their attachments, and each parent-company mapping has a separate source. For example, GM listed American Axle as its connecting-rod supplier in an attachment posted alongside the main report. The labels were frozen before scoring. [Protocol](RECALL_PROTOCOL.md) · [Full campaign sample](../../../data/real/recall_supplier_cohort.csv) · [Verified link labels](../../../data/real/recall_supplier_labels.csv) · [GM supplier attachment](https://static.nhtsa.gov/odi/rcl/2025/RMISC-25V274-5056.pdf)

| Cohort | Verified campaign links | Episode groups | Mean upload rank percentile | Mean receipt rank percentile | Mean prior-correlation rank percentile |
|---|---:|---:|---:|---:|---:|
| 2024 | 3 | 3 | 63.3% | 70.8% | 67.1% |
| 2025 holdout | 11 | 8 | 47.1% | 29.3% | 87.5% |

Rank percentile is the fraction of other candidates below the known supplier, with ties counting half. The table averages within groups and then across groups. Four 2025 Magna camera campaigns form one group. All methods used the same 498–507 candidates per filing. Neither event date produced a top-ten hit. Prior correlation put six of 11 documented 2025 links in the top ten, representing three of eight groups. The upload score won over receipt in four of eight groups and over prior correlation in two. Its stronger average relative to the receipt score therefore reflects the size of some differences. [Case ranks](recall_supplier_results.csv) · [Group-averaged summary](recall_supplier_summary.csv)

The elapsed time from the market session aligned with receipt to the one aligned with upload ranged from 3 to 53 calendar days for these 14 cases. Administrative timestamps can diverge from when investors first learn about remediation costs or responsibility. Some original filings confirmed who manufactured a component without showing whether that company incurred the recall costs. This makes the cohort an independent benchmark of commercial links and a limited benchmark of financial shocks. Prior recall research studied prices of the recalling automakers. This experiment asks whether related suppliers can be found in a wide stock ranking. [Recall chronologies](https://pubsonline.informs.org/doi/10.1287/msom.2022.1085) · [Automaker recall event study](https://www.sciencedirect.com/science/article/abs/pii/S0148296323004101) · [Price coverage](recall_supplier_price_coverage.csv)

## Giving more weight to isolated customer shocks

The score discounts customer stock moves that coincide with unusually large moves in many of the customer's 30 closest pre-period peers. The reference counts exclude both companies in each tested pair. H1 2025 selected a blend of 90% correlation and 10% peer-weighted response from four fixed weights. Its development matched win rate was 71.9% versus 71.4% for correlation. The choice was saved in commit `22eee0e` before scoring the two later cohorts. [Frozen protocol](SHOCK_BREADTH_PROTOCOL.md) · [Development results](shock_breadth_development.csv)

| Scoring method | H2 2025 matched wins | FY2026 matched wins | Top ten, H2 2025 / FY2026 |
|---|---:|---:|---:|
| Correlation | 62.2% | 79.2% | 30 / 5 |
| Original blend | 62.4% | 77.3% | 30 / 3 |
| Peer-weighted blend | 62.3% | 78.4% | 29 / 4 |
| Market-wide-weighted blend | 62.0% | 78.1% | 29 / 4 |
| Peer-weighted response alone | 49.4% | 48.5% | 5 / 0 |

The peer-weighted blend changed customer-averaged matched wins relative to correlation by +0.14 percentage points in H2 2025 (95% paired customer-bootstrap interval −1.15 to +1.57) and −0.83 points in FY2026 (−3.65 to +1.77). Compared with the original blend, the changes were −0.05 points (−1.55 to +1.53) and +1.04 points (−0.52 to +2.92), respectively. Rotating breadth weights across the same source shock dates gave mean blended win rates of 61.7% and 77.6%. Both paired intervals for the observed calendar relative to the rotations included zero. The two cohorts had 79 and 33 independently documented links, respectively, and both have been used in earlier experiments. The result leaves little evidence that a cross-sectional definition of an isolated move improves screening in these cohorts. [Test summary](shock_breadth_test_summary.csv) · [Link-level comparisons](shock_breadth_test_links.csv)

## Huawei suppliers and US export restrictions

We froze the policy dates, expected directions, and documented supplier list before scoring prices. Eleven of 12 suppliers had usable coverage in 2019, with 507 candidates in each ranking. Ten of 12 suppliers had usable coverage in 2020, with 502 candidates. In the two sessions after the initial May 2019 listing announcement, all 11 covered suppliers had negative market-adjusted returns, and seven ranked in the top ten by the size of that response. NeoPhotonics and Inphi ranked first and second with both market and semiconductor-sector adjustments. [Frozen protocol](HUAWEI_PROTOCOL.md) · [Exposure records](../../../data/real/huawei_supplier_exposure.csv) · [Candidate rankings](huawei_policy_rankings.csv)

| Policy announcement | Covered suppliers | Market-adjusted matched wins | Market and semiconductor-adjusted matched wins |
|---|---:|---:|---:|
| May 2019 Entity List addition | 11 | 89.1% | 87.3% |
| May 2019 limited license | 11 | 38.2% | 44.5% |
| June 2019 Osaka remarks, descriptive | 11 | 63.6% | 66.4% |
| May 2020 tighter controls | 10 | 50.0% | 55.0% |
| August 2020 tighter controls | 10 | 61.0% | 62.0% |

The 2019 two-event score won 60.9% of market-adjusted matched comparisons and 76.4% after semiconductor adjustment. Prior industry affinity won 63.6%. The same three measures were 60.0%, 58.0%, and 45.0% in 2020. The market-adjusted two-event score placed three documented suppliers in the 2019 top ten and two in the 2020 top ten. Thirteen of 60 historical calendars matched or beat the 2019 result, and eight of 24 matched or beat the 2020 result. The initial listing produced the strongest response. The limited license concerned a narrower range of activities, and subsequent policy changes generated heterogeneous reactions. Matched firms can include other exposed suppliers. [Event results](huawei_policy_events.csv) · [Yearly summary](huawei_policy_summary.csv) · [Historical calendar comparisons](huawei_policy_placebo.csv) · [Commerce Department license announcement](https://content.govdelivery.com/accounts/USDOC/bulletins/2463581)

The completed five-company follow-up verified Analog Devices, Microchip Technology and Texas Instruments. The prior-industry shortlist recovered all three in three reviews. The event shortlist recovered Analog Devices in three reviews. Its two other leads, A. O. Smith and Deere, remained unresolved. Both had company-specific news during the two-session window, a short-seller report for A. O. Smith and quarterly earnings for Deere. The audit supplements the original label set. [Frozen shortlist](huawei_policy_audit_shortlist.csv) · [Five decisions and primary sources](huawei_policy_audit.csv)

## Discovery in twelve unfamiliar companies

After the full-panel correlation review, we froze twelve previously unenrolled origins and five ten-name lists per origin. Across 412 distinct pairs the issuer filings confirmed five relationships. The 90/10 blend recovered three, Pearson, Spearman and shock response each recovered two, and uniform selection recovered zero. Three of the five verified relationships involved Merck. The blend gained 0.08 confirmations per ten over Pearson (paired 95% interval 0.00 to 0.25). The prespecified threshold was one additional confirmation per ten with the interval above zero. [Discovery pilot and evidence](../discovery_pilot/RESULTS.md)
