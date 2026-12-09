# Stock Topics

Homepage and static Chart.js dashboards for Robinhood, Starbucks, Nike, Meta, and Fiserv. Choose a company from the homepage or top navigation to explore its metrics. The Earnings navigation item contains CoreWeave in an expandable bar. Meta's Financials view covers Q1 2021 through Q3 2026. The 2021–2024 revenue, net income, shares and EPS rows come from Meta's quarterly earnings releases (linked by quarter in `data/meta.json`); R&D and 2025–2026 financials come from the Financials sheet of `META.ods`. Q4 2021–2024 R&D is the workbook's full-year amount less Q1–Q3. R&D charts show quarterly expense and its percentage and dollar changes from the prior quarter. Meta's Cash view covers Q1 2020 through Q3 2026, with all values copied from the workbook's Cash sheet. Side-by-side construction in progress bar charts show the quarterly change and full quarter-end balance. The change is not a measure of cash spent on construction. Paired depreciation and amortization charts show each quarterly amount and its change from the prior quarter.

The CoreWeave bar in Earnings opens its dashboard, which uses `data/coreweave.json`. Q1–Q3 2025 and Q1–Q3 2026 come from `Coreweave (CRWV).ods` Sheet1. Q4 2025 and the Q4 2024 YoY benchmark come from [CoreWeave's Q4 2025 results](https://investors.coreweave.com/news/news-details/2026/CoreWeave-Reports-Strong-Fourth-Quarter-and-Fiscal-Year-2025-Results/). Revenue per share and earnings per share are calculated from revenue, net loss, and diluted shares. Revenue / Net Income plots net loss below zero. Cost Mix % shows cost of revenue, technology and infrastructure, and SG&A as percentages of operating expenses. Growth charts compare revenue and operating expenses with the preceding quarter (QoQ) and the same quarter a year earlier (YoY). The workbook's Q4 columns contain full year figures and are omitted from the quarterly charts.

The Fiserv (FISV) company card opens a dashboard showing quarterly diluted shares with revenue and net income per share, a separate revenue and net income chart, and stacked revenue mix charts in dollars and percentages for processing and services versus product. Q1–Q3 2025 and Q1–Q3 2026 come from `FISV.ods` Sheet1. Standalone Q4 2024 and Q4 2025 figures come from [Fiserv’s Q4 2025 results](https://investors.fiserv.com/news-releases/news-release-details/fiserv-reports-fourth-quarter-and-full-year-2025-results); the workbook Q4 columns are full-year totals. Net income is attributable to Fiserv. Q3 2026 includes a $6.45 billion goodwill impairment.
=
The Shipping navigation item and Safe Bulkers (SB) home card open a page with Overview, Fleet NAV, Earnings Power, and Compare & Sources tabs. Overview charts quarter-end vessel count, the balance-sheet "Vessels, net" carrying amount in USD millions, and average fleet age from Q1 2022 through Q3 2026. It also compares quarterly TCE with a separate bar for vessel operating expense plus G&A across the same 19 quarters. The figures come from Safe Bulkers' [2022](https://www.sec.gov/Archives/edgar/data/1434754/000131786123000006/f21523sb6k.htm), [2023](https://www.sec.gov/Archives/edgar/data/1434754/000131786124000007/f21324sb6k.htm), [2024](https://www.sec.gov/Archives/edgar/data/1434754/000131786125000010/f21925sb6k.htm), [Q4 2025](https://www.sec.gov/Archives/edgar/data/1434754/000131786126000008/f022326sb6k.htm) and [Q3 2026](https://www.sec.gov/Archives/edgar/data/1434754/000131786126000056/f111326sb6k.htm) results. The chart recalculates expenses per available day to match the reported TCE denominator. Earlier quarter totals come from `Safe Bulkers (SB).ods`; Q3 2022 TCE and available days were corrected from the [Q3 2022 filing](https://www.sec.gov/Archives/edgar/data/1434754/000131786122000053/f111022sb6k.htm). Each fleet row in `data/safe_bulkers.json` links to the Safe Bulkers filing that reports it. The workbook's duplicated Q3 2022 vessel carrying amount was corrected from that quarter's filing. "Vessels, net" is an accounting carrying amount, not a market value; advances for vessels and assets held for sale are separate balance-sheet lines. The home card's quarterly revenue comes from the same JSON file, copied from `Safe Bulkers (SB).ods`; the latest figure is confirmed by [Safe Bulkers’ Q3 2026 filing](https://www.sec.gov/Archives/edgar/data/1434754/000131786126000056/f111326sb6k.htm). The logo comes from [Euronext Athens’ Safe Bulkers listing announcement](https://athens.euronext.com/en/more-options/announcements/safe-bulkers-inc-lists-euronext).

CoreWeave cash flow rows in `data/coreweave.json` carry a `cashFlowBasis` field. Q2 2025 and Q2 2026 are six-month year-to-date amounts, while Q1 and Q3 entries are standalone quarters and FY entries are annual. The Q1 2025 fair-value adjustment and operating cash flow and the Q3 2025 prepaid-expense adjustment and operating cash flow were corrected against the quarter-specific source links in the JSON. Q2 2025's fair-value adjustment was also reclassified from a spurious non-cash interest line to match the filing; its total did not change. These cash flow rows are not yet charted.

The CoreWeave cash flow and debt charts use `data/coreweave_cash_debt.json`, with a direct source link for each quarter. Cash flow values are standalone three-month figures, including Q2 values taken from the quarterly columns in earnings releases. The funding gap is operating cash flow less cash purchases of property and equipment; net debt proceeds are debt issuance proceeds less repayments. These do not reconcile one-for-one because other investing and financing cash flows, noncash equipment additions, and debt accounting also affect balances. Debt balances are quarter-end carrying amounts; cash excludes restricted cash, and lease liabilities are separate. The recourse/non-recourse split is shown only for Q4 2025, Q2 2026, and Q3 2026, where it is separately reported in the cited balance sheets. Interest expense is plotted as an expense and as a percentage of revenue, not as cash interest paid.

The CoreWeave wordmark SVG comes from CoreWeave's official website; its dark wordmark paths are shown in the site's light text color for contrast.
The Fiserv wordmark SVG comes from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Fiserv_Logo.svg) and keeps its orange brand color.

## Starbucks Cost Changes

Starbucks' product and distribution costs rose from 30.9% of revenue in fiscal 2024 to 31.4% in 2025 and 32.3% in 2026. The `SGA` field in `data/financials.json` combines store operating expenses, other operating expenses, depreciation and amortization, and general and administrative expenses; it rose from 55.0% of revenue in 2024 to 59.0% in 2025, then fell to 57.0% in 2026. Restructuring and impairments added 2.4% of revenue in 2025 and 1.8% in 2026, versus essentially zero in 2024. Starbucks attributed the 2025 cost pressure to store closures, labor investments, inflation, and sales that did not keep pace with costs. [FY2025 results](https://investor.starbucks.com/news/financial-releases/news-details/2025/Starbucks-Reports-Q4-and-Full-Fiscal-Year-2025-Results/default.aspx) · [FY2026 results](https://investor.starbucks.com/news/financial-releases/news-details/2026/Starbucks-Reports-Q4-and-Full-Fiscal-Year-2026-Results/default.aspx)

## Rothera Daily Data

`data/rothera_history.json` starts with the October 20, 2026 clearing file. `data/rothera_snapshot.json` is the latest day shown on the site. Volume is a contract count, not a dollar value; topics are inferred from product-code prefixes.

The GitHub Pages workflow in `.github/workflows/static.yml` checks for new [Rothera clearing files](https://publicfiles.rotheramarkets.com/) at 10:17 AM New York time each day, updates both JSON files, commits any changes, and deploys the site. It also runs from the Actions tab or on pushes to `main`. A missing daily file is retried on the next run.

To add a downloaded file manually:

```bash
python3 scripts/update_rothera_history.py --csv /path/to/mkt_eod_YYYYMMDD.csv
```

To backfill earlier dates, run `python3 scripts/update_rothera_history.py --start-date YYYY-MM-DD`. The dashboard currently shows the latest day; the history is available for future monthly, six-month, and YTD views.

## Robinhood Chain

The Robinhood Chain topic shows daily mainnet transactions, active addresses, total value secured, chain revenue, L1 costs, and estimated chain profit. It fetches the public [growthepie chain series](https://www.growthepie.com/chains/robinhood) in the browser, so no API key or scheduled data commit is needed. The economics section also shows 7-day, 30-day, and since-launch totals calculated over dates with all three USD series available. Charts offer 30-day, 90-day, and full-history views. Each daily summary card displays its own latest available UTC date because source metrics can update at different times. Active addresses are distinct addresses, not people; total value secured is not DeFi protocol TVL. Estimated chain profit subtracts L1 costs from chain revenue and does not represent Robinhood's retained share or company net income.

## Robinhood Stock Price in Transaction Charts

The stock price line in both transaction revenue charts uses the average of each month's high and low, then averages those monthly values within each quarter or year. The monthly metrics file supplies prices from December 2022 through May 2026. [Yahoo Finance historical prices](https://finance.yahoo.com/quote/HOOD/history/) supply the missing traded months in `data/robinhood_stock_prices.json`. HOOD began trading on July 29, 2021, so earlier financial quarters have no stock price.

## Revenue Per Funded Customer vs Robinhood ARPU

The dashboard's revenue per funded customer chart currently calculates quarterly revenue per ending funded customer:

```js
Revenue / TotalCustomers * 1000
```

Robinhood's reported ARPU is different. Robinhood defines ARPU as total revenue divided by the average number of funded customers at the end of the current period and the end of the immediately preceding period. For quarterly periods, Robinhood reports ARPU annualized.

That means Robinhood's reported quarterly ARPU is closer to:

```js
Revenue / averageFundedCustomers * 1000 * 4
```

So the dashboard's revenue per funded customer will usually be much lower than Robinhood's reported ARPU because it is not annualized and uses ending customers instead of average customers.

## Gold Subscriber Milestones

Use these milestones for the vertical line annotations on the Gold subscriber chart.

| Milestone | Date | Source |
| --- | --- | --- |
| 1k free margin | April 2019 | [CNBC](https://www.cnbc.com/2019/04/11/ahead-of-ipo-buzz-robinhood-introduces-new-premium-trading-features.html) |
| Morningstar research | April 10, 2019 | [Robinhood Newsroom](https://robinhood.com/us/en/newsroom/a-new-gold-experience/) |
| IRA Match | February 1, 2024 | [InvestmentNews](https://www.investmentnews.com/retirement-planning/robinhood-is-paying-3-percent-bonuses-for-ira-rollovers-is-it-enough/248810) |
| Credit Card Gold | March 27, 2024 | [Robinhood Newsroom](https://www.robinhood.com/us/en/newsroom/the-new-gold-standard-introducing-the-robinhood-gold-card) |
| AI Insights | March 27, 2025 | [neobanque.ch](https://neobanque.ch/blog/robinhood-strategies-banking-cortex-gold-event-2025/) |
| Robinhood Strategies | March 27, 2025 | [neobanque.ch](https://neobanque.ch/blog/robinhood-strategies-banking-cortex-gold-event-2025/) |
| Mortgage loans | November 3, 2025 | [Robinhood Newsroom](https://robinhood.com/us/en/newsroom/robinhood-sage-home-loans/) |
| Platinum credit card | March 4, 2026 | [Robinhood Newsroom](https://robinhood.com/us/en/newsroom/robinhood-unveils-the-future-of-family-finance-at-robinhood-presents-take-flight/) |
| High yield on cash switch | TBD | TBD |
| Options | TBD | TBD |
