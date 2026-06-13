from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


EXPECTED_COLUMNS = {
    "01_fund_master.csv": {
        "amfi_code",
        "fund_house",
        "scheme_name",
        "category",
        "sub_category",
        "plan",
        "launch_date",
        "benchmark",
        "expense_ratio_pct",
        "exit_load_pct",
        "fund_manager",
        "risk_category",
        "sebi_category_code",
    },
    "02_nav_history.csv": {"amfi_code", "date", "nav"},
    "04_monthly_sip_inflows.csv": {
        "month",
        "sip_inflow_crore",
        "active_sip_accounts_crore",
        "new_sip_accounts_lakh",
        "sip_aum_lakh_crore",
        "yoy_growth_pct",
    },
    "07_scheme_performance.csv": {
        "amfi_code",
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "morningstar_rating",
    },
    "08_investor_transactions.csv": {
        "investor_id",
        "transaction_date",
        "amfi_code",
        "transaction_type",
        "amount_inr",
        "state",
        "city",
        "city_tier",
        "age_group",
        "gender",
        "annual_income_lakh",
        "payment_mode",
        "kyc_status",
    },
}

OPTIONAL_COLUMNS = {
    "01_fund_master.csv": {
        "expense_ratio_pct_pct",
        "min_lumpsum_amount",
        "min_sip_amount",
    },
    "07_scheme_performance.csv": {
        "aum_crore",
        "category",
        "expense_ratio_pct",
        "fund_house",
        "plan",
        "risk_grade",
        "scheme_name",
    },
}

EXPECTED_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def normalize_column(column: str) -> str:
    return column.strip().lower()


def validate_file(path: Path, expected_columns: set[str], optional_columns: set[str]) -> tuple[list[str], list[str]]:
    frame = pd.read_csv(path, nrows=5)
    observed = {normalize_column(column) for column in frame.columns}
    missing = sorted(expected_columns - observed)
    extra = sorted(observed - expected_columns - optional_columns)

    errors: list[str] = []
    notes: list[str] = []
    if missing:
        errors.append(f"missing columns: {', '.join(missing)}")
    if extra:
        notes.append(f"extra columns: {', '.join(extra)}")
    return errors, notes


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate raw mutual fund dataset contracts.")
    parser.add_argument("--raw-dir", default="data/raw", help="Directory containing raw CSV files.")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    issues = 0

    for filename in EXPECTED_FILES:
        path = raw_dir / filename
        if not path.exists():
            print(f"MISSING {filename}")
            issues += 1
            continue

        expected_columns = EXPECTED_COLUMNS.get(filename)
        if not expected_columns:
            print(f"OK {filename} (file present; no strict column contract yet)")
            continue

        errors, notes = validate_file(path, expected_columns, OPTIONAL_COLUMNS.get(filename, set()))
        if errors:
            print(f"CHECK {filename}: {'; '.join(errors)}")
            issues += 1
        elif notes:
            print(f"OK {filename} ({'; '.join(notes)})")
        else:
            print(f"OK {filename}")

    if issues:
        print(f"Validation completed with {issues} issue(s).")
    else:
        print("Validation passed for all expected raw datasets.")


if __name__ == "__main__":
    main()
