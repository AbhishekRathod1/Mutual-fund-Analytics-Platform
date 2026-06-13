# Mutual Fund Analytics Platform

Individual capstone project for Bluestock Fintech Pvt. Ltd. covering mutual fund data engineering, ETL, analytics, benchmarking, and dashboard reporting.

## Scope

The platform ingests public mutual fund and market data, processes it with Python and Pandas, loads it into a normalized star-schema database, and supports executive BI dashboards for performance, risk, investor behavior, and benchmark tracking.

Target effort: 7 working days, 50-55 hours.

Domain: Mutual Funds and Fintech.

Data scale:

- 40 mutual fund schemes
- 10 flat-file datasets
- 87,000+ combined rows
- 4.5 years of historical NAV records
- 5,000 simulated investor profiles across 12 Indian states

## Objectives

1. Build an automated Python ETL pipeline from AMFI and related public data.
2. Design and load a 5-table normalized SQL star schema.
3. Produce an exploratory data analysis notebook with visualizations.
4. Calculate scheme-level performance and risk metrics.
5. Build an interactive Power BI or Tableau dashboard.
6. Analyze investor transaction behavior by geography and demographics.
7. Compare fund returns against benchmarks using alpha and tracking error.
8. Deliver a final PDF report and presentation slides.

## Evaluation

The grading rubric is tracked in `docs/evaluation_rubric.md`. Highest-weight items are the dashboard at 20%, followed by the ETL pipeline, EDA notebook, performance metrics, and final report/slides at 15% each.

## Data Inventory

Expected raw files live under `data/raw/`.

| File | Approx rows | Purpose |
| --- | ---: | --- |
| `01_fund_master.csv` | 40 | Scheme metadata, AMFI codes, fund house, category, expense ratio, risk grade, manager |
| `02_nav_history.csv` | 46,000 | Daily NAV from January 2022 to May 2026 |
| `03_aum_by_fund_house.csv` | 90 | Quarterly AMC AUM in Rs. crore from 2022 to 2025 |
| `04_monthly_sip_inflows.csv` | 48 | Monthly SIP inflows, active accounts, registrations, cumulative AUM |
| `05_category_inflows.csv` | 144 | Net inflows by asset class for FY 2024-25 |
| `06_industry_folio_count.csv` | 21 | Total, equity, debt, and hybrid folio milestones |
| `07_scheme_performance.csv` | 40 | Risk and performance indicators |
| `08_investor_transactions.csv` | 32,000 | SIP, lumpsum, and redemption transaction logs |
| `09_portfolio_holdings.csv` | 320 | Top equity holdings and sectors as of December 2025 |
| `10_benchmark_indices.csv` | 8,000 | Nifty 50, Nifty 100, Nifty Midcap 150, BSE SmallCap, CRISIL Liquid, CRISIL Gilt |

## Public Sources

- AMFI India: daily and monthly NAV, AUM, folio, SIP, and monthly notes.
- mfapi.in: historical NAV JSON by scheme code, for example `https://api.mfapi.in/mf/{code}`.
- mfdata.in: NAV and expense-ratio references.
- NSE India: index closing data.
- BSE India: BSE SmallCap data.

## Pipeline Layers

1. Data extraction: AMFI Daily NAV text dumps, historical portals, mfapi.in REST API, AMFI monthly notes, and NSE/BSE CSV bhavcopies.
2. Processing and transformation: Pandas-based cleaning, holiday forward-fill, derived returns and CAGR, AMC name normalization, AMFI code validation, and demographic enrichment.
3. Loading: SQLite for the capstone build, with a PostgreSQL-compatible star-schema path for production use. Clean CSV backups are written for dashboard ingestion.
4. Analytics: Jupyter EDA, risk metrics, rolling 3-month alpha, tracking error, cohort tenure, and T30/B30 geographic contribution analysis.
5. Visualization: 4-page Power BI or Tableau workbook covering Fund Overview, Performance, Investor Segments, and Industry Trends.

## Project Layout

```text
bluestock_mf_capstone/
|-- data/
|   |-- raw/                 # Original downloaded files and JSON API responses
|   `-- processed/           # Cleaned, merged CSV outputs
|-- db/
|   `-- bluestock_mf.db      # Local SQLite database file
|-- notebooks/
|   |-- 01_data_ingestion.ipynb
|   |-- 02_data_cleaning.ipynb
|   |-- 03_eda_analysis.ipynb
|   |-- 04_performance_analytics.ipynb
|   `-- 05_advanced_analytics.ipynb
|-- scripts/
|   |-- etl_pipeline.py      # Master pipeline orchestration execution file
|   |-- compute_metrics.py   # Code containing risk/return formulas
|   |-- live_nav_fetch.py    # Request handler for mfapi.in
|   `-- recommender.py       # Rule-based fund engine script
|-- sql/
|   |-- schema.sql           # Database schema DDL definitions
|   `-- queries.sql          # 10 verification analytical queries
|-- dashboard/
|   |-- index.html            # Static interactive dashboard
|   |-- dashboard_blueprint.md
|   `-- bluestock_mf.pbix    # Optional Power BI file
|-- reports/
|   |-- Final_Report.pdf
|   `-- Presentation.pptx
`-- README.md               # Project root setup documentation
```

## Environment

- Python 3.10+
- Pandas 2.0+, NumPy 1.24+
- Matplotlib 3.7+, Seaborn 0.12+, Plotly 5.x
- SQLite3, SQLAlchemy 2.0+
- SciPy 1.10+
- Jupyter Lab 4.x
- Requests 2.30+
- ReportLab 4.x or Microsoft Word for final documentation
- Power BI Desktop or Tableau Desktop 2024.x
- Git and GitHub

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_pipeline.py --raw-dir data/raw --db-path db/bluestock_mf.db
python scripts/etl_pipeline.py --raw-dir data/raw --db-path db/bluestock_mf.db
python scripts/data_ingestion.py --raw-dir data/raw
python scripts/validate_datasets.py --raw-dir data/raw
python scripts/live_nav_fetch.py --out-dir data/raw/mfapi
python scripts/compute_metrics.py --mode performance --nav data/processed/nav_history.csv
python scripts/compute_metrics.py --mode risk --nav data/processed/nav_history.csv --portfolio data/processed/portfolio_holdings.csv
python -m src.analytics.performance_metrics --nav data/processed/nav_history.csv
python -m src.analytics.risk_metrics --nav data/processed/nav_history.csv --portfolio data/processed/portfolio_holdings.csv
python scripts/recommender.py --risk-tier moderate
python scripts/generate_charts.py --processed-dir data/processed --out-dir reports/figures
python scripts/generate_final_artifacts.py --db-path db/bluestock_mf.db --reports-dir reports
python scripts/generate_dashboard_html.py --db-path db/bluestock_mf.db --processed-dir data/processed --figures-dir reports/figures --out-dir dashboard
python scripts/build_platform.py --raw-dir data/raw --db-path db/bluestock_mf.db --processed-dir data/processed --reports-dir reports --dashboard-dir dashboard
start dashboard\index.html
```

## Educational Disclaimer

This project is for educational analytics only. It does not provide financial advice. Mutual fund investments are subject to market risks.
