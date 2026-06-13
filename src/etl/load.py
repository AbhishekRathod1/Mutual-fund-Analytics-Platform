from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


TABLE_MAP = {
    "fund_master": "dim_fund",
    "nav_history": "fact_nav",
    "aum_by_fund_house": "fact_aum",
    "monthly_sip_inflows": "fact_sip_industry",
    "category_inflows": "stg_category_inflows",
    "industry_folio_count": "stg_industry_folio_count",
    "scheme_performance": "fact_performance",
    "investor_transactions": "fact_transactions",
    "portfolio_holdings": "fact_portfolio",
    "benchmark_indices": "stg_benchmark_indices",
    "dim_date": "dim_date",
}

COLUMN_RENAMES = {
    "fund_master": {
        "asset_category": "category",
        "expense_ratio_pct": "expense_ratio",
        "expense_ratio_pct_pct": "expense_ratio",
        "risk_grade": "risk_category",
    },
    "nav_history": {
        "date": "date_id",
        "nav_date": "date_id",
        "daily_return": "daily_return_pct",
    },
    "investor_transactions": {
        "transaction_date": "date_id",
        "date": "date_id",
        "transaction_amount": "amount",
        "amount_inr": "amount",
    },
    "scheme_performance": {
        "sharpe_ratio": "sharpe",
        "sortino_ratio": "sortino",
        "max_drawdown": "max_dd",
        "max_drawdown_pct": "max_dd",
        "return_1yr_pct": "return_1yr",
        "return_3yr_pct": "return_3yr",
        "return_5yr_pct": "return_5yr",
        "benchmark_3yr_pct": "benchmark_3yr",
        "std_dev_ann_pct": "std_dev_ann",
    },
    "aum_by_fund_house": {
        "quarter_end_date": "date",
        "aum_rs_crore": "aum_crore",
    },
    "monthly_sip_inflows": {
        "sip_inflows_rs_crore": "sip_inflow_crore",
        "active_accounts_crore": "active_sip_accounts_crore",
        "sip_accounts_crore": "active_sip_accounts_crore",
    },
    "portfolio_holdings": {
        "portfolio_date": "date",
    },
}


def initialize_database(db_path: Path, schema_path: Path = Path("sql/schema.sql")) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        connection.executescript(schema_path.read_text(encoding="utf-8"))


def _table_columns(connection: sqlite3.Connection, table_name: str) -> list[str]:
    rows = connection.execute(f"PRAGMA table_info({table_name})").fetchall()
    return [row[1] for row in rows]


def _to_date_id(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce").dt.strftime("%Y%m%d").astype("Int64")


def _align_frame(dataset_name: str, frame: pd.DataFrame, table_columns: list[str]) -> pd.DataFrame:
    aligned = frame.rename(columns=COLUMN_RENAMES.get(dataset_name, {})).copy()

    if dataset_name != "dim_date" and "date_id" in aligned.columns:
        aligned["date_id"] = _to_date_id(aligned["date_id"])

    if dataset_name == "dim_date" and "date" in aligned.columns:
        aligned["date"] = pd.to_datetime(aligned["date"], errors="coerce").dt.date

    insert_columns = [column for column in table_columns if column in aligned.columns]
    return aligned[insert_columns]


def load_staging_tables(datasets: dict[str, pd.DataFrame], db_path: Path) -> None:
    with sqlite3.connect(db_path) as connection:
        for dataset_name, frame in datasets.items():
            table_name = TABLE_MAP.get(dataset_name)
            if table_name and not frame.empty:
                table_columns = _table_columns(connection, table_name)
                aligned = _align_frame(dataset_name, frame, table_columns)
                if not aligned.empty:
                    aligned.to_sql(table_name, connection, if_exists="append", index=False)


def write_csv_backups(datasets: dict[str, pd.DataFrame], processed_dir: Path) -> None:
    processed_dir.mkdir(parents=True, exist_ok=True)
    for dataset_name, frame in datasets.items():
        if not frame.empty:
            frame.to_csv(processed_dir / f"{dataset_name}.csv", index=False)
