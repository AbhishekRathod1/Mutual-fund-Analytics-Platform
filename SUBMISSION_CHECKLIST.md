# Bluestock Mutual Fund Capstone Submission Checklist

Final local audit status: full local platform ready. Power BI `.pbix` remains an optional manual export.

## Completed Deliverables

| Deliverable | Status | Path |
| --- | --- | --- |
| D1 ETL Pipeline Script | Complete | `scripts/etl_pipeline.py`, `run_pipeline.py`, `src/etl/` |
| D2 SQLite Database | Complete | `db/bluestock_mf.db` |
| D3 EDA Notebook Structure | Complete scaffold | `notebooks/03_eda_analysis.ipynb` |
| D4 Performance Metrics | Complete | `data/processed/performance/` |
| D5 Interactive Dashboard | Complete as static HTML; `.pbix` optional | `dashboard/index.html`, `dashboard/dashboard_blueprint.md` |
| D6 Advanced Analytics | Complete | `data/processed/risk/` |
| D7 Final Report and Slides | Complete | `reports/Final_Report.pdf`, `reports/Presentation.pptx` |

## Database Load Counts

| Table | Rows |
| --- | ---: |
| `dim_fund` | 40 |
| `dim_date` | 1,297 |
| `fact_nav` | 46,000 |
| `fact_transactions` | 32,778 |
| `fact_performance` | 40 |
| `fact_portfolio` | 322 |
| `fact_aum` | 90 |
| `fact_sip_industry` | 48 |

## Generated Analytics Outputs

Performance:

- `data/processed/performance/returns_computed.csv`
- `data/processed/performance/cagr_report.csv`
- `data/processed/performance/sharpe_values.csv`
- `data/processed/performance/sortino_values.csv`
- `data/processed/performance/max_drawdown.csv`

Risk:

- `data/processed/risk/var_cvar_report.csv`
- `data/processed/risk/sector_hhi.csv`
- `data/processed/risk/cohort_analysis.csv`
- `data/processed/risk/sip_continuity.csv`

Figures:

- `reports/figures/01_nav_paths.png`
- `reports/figures/02_top_amc_aum.png`
- `reports/figures/03_sip_inflow_trend.png`
- `reports/figures/04_category_inflow_heatmap.png`
- `reports/figures/05_age_distribution.png`
- `reports/figures/06_state_transaction_amount.png`
- `reports/figures/07_t30_b30_split.png`
- `reports/figures/08_folio_growth.png`
- `reports/figures/09_risk_return_scatter.png`
- `reports/figures/10_sector_concentration.png`
- `reports/figures/11_benchmark_chart.png`
- `reports/figures/12_rolling_sharpe_chart.png`
- `reports/figures/13_transaction_type_split.png`
- `reports/figures/14_top_sharpe_funds.png`
- `reports/figures/15_max_drawdown_watchlist.png`
- `reports/figures/16_var_cvar_comparison.png`

Dashboard:

- `dashboard/index.html`
- `dashboard/dashboard_blueprint.md`
- `dashboard/figures/*.png`

## Final Commands

```powershell
python scripts\validate_datasets.py --raw-dir data\raw
python scripts\etl_pipeline.py --raw-dir data\raw --db-path db\bluestock_mf.db
python scripts\compute_metrics.py --mode performance --nav data\processed\nav_history.csv
python scripts\compute_metrics.py --mode risk --nav data\processed\nav_history.csv --portfolio data\processed\portfolio_holdings.csv --transactions data\processed\investor_transactions.csv
python scripts\generate_charts.py --processed-dir data\processed --out-dir reports\figures
python scripts\generate_final_artifacts.py --db-path db\bluestock_mf.db --reports-dir reports
python scripts\generate_dashboard_html.py --db-path db\bluestock_mf.db --processed-dir data\processed --figures-dir reports\figures --out-dir dashboard
python scripts\build_platform.py --raw-dir data\raw --db-path db\bluestock_mf.db --processed-dir data\processed --reports-dir reports --dashboard-dir dashboard
```

## Manual Handoff

The local interactive dashboard is ready at `dashboard/index.html`.

Power BI Desktop is required only if a binary `.pbix` file is mandatory:

- Target file: `dashboard/bluestock_mf.pbix`
- Blueprint: `dashboard/dashboard_blueprint.md`
- Data source: `db/bluestock_mf.db`

Every dashboard page should include at least two slicers and preserve separate scales for fund-level and industry-level metrics.

## Final Notes

- The project uses relative paths.
- Annualization logic uses 252 trading days.
- Generated databases, reports, dashboard binaries, and processed data are covered by `.gitignore`.
- This project is educational only and is not financial advice.
