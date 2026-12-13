# What can stock prices tell us about business relationships?

**Phase B findings · 13 December 2026**

Stock prices can help decide which companies to investigate first. They can also miss real customers and suppliers. **We have seen gains above tenfold in specific tests of share transfers, contract activity and fund holdings. A general tenfold advantage for hidden business links remains unproven.**

## Did the new price rule recover customers in China?

Across [three A-share years with disclosed customers](echo/README.md), our rule found **12 matches in 2,450 checks**. Pearson correlation found 23. Six customers were unique to our lists. The rule that allowed only delayed reactions found none. The theoretical example of a relationship with zero correlation remains unconfirmed here.

## What did the combined research show?

In the [same two contract networks](partner_prediction/TRANSFER.md), the earlier binary rule found **73 later partners in 500 checks**. The open route method found 65. Comparing buyers by their past suppliers found six, while comparing suppliers by their past buyers found 16. That changes the apparent gain from 10.8× to 4.1×. The published history check found that 41 of the 73 had appeared before the six-month input window. In a [separate 2026 test](partner_windows/README.md) with three years of prior partners excluded, the published binary and timing methods each found 11 in 250 checks, while the open route rule found six. The public lists support recounting the results. Some ranking code remains private.

The [market-wide shock test](award_var/README.md) explains why extra emphasis on big price moves can fail. Somewhere among roughly 500 stocks, a big move occurred recently enough to flag **1,487 of 1,492 days**. Treating almost every day as special gave little useful separation. In 100 checks, the weighted and unweighted lag models each found one documented connection and ordinary price correlation found seven.

## Can we find a customer or supplier missing from last year's records?

We removed every pair already recorded in each input year. We then looked for indirect routes through other buyers and vendors. Across two [historical tests](partner_prediction/RESULTS.md), we found **five later matches in 200 checks**. Ordinary correlation on daily spending totals found none. Counting suppliers that worked on the same awards found nine.

Four of our five matches had a familiar company name under another registration. This makes a continuing relationship look new. Combining all similar registrations can make the opposite mistake by creating a chain of companies that never dealt through the same IDs. We [proved how to bound the number of such routes](partner_prediction/THEORY.md). When we checked each step against the original IDs, a follow-up analysis found 42 matches in 1,000 checks versus 30 after combining registrations first. At 200 checks the counts were ten and eleven. That analysis still needs a separate test.

## What changes when we know how a fund invests?

Imagine putting the same amount of money into each stock. Over time, the fastest-growing stocks become the largest holdings. We used that rule to work backwards from the prices of eleven funds and 491 companies. We then used the inferred groups to analyze eleven more funds from another provider. We [saved all predictions](https://github.com/ayushmath07/final-year-project/commit/4d43340) before downloading the October 2025 holdings.

With ten guesses per fund, **we identified 159 of 220 large positions**, compared with 48 for ordinary correlation. Giving correlation the same fund rules raised its score to 117. Using the companies' public sector labels and the fund rules found 208. The new approach helps most when those labels are hidden.

With only one guess per fund we found the largest holding among the companies we could check **19 times out of 22**. Ordinary correlation found one, correlation with the fund rules found ten and public sector information with the rules found 19. The 19-fold difference depends on one comparison. These funds share many companies. A fund holding shares is a different relationship from a company buying goods from another. [All results and an example with almost zero correlation](partition/RESULTS.md)

## Can a fund own a lot of a stock without moving like it?

Yes. [XLC reported](https://www.sec.gov/Archives/edgar/data/1064641/000175272425043825/xslFormNPORT-P_X01/primary_doc.xml) about 4.59% of its assets in AT&T. Yet over 84 trading days their correlation was −0.0104, almost zero. Correlation ranked AT&T 478th among 487 possible holdings. We asked how well the rest of the stocks could reproduce the fund's movements if we left AT&T out. Our rule ranked it sixth. It was the fifth-largest holding we could check.

Across 33 funds, we used ten checks per fund and found **202 large positions versus 87 for ordinary correlation**. Standard portfolio fitting found 212. Using the fund's sector and the size of each company in the index found 274. The method can reveal exposures that correlation misses, but even a near-perfect price fit can give the wrong holdings. The trading prices and SEC holdings were collected separately. [Results, checks and limitations](fund_recovery/RESULTS.md)

## When can stock prices reveal a buyer?

When a buyer promises its own shares, the value of the deal moves with the buyer's stock. We looked at 38 companies leaving a US index, with roughly 500 possible partners each. Seven qualifying deals paid shares. **Our price rule and ordinary correlation both picked the right partner first in all seven.** The other 31 guesses had no qualifying match.

The timing matters. All seven deals were public by the time these price windows began. Six had enough data to repeat the test earlier. Moving the price window back a year cut both methods from six hits to one. This is evidence that prices reflect a known commitment. The experiment cannot establish that prices predicted the deal. [Results and transaction records](settlement/RESULTS.md)

## When do ten similar portfolios tell us the same thing?

We tried counting managers separately only when their other holdings did not repeat the same pattern. In two fresh historical tests, we checked 20 pairs and found **all 10 eligible share transfers**. The other ten checks produced no eligible match. The simple count found nine, the best correlation comparison seven, and ordinary correlation zero. If each security got at most one guess, ordinary correlation found six and both counting rules found ten.

The filter helped most when deciding how many leads to send for review. Requiring six matching managers produced 463 leads. Checking for repeated portfolios reduced that to 27, with the same ten verified transfers. Each estimated share exchange rate was within 0.1% of the announced rate. These are traces of completed transactions in share counts. Finding a hidden supplier from stock prices remains harder. [2022 results and sources](distinct/RESULTS.md) · [How a real transfer can have zero correlation](distinct/THEORY.md)

## Can we find a business partner we haven't seen before?

We hid the partners' names and pairings in US subcontract records and looked for repeated matches in daily spending totals. The method found **223 later matches in 500 checks**, versus two for ordinary correlation and 192 for correlation on logged amounts with at least five shared dates. At the smaller, primary budget the stronger correlation rule won 120 to 115. [Original test](contract_flows/README.md)

**219 of those 223 matches had already appeared in the input year.** We then removed every previously recorded pair and filled all 500 slots again. The same method found 13 matches. Simply picking the most active firms found 16. With access to past partner lists, counting indirect connections found 37. A pair missing from one year's sample could still have worked together before. [Follow-up and evidence](flow_novel/README.md)

Using stock prices alone on a smaller group, our shock method found ten documented pairs in 130 checks. Ordinary correlation found 25 and market-adjusted correlation found 32. [Price comparison](contract_flows/STOCK.md)

## What happened when we could investigate only 20 pairs?

We hid the names in two sets of SEC filings and ranked 236,794 possible pairs. The simple rule counted how often investors gained shares in one company in proportion to their holdings in another. With ten checks per period, it found **10 verified transfers versus one for ordinary correlation**. The strongest logarithmic correlation comparison found six. Our new probability-based method also found six.

The result changed with the budget. When we checked one candidate for each of 59 securities, the simple rule found 12 and ordinary correlation found three. These experiments use the traces of completed mergers and distributions in portfolios. They tell us little about hidden suppliers from stock prices alone.

There was also a clear failure. The statistical test raised 33 unsupported alerts for the same company. Ten managers accounted for most of those matches, and some portfolios held hundreds of other stocks in almost identical proportions. Repeated agreement among managers can exaggerate the evidence for a link. [Full results and issuer records](witnesses/RESULTS.md) · [Mathematical assumptions](witnesses/THEORY.md)

## Can we identify a buyer after a stock disappears?

We hid company names and compared 36 securities with 4,216 possible partners each. For example, investors who held Cadence Bank often gained about 2.475 Huntington shares per Cadence share. The [merger filing](https://www.sec.gov/Archives/edgar/data/49196/000114036126003083/ef20064500_8k.htm) confirmed that exact exchange rate.

With one check per security, counting how many portfolios fit the same ratio recovered all eight eligible transfers. Our more complicated test recovered seven, ordinary correlation two, and correlation on log-transformed share increases six. The simple rule still produced 28 unsupported guesses. Many securities disappeared in cash deals or changed identifiers, and two genuine counterparties were outside the search list.

With ten checks across the entire network, the simple rule recovered eight transfers versus three for the best correlation comparison. A tie could have lowered eight to seven. We have strong evidence that share counts can reveal completed transfers. The broader question of identifying hidden suppliers from price movements remains open. [Full comparison](conversions/RESULTS.md) · [When the mathematics predicts a large gain](conversions/THEORY.md)

## When the number of shares gives away a link

Suppose many investors receive one share in a new company for every four shares they own in its parent. We can look for that pattern across thousands of portfolios without knowing the parent or the ratio in advance.

We tested ten newly listed companies, each with roughly 495 possible parents. **The first choice was correct in all ten cases.** Correlation on stock prices found none. Correlation on log share counts found seven. A simpler rule that counted how many portfolios fit a common ratio also found all ten.

We also found a trap. GE distributed GE HealthCare shares at one for three and GE Vernova at one for four. Their investors could therefore end up with three Vernova shares for every four HealthCare shares. We recovered exactly that ratio, although neither business distributed the other. A strong match can reveal shared history while leaving the direct relationship uncertain. [Issuer reports, methods and limits](allotments/RESULTS.md)

## What changed when we removed industry moves?

We saved predictions for 490 companies before opening June 2025 filings. We looked for stocks that each manager held in unusually large proportions compared with the index. In 530 checks, the original paired method found 18 such holdings and correlation found 15. The difference was too small to establish a reliable win. Using separate industry groups to strip out shared price moves reduced our count to eight.

Reusing last year's list and filling empty slots by index size found 161. That sounds like a tenfold win until we check what it found. Of the 161 hits, 159 were repeats. Among 95 comparable entries new to the top ten, 16 had no matching holding in last year's covered reports. All seven methods missed those 16. [Results, proof and records](sector_split/RESULTS.md)

## Why two stocks can look connected

We ranked every possible pair among 490 companies, then opened the SEC portfolio reports. With ten checks each for 46 reporting managers, our new score found one of the 272 largest covered positions. Correlation found two. Both tended to select other companies in the manager's industry.

Picking the largest index stocks found 182. But even shuffling portfolios among managers would have produced about 180 hits with those same lists. Size helped us guess what many managers held. It told us little about what distinguished one manager from another.

We also proved a result for a specific mathematical model where a shock can push a partner's price in either direction. With enough observations, pairing large and quiet days reveals the hidden response even when correlation is zero. A separate simulation with 4,000 sessions gave a 95% lower bound of 18.05× for the improvement over correlation **in that model only**. [Portfolio results](mandates/RESULTS.md) · [Proof](mandates/THEORY.md)

## What the insurance records revealed

We saved predictions for 462 potential employers before opening the 2024 insurance records. We found 554 documented links to seven insurers. With ten checks per employer, our new method found 20 and ordinary correlation found 21. Each found only three links missing from the 2022 records.

There is a trap in how we measure success. Putting the same seven insurers on every list would find every covered link and appear to beat correlation by 26 times. That trick tells us nothing about which employer chose which insurer. When we gave every method the same seven choices and allowed just one check, last time's insurer was a much better guide than either stock-price method. [Results and mathematical explanation](plan_network/RESULTS.md)

## The federal contract test

We ranked potential partners for 494 companies and saved the lists before checking federal subcontract records. Each method had ten places per company, or 4,940 places in total. The records documented 32 distinct relationships in this group. Here is how many each method found.

| What the method looks for | Verified links found |
|---|---:|
| Two stocks moving together after adjusting for the market | 10 of 32 |
| A change in how much a partner's stock fluctuates the next day | 2 of 32 |
| A repeated change in the pattern of a partner's next-day returns | 1 of 32 |

These counts measure recovery of known relationships. A pair missing from the records may still do business together. [Original results](distribution_recovery/subawards/results_2025.csv) · [How the test worked](distribution_recovery/SUBAWARD_COHORT.md)

**Why changing the weights cannot fix this result.** For 27 of the 32 documented relationships, at least ten other candidates scored higher on both experimental measures. Any rule that always puts those competitors first can recover at most five relationships. Even knowing the answers would leave that rule behind correlation's ten. This limit applies to these two scores and this test. [Pair-by-pair evidence](distribution_recovery/subawards/pair_limits.csv)

There is a second limit. Even a perfect method could find only 32 documented links here. With correlation already finding ten, the largest measurable improvement is 3.2×. Testing a tenfold claim requires a different independent benchmark with enough verified relationships.

## Why the simulation looked so promising

In one simulated network, a shock to a supplier made its customer's stock more volatile without making the two prices move in the same direction. Across 20 trials with 280 companies and 2,016 trading days, our distribution method found an average of 238 of 240 planted links. Correlation found 20.65 at the same review budget. That is **11.53×** under this specific mechanism. With 504 trading days the advantage fell to 6.51×. [Simulation results and assumptions](distribution_recovery/RESULTS.md)

## How a real connection can disappear from view

At the Big Bend power plant, deliveries from one mine fell to zero while total coal deliveries rose. Across 26 cases where deliveries from a known mine fell by at least 10%, other suppliers fully offset the loss in six. Looking only at total deliveries can hide the loss of an important supplier. [Fuel records and comparisons](fuel_network/RESULTS.md)

We also tested whether stock losses around public announcements about two outages would reveal exposed companies. None of the three documented companies reached the top ten. We chose those cases knowing the relationships, so this small study helps explain the method's limitations. [Outage dates and rankings](infrastructure_clocks/RESULTS.md)

## What helped us find real suppliers

We compared the coal burned at 245 power plants with coal delivered by mines to other plants. We used heat, sulfur and ash measurements and accounted for supplier size. Before downloading the 2025 records, we saved every prediction on GitHub.

Our first choice was a documented supplier at **101 of 245 plants**. Comparing production and consumption over time found 14. That looks like a large gain, but the gap shrank when the comparison method received the same kinds of coal measurements and supplier sizes. It found 95. A simpler matching rule found 105.

With ten checks per plant we found 349 of 407 documented links on the candidate lists. Of those 349, only 14 were absent from our earlier records. The biggest lesson is that physical evidence helps distinguish suppliers. Stock prices alone have yet to show the same ability. [Full experiment and limitations](fuel_signatures/RESULTS.md)

## What is ready and what remains open

The daily screening tool ranks possible partners using market-adjusted correlation by default. The experimental methods remain available for comparison. The [paper](large_network/MANUSCRIPT.md) reports all six hypotheses and eight experiment families. The [mathematical analysis](distribution_recovery/IDENTIFICATION.md) shows how a direct business effect and a shared outside influence can produce exactly the same stock-price history under specified assumptions.

The next research question is whether independent information about contract size, supplier replacement or the timing of disruptions can distinguish those explanations. A convincing test needs fresh companies and records, rankings fixed before verification, and the same number of investigations for every method.
