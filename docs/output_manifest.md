# Output Manifest

Expected generated assets by lifecycle phase.

## Day 1

- 15 raw CSV data assets
- `data/raw/mfapi/*.json`
- `data/raw/mfapi/*.csv`
- `data/raw/mfapi/baseline_nav_history.csv`

## Day 2

- `data/processed/clean_nav.csv`
- `data/processed/clean_transactions.csv`
- `data/processed/clean_performance.csv`
- `db/bluestock_mf.db`
- SQL verification logs

## Day 3

- `notebooks/EDA_Findings.ipynb`
- 15+ exported chart images

## Day 4

- `notebooks/04_performance_analytics.ipynb`
- `data/processed/performance/returns_computed.csv`
- `data/processed/performance/cagr_report.csv`
- `data/processed/performance/sharpe_values.csv`
- `data/processed/performance/sortino_values.csv`
- `data/processed/performance/alpha_beta.csv`
- `data/processed/performance/max_drawdown.csv`
- `data/processed/performance/fund_scorecard.csv`
- `reports/benchmark_chart.png`

## Day 5

- `dashboard/index.html`
- `dashboard/bluestock_mf.pbix` (optional Power BI export)
- `reports/Dashboard.pdf`
- 4 high-resolution dashboard page captures
- `dashboard/dashboard_blueprint.md`
- `dashboard/figures/*.png`

## Day 6

- `data/processed/risk/var_cvar_report.csv`
- `reports/rolling_sharpe_chart.png`
- `data/processed/risk/cohort_analysis.csv`
- `data/processed/risk/sip_continuity.csv`
- `data/processed/risk/sector_hhi.csv`
- `notebooks/05_advanced_analytics.ipynb`

## Day 7

- `reports/Final_Report.pdf`
- `reports/Presentation.pptx`
- `docs/validation_checklist.md`
- Git release tag `v1.0`
- Live dashboard or cloud deployment link
