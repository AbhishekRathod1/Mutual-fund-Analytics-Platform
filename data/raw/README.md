# Raw Data Drop Zone

Place the 10 capstone CSV files here using the exact filenames below:

1. `01_fund_master.csv`
2. `02_nav_history.csv`
3. `03_aum_by_fund_house.csv`
4. `04_monthly_sip_inflows.csv`
5. `05_category_inflows.csv`
6. `06_industry_folio_count.csv`
7. `07_scheme_performance.csv`
8. `08_investor_transactions.csv`
9. `09_portfolio_holdings.csv`
10. `10_benchmark_indices.csv`

Before running the ETL pipeline, validate the raw files:

```powershell
python scripts/validate_datasets.py --raw-dir data/raw
```
