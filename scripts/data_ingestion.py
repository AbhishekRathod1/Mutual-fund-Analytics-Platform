from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.etl.extract import DATASET_FILES


def preview_csv(path: Path, rows: int) -> str:
    import pandas as pd

    frame = pd.read_csv(path)
    lines = [
        f"File: {path.name}",
        f"Rows: {len(frame):,}",
        f"Columns: {len(frame.columns):,}",
        "Column names: " + ", ".join(frame.columns),
        frame.head(rows).to_string(index=False),
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview capstone raw CSV files.")
    parser.add_argument("--raw-dir", default="data/raw", help="Directory containing raw CSV files.")
    parser.add_argument("--rows", type=int, default=5, help="Preview rows per file.")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    for filename in DATASET_FILES.values():
        path = raw_dir / filename
        if not path.exists():
            print(f"Missing: {path}")
            continue
        print(preview_csv(path, args.rows))
        print()


if __name__ == "__main__":
    main()
