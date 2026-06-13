from __future__ import annotations

import argparse
from pathlib import Path

from src.etl.config import default_paths
from src.etl.extract import missing_raw_files, read_raw_csvs
from src.etl.load import initialize_database, load_staging_tables, write_csv_backups
from src.etl.transform import transform_datasets, validate_amfi_codes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the mutual fund analytics ETL pipeline.")
    parser.add_argument("--raw-dir", default="data/raw", help="Directory containing the 10 raw CSV files.")
    parser.add_argument("--processed-dir", default="data/processed", help="Directory for cleaned CSV backups.")
    parser.add_argument("--db-path", default="db/bluestock_mf.db", help="SQLite database path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    paths = default_paths(
        raw_dir=args.raw_dir,
        processed_dir=args.processed_dir,
        db_path=args.db_path,
    )

    missing_files = missing_raw_files(paths.raw_dir)
    if missing_files:
        print("Missing raw files:")
        for path in missing_files:
            print(f" - {path}")
        print("Pipeline stopped before loading. Add the required raw files and rerun.")
        return

    raw_datasets = read_raw_csvs(paths.raw_dir)
    transformed = transform_datasets(raw_datasets)
    invalid_codes = validate_amfi_codes(transformed)

    if invalid_codes:
        print("Invalid AMFI codes found:")
        for dataset_name, codes in invalid_codes.items():
            print(f" - {dataset_name}: {', '.join(codes[:10])}")

    initialize_database(Path(paths.db_path))
    load_staging_tables(transformed, Path(paths.db_path))
    write_csv_backups(transformed, Path(paths.processed_dir))
    print(f"Pipeline completed. Database: {paths.db_path}")


if __name__ == "__main__":
    main()
