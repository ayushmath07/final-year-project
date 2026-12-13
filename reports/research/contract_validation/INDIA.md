# Indian market transfer check

We used [Screener](https://www.screener.in/) for issuer document discovery, followed by direct checks of FY 2024–25 corporate filings hosted by BSE. All three explicitly name Maruti Suzuki among their customers. This is a small purposive check, with no claim of blind enrollment or exhaustive labels.

| Supplier and annual report | PDF page | Repeated shock score | Absolute return Pearson rank | Absolute residual Pearson rank |
|---|---:|---:|---:|---:|
| [Subros](https://www.bseindia.com/xml-data/corpfiling/AttachHis/5569ecf9-0df5-489a-8e94-bc3e15f20dd4.pdf) | 28 | 0 | 481 | 1,720 |
| [Lumax Industries](https://www.bseindia.com/xml-data/corpfiling/AttachHis/2d7d0e56-485c-44e5-aecd-4c32d951b792.pdf) | 142 | 0 | 1,602 | 575 |
| [JTEKT India](https://www.bseindia.com/xml-data/corpfiling/AttachHis/f88dc850-b6c1-468d-b61d-e01108c32d9a.pdf) | 8 | 0 | 877 | 1,028 |

Use the 61 available [NSE daily security reports](https://archives.nseindia.com/products/content/sec_bhavdata_full_02012025.csv) for January through March 2025. Replace the eight-digit date in the example URL with DDMMYYYY. February 26, March 14 and March 31 returned no report. Use the EQ series, log close divided by previous close (log of the ratio), complete finite observations and nonzero sample standard deviation. This gives 1,886 instruments including Maruti. The roster includes ETFs and excludes incomplete histories. It is not a count of distinct companies. There is no separate corporate-action reconciliation.

Subtract the same-day cross-sectional median log return and divide by each instrument's sample standard deviation of residuals. Set magnitudes below two to zero and use absolute magnitudes otherwise. Apply the repository's repeated agreement score with Maruti as the sole buyer and all 1,886 instruments in the vendor normalization, excluding self from the final list. The comparison ranks absolute daily correlations before and after median subtraction. Break ties by ticker at ten decimals. Only 20 candidates obtained a positive repeated score, so none of these three was a top-ten result under any method. Zero-score ranks are arbitrary. The short window provides little repeated extreme-event evidence. It cannot establish absence of a commercial link or settle the longer-history question.

## Longer window, exploratory

Extending the same weekday archive requests back to 1 April 2024 produced 248 distinct report dates through 28 March 2025. Deduplicate on the actual report date and security since some holiday requests return an earlier session, including a Saturday. This does not guarantee all special trading dates. Among 1,454 complete candidate instruments, 534 scored positively, yet all three known suppliers still scored zero. The raw Pearson ranks were 453, 700 and 965 in table order, with median-adjusted ranks 1,103, 734 and 357. In the intersection of the two candidate rosters (1,453 instruments), neither approach recovered any of the three at ten checks in either window. This was an after-the-fact check on the same labels.
