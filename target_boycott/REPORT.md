# Did the boycott cost Target market share?

*Data through December 23, 2026. Reproduce with the commands at the end.*

## Answer

**Target clearly lost market share during the boycott, and it has since won back
a little over half of it. The boycott probably contributed, but public data
cannot prove how much.**

- Target's share of U.S. general merchandise store sales fell from **11.6% to
  11.2%** in the boycott year (February 2025 to January 2026).
- Compared with similar retailers, Target's growth fell short by **1.5 to 4.3
  percentage points**, roughly **$1.6 to $4.6 billion** of revenue. That is
  everything that went wrong at Target specifically, *not* the boycott alone.
- Swings this size also happen at retailers nobody boycotted. By the usual
  statistical standard, the shortfall is **suggestive, not conclusive**.

## Timeline

| Date | Event |
|---|---|
| Jan 24, 2025 | Target announces it is ending its DEI goals |
| Late Jan 2025 | Minneapolis civil rights activists call for a boycott |
| Feb 28, 2025 | One-day "economic blackout" covering several retailers |
| Mar 5, 2025 | Rev. Jamal Bryant's 40-day "Target Fast" begins, later extended |
| Feb 1, 2026 | Michael Fiddelke replaces Brian Cornell as CEO |
| Mar 11, 2026 | Bryant ends his campaign; other organizers say theirs continues |

"Boycott year" below means Target's fiscal 2025, February 2025 to January 2026.

## 1. Market share fell, then partly recovered

![Market share](figures/1_market_share.png)

| Share of | FY2023 | FY2024 | Boycott year | First 9 months: 2024 / 2025 / 2026 |
|---|---|---|---|---|
| General merchandise stores | 11.8% | 11.6% | **11.2%** | 11.3% / 10.8% / 11.1% |
| Broad basket* | 2.62% | 2.58% | **2.43%** | 2.51% / 2.36% / 2.41% |

*\*General merchandise, food, health and personal care, clothing, furniture and
electronics, sporting goods and hobby, and online sales.*

- Over the first nine months, Target has regained about 58% of the general
  merchandise share it lost, but only about a third on the broad basket.
- Share was already slipping before 2025. In general merchandise, the boycott-year
  figure sits 3.4% below that earlier trend. On the broad basket it is only 1.3%
  below, because Target was already losing ground to online sellers.

## 2. The problem was fewer shopping trips

![Traffic](figures/2_traffic.png)

Transactions had grown for three quarters in a row, then fell in all four boycott
quarters (average -2.2%) while average spend per trip slipped only 0.5%. Fewer
trips is what a boycott would look like, though a general loss of appeal would
look the same.

Placer.ai's estimates show how sudden the change was. Visits were up 5% to 11.8% in the
first four weeks of 2025, then down 4.0%, 8.6% and 3.9% in the three weeks after the
announcement. Walmart fell too, but less: 2.7%, 2.9% and 1.4%.

## 3. Target did worse than similar retailers

![Synthetic control](figures/3_synthetic_control.png)

| Method | Boycott-year shortfall |
|---|---|
| Versus grocery and warehouse chains | -1.5 to -3.2 points |
| Versus all 13 peers | -2.7 to -3.9 points |
| Versus discretionary retailers | -3.4 to -4.3 points |
| Versus "statistical twin" (synthetic control) | -3.0 points |

Each range compares two definitions of "normal": the two years before the boycott,
or only the year before. Dropping any single peer moves the all-peer result only
between -2.0 and -3.0.

## 4. Why this is not proof

![Placebo test](figures/4_placebo_test.png)

I ran the same test on each peer as if it had been boycotted. If Target's result were
clearly special, it would stand far apart. It does not:

- Against all peers, four of the 13 had a swing at least as large (p = 0.36).
- With the stricter synthetic control, one of 12 did (p = 0.15).
- The usual threshold is p < 0.05. With this few peers, the lowest p-value
  possible is about 0.07 to 0.08, so **this test could never have reached it**. Read
  the result as "cannot tell", not "no effect".
- The twin is imperfect. It also missed by 3.6 points in Q1 2024, before any boycott.

## 5. The stock market gives no clear signal

After adjusting for the market and peers, Target's share price did not move
significantly around the announcement (+2.3% over two days, t = 0.7), the start of the Target Fast
(-5.4%, t = -1.7) or its end (-1.6%, t = -0.8). The start is also contaminated:
Target reported earnings the day before, in a week of tariff news.

From the day before the announcement to the end of the campaign, Target returned
-9% against +12% for the S&P 500. Since then it has returned +38% against +10%.

## 6. How much was the boycott?

**Evidence for a real effect**
- The drop in visits began within days of the announcement.
- The loss was in trips, not basket size.
- Target underperformed in every quarter, against every peer group.
- Then-CEO Cornell said reaction to the DEI decision played a role in the
  first quarter of 2025, but that the company "can't reliably estimate" each factor.

**Evidence that other things mattered**
- Target had already lagged peers in 2023 and early 2024.
- Management also blamed tariffs and weak consumer confidence.
- **The rebound started before the campaign ended.** Placer.ai shows visits up
  6.6% to 10.3% in the weeks from February 2, 2026, right after the CEO change and
  over a month before Bryant's March 11 announcement.
- The 2026 gains are measured against a weak 2025, which flatters them.

**My judgment:** the boycott likely explains some of the shortfall. The full
$1.6 to $4.6 billion is best read as a rough ceiling, assuming nothing else at
Target was unusually *good* that year. Any claim of an exact boycott figure goes
beyond what public data supports.

## Limits

- **Revenue is not a perfect match for the market data.** Target's total includes
  advertising and other income. The Census "general merchandise" category covers stores and
  excludes many online sales. Use the change in share, not its exact level.
- **Peers may have been affected.** Shoppers who left Target went somewhere, which
  would overstate the gap. Some peers also faced boycott calls, which would understate it.
- **Peer revenue is company-wide.** Walmart and Costco include foreign sales and
  fuel, and fast growers such as Five Below are adding stores.
- **Dollar Tree is excluded** because selling Family Dollar rewrote its history.
  Ross is missing its latest quarter, so it is left out of the statistical twin.
- **Traffic figures were copied from Target's press releases** through a page reader.
  Two sets (all of Q4 2023, and Q3 2026 average spend) could not be checked word
  for word. They do pass the test that traffic times average spend equals comparable sales.
- **Recent Census months are preliminary** and may be revised.

**What would settle it:** store-level or household purchase data (Numerator, Placer.ai,
Consumer Edge). If the boycott drove the losses, they should be larger where more
participants live. That comparison is the natural next step.

## Method notes

- Revenue is compared per day, because fiscal 2023 had an extra week at most of these retailers.
- Share trend: log share on a linear trend plus quarter effects, fitted on FY2022 to FY2024.
- Peer comparison: difference-in-differences on year-over-year growth, with placebo tests.
- Synthetic control: non-negative peer weights summing to one, fitted on 12 pre-boycott
  quarters (mainly BJ's, Gap, Kohl's, Macy's and Best Buy).
- Event study: returns modeled on the S&P 500 and a peer average over the earlier 230 trading days.

## Sources

- Revenue: [SEC XBRL company facts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000027419.json)
- Market size: [Census Monthly Retail Trade](https://www.census.gov/retail/mrts/www/mrtssales92-present.xlsx), not seasonally adjusted
- Share prices: Yahoo Finance, adjusted for dividends
- Traffic and comparable sales: Target releases, e.g.
  [Q4 2025](https://corporate.target.com/press/release/2026/03/target-corporation-reports-fourth-quarter-and-full-year-2025-earnings) and
  [Q3 2026](https://corporate.target.com/press/release/2026/11/target-corporation-reports-third-quarter-earnings)
- Early 2025 visits: [Retail Brew / Placer.ai](https://www.retailbrew.com/stories/2025/02/20/exclusive-foot-traffic-fell-at-target-after-it-backtracked-on-dei)
- Early 2026 visits: [Placer.ai](https://placer.ai/anchor/articles/targets-turnaround-plan-begins-to-bear-fruit) (read in search results, not in full)
- Cornell's statement: [theGrio via Yahoo](https://finance.yahoo.com/news/target-admits-dei-rollback-boycotts-133529503.html)
- Boycott start: [PBS/AP](https://www.pbs.org/newshour/nation/after-target-backs-away-from-diversity-programs-civil-rights-activists-call-for-a-boycott), [Fortune](https://fortune.com/2025/03/07/target-boycotted-40-days-lent-decision-drop-dei-initiatives/)
- Boycott end: [Axios](https://www.axios.com/2026/03/11/target-boycott-ends-dei), [theGrio](https://thegrio.com/2026/03/11/dr-jamal-bryant-target-boycott-ends) (read in search results)
- CEO change: [Target](https://corporate.target.com/press/release/2025/08/target-appoints-michael-fiddelke-as-chief-executive-officer)

## Reproduce

```
python3 -m venv .venv && .venv/bin/pip install numpy pandas scipy matplotlib openpyxl
.venv/bin/python fetch_data.py    # optional: refresh the CSVs in data/
.venv/bin/python analysis.py      # writes results.json
.venv/bin/python charts.py        # writes figures/
.venv/bin/python -m unittest -v
```
