# Final Validation Checklist

Use this checklist on Day 7 before tagging `v1.0`.

- Repository contains the expected directory structure.
- `requirements.txt` installs successfully in a clean Python 3.10+ environment.
- `python run_pipeline.py --raw-dir data/raw --db-path db/bluestock_mf.db` completes.
- All 10 raw CSV assets exist in `data/raw/`.
- `python scripts/validate_datasets.py --raw-dir data/raw` passes before ETL execution.
- Clean CSV exports exist in `data/processed/`.
- SQLite database contains `dim_fund`, `dim_date`, `fact_nav`, `fact_transactions`, `fact_performance`, `fact_portfolio`, `fact_aum`, and `fact_sip_industry`.
- Verification SQL queries run without errors.
- EDA notebook includes at least 15 publication-quality charts and 10 observations.
- Performance analytics outputs include returns, CAGR, Sharpe, Sortino, alpha-beta, drawdown, and scorecard files.
- Advanced analytics outputs include VaR/CVaR, rolling Sharpe, cohort, SIP continuity, and HHI files.
- Dashboard includes 4 pages: Industry Overview, Fund Performance, Investor Analytics, SIP & Market Trends.
- Every dashboard page includes at least two slicer filters.
- Static dashboard exists at `dashboard/index.html`.
- Dashboard blueprint exists at `dashboard/dashboard_blueprint.md` if the `.pbix` file is built manually in Power BI Desktop.
- NAV holiday and weekend gaps are handled with forward-fill logic.
- Annualization calculations use 252 active trading days.
- Fund-level data and aggregate industry metrics are shown on separate scales.
- Generated database and large binary outputs are covered by `.gitignore`.
- Final report is exported as `reports/Final_Report.pdf`.
- Presentation is exported as `reports/Presentation.pptx`.
- Educational disclaimer is present in report, README, and dashboard notes.
- Git tag `v1.0` is created after final review.
