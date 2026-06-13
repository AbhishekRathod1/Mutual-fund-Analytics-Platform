from __future__ import annotations

from pathlib import Path

import pandas as pd


DATASET_FILES = {
    "fund_master": "01_fund_master.csv",
    "nav_history": "02_nav_history.csv",
    "aum_by_fund_house": "03_aum_by_fund_house.csv",
    "monthly_sip_inflows": "04_monthly_sip_inflows.csv",
    "category_inflows": "05_category_inflows.csv",
    "industry_folio_count": "06_industry_folio_count.csv",
    "scheme_performance": "07_scheme_performance.csv",
    "investor_transactions": "08_investor_transactions.csv",
    "portfolio_holdings": "09_portfolio_holdings.csv",
    "benchmark_indices": "10_benchmark_indices.csv",
}


def read_raw_csvs(raw_dir: Path) -> dict[str, pd.DataFrame]:
    datasets: dict[str, pd.DataFrame] = {}

    for dataset_name, filename in DATASET_FILES.items():
        path = raw_dir / filename
        if path.exists():
            datasets[dataset_name] = pd.read_csv(path)
        else:
            datasets[dataset_name] = pd.DataFrame()

    return datasets


def missing_raw_files(raw_dir: Path) -> list[Path]:
    return [
        raw_dir / filename
        for filename in DATASET_FILES.values()
        if not (raw_dir / filename).exists()
    ]
