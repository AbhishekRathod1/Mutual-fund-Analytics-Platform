# 7-Day Task Execution Lifecycle

This plan maps the capstone into daily execution blocks, estimated effort, and concrete deliverables.

## Day 1: Project Setup and Data Ingestion

Estimated effort: 6-8 hours.

| Task | Activity | Estimate |
| --- | --- | ---: |
| 1 | Create directory architecture: `data/raw/`, `data/processed/`, `notebooks/`, `sql/`, `dashboard/`, `reports/` using VS Code and Git | 30 min |
| 2 | Set up Python dependencies through `pip` | 20 min |
| 3 | Build Pandas-based `data_ingestion.py` to preview source data frames | 60 min |
| 4 | Build `live_nav_fetch.py` to fetch HDFC Top 100 JSON data | 45 min |
| 5 | Query mfapi.in for baseline files: SBI Bluechip (`119551`), ICICI Bluechip (`120503`), Nippon Large Cap (`118632`), Axis Bluechip (`119092`), Kotak Bluechip (`120841`) | 60 min |
| 6 | Evaluate fund master profiles | 30 min |
| 7 | Synchronize data quality across master entries and historical files | 20 min |
| 8 | Commit changes to the remote repository | As needed |

Deliverables:

- Repository engine
- Ingestion scripts
- Live NAV fetchers
- 15 raw CSV data assets

## Day 2: Data Cleaning and SQL Database Design

Estimated effort: 6-8 hours.

| Task | Activity | Estimate |
| --- | --- | ---: |
| 1 | Create `clean_nav.csv` with about 46,000 records, positive NAV filtering, holiday forward-fill, and timestamp parsing | 75 min |
| 2 | Standardize transactions into `clean_transactions.csv` | 60 min |
| 3 | Refine performance variables into `clean_performance.csv` | 30 min |
| 4 | Draft DDL definitions in `schema.sql` | 60 min |
| 5 | Load tables into `bluestock_mf.db` through SQLAlchemy or SQLite-compatible engines | 45 min |
| 6 | Run 10 verification analytics queries | 60 min |
| 7 | Structure schema guide in `data_dictionary.md` | 30 min |
| 8 | Push commits | As needed |

Deliverables:

- 10 clean CSV sets
- Master database file
- Schema definitions
- Query logs
- Data documentation

## Day 3: Exploratory Data Analysis

Estimated effort: 6-8 hours.

| Task | Activity | Estimate |
| --- | --- | ---: |
| 1 | Graph daily NAV paths across 40 funds from 2022 to 2026, highlighting correction and recovery cycles | 60 min |
| 2 | Create grouped AUM bar charts | 45 min |
| 3 | Build Plotly time-series lines showing the Rs. 31,002 crore SIP milestone | 30 min |
| 4 | Format Seaborn category-wise net inflow heatmap | 45 min |
| 5 | Build demographic age distributions and box plots | 45 min |
| 6 | Detail state-level concentrations and T30/B30 splits | 60 min |
| 7 | Build asset folio growth metrics from 13.26 crore to 26.12 crore | 30 min |
| 8 | Construct cross-fund performance correlation heatmaps | 45 min |
| 9 | Style portfolio sector concentration donut chart | 30 min |
| 10 | Add 10 structural observations inside `EDA_Findings.ipynb` | 30 min |

Deliverables:

- `03_eda_analysis.ipynb`
- 15+ publication-quality charts
- Exported image resources

## Day 4: Fund Performance Analytics

Estimated effort: 6-8 hours.

| Task | Activity | Estimate |
| --- | --- | ---: |
| 1 | Compute daily percentage shifts, annualised return over 252 sessions, and 1-year, 3-year, and 5-year CAGR; export `returns_computed.csv` and `cagr_report.csv` | 105 min |
| 2 | Compute Sharpe ratios using risk-free proxy `Rf = 6.5%` and annualised volatility via `sqrt(252)`; export `sharpe_values.csv` | 45 min |
| 3 | Compute Sortino ratios with downside-only standard deviation; export `sortino_values.csv` | 30 min |
| 4 | Run OLS-style index regressions against Nifty 100 to calculate annualised alpha and beta; export `alpha_beta.csv` | 60 min |
| 5 | Evaluate maximum drawdown using running peak boundaries; export `max_drawdown.csv` | 45 min |
| 6 | Build composite scorecard using return, Sharpe, alpha, inverse expense, and inverse drawdown ranks; export `fund_scorecard.csv` | 60 min |
| 7 | Map active fund tracks against Nifty benchmarks and relative tracking errors; export `benchmark_chart.png` | 45 min |

Core formulas:

```text
daily_return_t = NAV_t / NAV_(t-1) - 1
Annualised_Return = product(1 + daily_return) ^ (252 / n) - 1
CAGR = (NAV_end / NAV_start) ^ (1 / n) - 1
Sharpe = (R_p - R_f) / sigma_annualised
Sortino = (R_p - R_f) / sigma_downside
Alpha_annualised = intercept * 252
Beta = slope
Max_DD = min(NAV / running_max - 1)
Score = 0.30 * Rank_3yr_return + 0.25 * Rank_Sharpe + 0.20 * Rank_Alpha + 0.15 * Rank_Expense_Inverse + 0.10 * Rank_Max_DD_Inverse
```

Deliverables:

- `04_performance_analytics.ipynb`
- Scorecards
- Alpha-beta calculations
- Comparison charts

## Day 5: Business Intelligence Dashboard

Estimated effort: 6-8 hours.

| Task | Activity | Estimate |
| --- | --- | ---: |
| 1 | Load database dimensions into Power BI or Tableau | 45 min |
| 2 | Build Page 1, Industry Overview: Rs. 81L Cr AUM, Rs. 31K Cr SIP, 26.12 Cr folios, 1,908 schemes, historical volume charts, top 10 AMC bars | 75 min |
| 3 | Build Page 2, Fund Performance: risk-return scatter, AUM-sized bubbles, sortable ranking tables, cross-filtered benchmark histories | 75 min |
| 4 | Build Page 3, Investor Analytics: transaction volume by state, transaction type rings, age bracket distributions | 75 min |
| 5 | Build Page 4, SIP & Market Trends: dual-axis index charts, monthly inflow heatmaps, YoY active account growth | 60 min |
| 6 | Add interactive tooltips, custom Bluestock branding, and drill-through paths | 30 min |
| 7 | Export `Dashboard.pdf` and 4 high-resolution page captures | 20 min |

Deliverables:

- `dashboard/bluestock_mf.pbix`
- Dashboard PDF
- System screenshots

## Day 6: Advanced Analytics and Risk Metrics

Estimated effort: 6-8 hours.

| Task | Activity | Estimate |
| --- | --- | ---: |
| 1 | Compute Historical VaR at 95% confidence and CVaR below the VaR threshold; export `var_cvar_report.csv` | 60 min |
| 2 | Chart rolling 90-day Sharpe ratio; export `rolling_sharpe_chart.png` | 45 min |
| 3 | Complete investor cohort group analysis for 2024 and 2025 registration classes; export `cohort_analysis.csv` | 60 min |
| 4 | Flag transaction gaps wider than 35 days; export `sip_continuity.csv` | 45 min |
| 5 | Build rule-based `recommender.py` matching risk tiers against high Sharpe or scorecard funds | 45 min |
| 6 | Screen sector concentration risk through HHI; export `sector_hhi.csv` | 45 min |
| 7 | Synthesize 5 advanced risk observations inside `05_advanced_analytics.ipynb` | 30 min |

Core formulas:

```text
VaR_95 = 5th percentile of daily returns or tracking spreads
CVaR_95 = mean(return | return <= VaR_95)
Rolling_Sharpe_90 = (mu_rolling_90 / sigma_rolling_90) * sqrt(252)
HHI = sum(w_i^2)
```

Deliverables:

- Analytical notebooks
- Risk summary matrices
- Recommendation scripts

## Day 7: Final Reporting, Presentation, and Deployment

Estimated effort: 6-8 hours.

| Task | Activity | Estimate |
| --- | --- | ---: |
| 1 | Produce professional 15-20 page technical report compilation as `Final_Report.pdf` | 120 min |
| 2 | Build 12-slide executive presentation `Presentation.pptx` covering problems, infrastructure, architecture, EDA findings, scorecards, and deployment | 90 min |
| 3 | Standardize codebase layout with Python docstrings and root pipeline launcher `python run_pipeline.py` | 45 min |
| 4 | Write configuration and setup documentation in root `README.md` | 30 min |
| 5 | Push final commits and tag deployment release `v1.0` | 20 min |
| 6 | Publish interactive views to public cloud or BI sharing environment | 30 min |
| 7 | Process final validation checklist | 15 min |

Deliverables:

- `reports/Final_Report.pdf`
- `reports/Presentation.pptx`
- Documented codebase
- Deployment tag and live links
