# Data Dictionary

This appendix defines the raw CSV field contracts and the loaded database tables. Raw source files are normalized to lowercase snake case before loading.

## Raw File Contracts

### `01_fund_master.csv`

| Field | Type | Definition |
| --- | --- | --- |
| `amfi_code` | TEXT | Unique AMFI scheme identifier and primary fund key. |
| `fund_house` | TEXT | AMC operator title. |
| `scheme_name` | TEXT | Official scheme title. |
| `category` | TEXT | Asset split such as Equity, Debt, or Hybrid. |
| `sub_category` | TEXT | Detailed division such as Large Cap, Mid Cap, Small Cap, or Liquid. |
| `plan` | TEXT | Regular or Direct plan status. |
| `launch_date` | DATE | Scheme launch date. |
| `benchmark` | TEXT | Assigned comparison index. |
| `expense_ratio_pct` | REAL | Standard operational fee cost percentage. |
| `exit_load_pct` | REAL | Early redemption penalty percentage. |
| `fund_manager` | TEXT | Lead fund manager name. |
| `risk_category` | TEXT | Regulatory risk profile. |
| `sebi_category_code` | TEXT | SEBI category code such as EC01, EC03, or DC01. |

Optional enrichment fields observed in the provided file: `min_lumpsum_amount`, `min_sip_amount`.

### `02_nav_history.csv`

| Field | Type | Definition |
| --- | --- | --- |
| `amfi_code` | TEXT | Foreign key linking NAV records to the fund master. |
| `date` | DATE | Financial trading day. |
| `nav` | REAL | Historical NAV price. |

### `04_monthly_sip_inflows.csv`

| Field | Type | Definition |
| --- | --- | --- |
| `month` | TEXT | Month in `YYYY-MM` format. |
| `sip_inflow_crore` | REAL | Aggregate monthly SIP inflows. |
| `active_sip_accounts_crore` | REAL | Active SIP mandates in crore. |
| `new_sip_accounts_lakh` | REAL | Incremental monthly registrations in lakh. |
| `sip_aum_lakh_crore` | REAL | Total SIP AUM in lakh crore. |
| `yoy_growth_pct` | REAL | Year-over-year growth percentage. |

### `07_scheme_performance.csv`

| Field | Type | Definition |
| --- | --- | --- |
| `return_1yr_pct` | REAL | 1-year absolute return. |
| `return_3yr_pct` | REAL | 3-year CAGR percentage. |
| `return_5yr_pct` | REAL | 5-year CAGR percentage. |
| `benchmark_3yr_pct` | REAL | Historical 3-year benchmark comparator. |
| `alpha` | REAL | Outperformance margin. |
| `beta` | REAL | Market sensitivity ratio. |
| `sharpe_ratio` | REAL | Risk-adjusted return scale. |
| `sortino_ratio` | REAL | Downside-risk-adjusted return scale. |
| `std_dev_ann_pct` | REAL | Annualized standard deviation. |
| `max_drawdown_pct` | REAL | Peak-to-trough downside movement. |
| `morningstar_rating` | INT | 1-5 star score based on Sharpe-style ranking. |

Optional enrichment fields observed in the provided file: `scheme_name`, `fund_house`, `category`, `plan`, `risk_grade`, `expense_ratio_pct`, `aum_crore`.

### `08_investor_transactions.csv`

| Field | Type | Definition |
| --- | --- | --- |
| `investor_id` | TEXT | Investor key ranging from `INV000001` through `INV005000`. |
| `transaction_date` | DATE | Transaction logging date. |
| `amfi_code` | TEXT | Target scheme allocation. |
| `transaction_type` | TEXT | SIP, Lumpsum, or Redemption. |
| `amount_inr` | INT | Raw capital amount in rupees. |
| `state` | TEXT | Investor state across the 12-state coverage set. |
| `city` | TEXT | Investor city. |
| `city_tier` | TEXT | AMFI market classification, T30 or B30. |
| `age_group` | TEXT | Age segment. |
| `gender` | TEXT | Demographic gender field. |
| `annual_income_lakh` | REAL | Annual income band or value in lakh. |
| `payment_mode` | TEXT | UPI, Net Banking, Mandate, or Cheque. |
| `kyc_status` | TEXT | Verification status, expected at about 92% Verified and 8% Pending. |

## Database Tables

`dim_fund` stores fund-level descriptive attributes from `01_fund_master.csv`.

`dim_date` stores calendar keys, year, month, quarter, and weekday flags.

`fact_nav` stores daily NAV and derived daily return percentages.

`fact_transactions` stores investor transaction events with demographic and payment attributes.

`fact_performance` stores return, benchmark, alpha, beta, Sharpe, Sortino, volatility, drawdown, and rating metrics.

`fact_portfolio` stores scheme-level stock holdings, stock name, sector, weight, market value, current price, and portfolio date. The raw `portfolio_date` field is loaded as `date`.

`fact_aum` stores fund-house AUM, reporting date, and scheme count.

`fact_sip_industry` stores monthly SIP inflow, active account, new account, SIP AUM, and YoY growth metrics.
