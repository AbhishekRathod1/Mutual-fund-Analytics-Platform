# Bluestock Mutual Fund Dashboard Blueprint

Target file: `dashboard/bluestock_mf.pbix`

Data source: `db/bluestock_mf.db`

## Page 1: Industry Overview

KPI cards:

- Industry AUM: Rs. 81 lakh crore
- Monthly SIP inflow: Rs. 31,002 crore
- Industry folios: 26.12 crore
- Total schemes: 1,908

Visuals:

- Top 10 AMC AUM bar chart from `fact_aum`
- Monthly SIP trend from `fact_sip_industry`
- Folio growth line from `06_industry_folio_count.csv` or processed equivalent

Slicers:

- Date/month
- Fund house
- Category

## Page 2: Fund Performance

Visuals:

- Risk-return scatter using `fact_performance`
- Fund ranking table with return, Sharpe, alpha, max drawdown, expense ratio
- NAV trend line using `fact_nav`

Slicers:

- Scheme
- Benchmark
- Category
- Date range

## Page 3: Investor Analytics

Visuals:

- Transaction volume by state
- T30/B30 city tier split
- Transaction type donut
- Age-group and income-band distribution

Slicers:

- State
- City tier
- Transaction type
- Age group

## Page 4: SIP & Market Trends

Visuals:

- Monthly SIP inflow heatmap
- Active SIP account growth
- Benchmark close trend from processed benchmark data
- YoY SIP growth chart

Slicers:

- Month
- Benchmark/index
- Category

## Cross-Filtering Requirements

- Every page must include at least two slicers.
- Scheme selections should filter NAV, performance, and portfolio views.
- Date selections should filter NAV, AUM, SIP, and benchmark views.
- Investor demographic slicers should not be applied to aggregate industry AUM visuals.
