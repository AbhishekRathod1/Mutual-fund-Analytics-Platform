from __future__ import annotations

import argparse
import subprocess
import sys


def run(command: list[str]) -> None:
    print("Running:", " ".join(command), flush=True)
    subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild the full Bluestock mutual fund analytics platform.")
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--db-path", default="db/bluestock_mf.db")
    parser.add_argument("--processed-dir", default="data/processed")
    parser.add_argument("--reports-dir", default="reports")
    parser.add_argument("--dashboard-dir", default="dashboard")
    args = parser.parse_args()

    py = sys.executable
    run([py, "scripts/validate_datasets.py", "--raw-dir", args.raw_dir])
    run([py, "scripts/etl_pipeline.py", "--raw-dir", args.raw_dir, "--db-path", args.db_path])
    run([py, "scripts/compute_metrics.py", "--mode", "performance", "--nav", f"{args.processed_dir}/nav_history.csv"])
    run(
        [
            py,
            "scripts/compute_metrics.py",
            "--mode",
            "risk",
            "--nav",
            f"{args.processed_dir}/nav_history.csv",
            "--portfolio",
            f"{args.processed_dir}/portfolio_holdings.csv",
            "--transactions",
            f"{args.processed_dir}/investor_transactions.csv",
        ]
    )
    run([py, "scripts/generate_charts.py", "--processed-dir", args.processed_dir, "--out-dir", f"{args.reports_dir}/figures"])
    run([py, "scripts/generate_final_artifacts.py", "--db-path", args.db_path, "--reports-dir", args.reports_dir])
    run(
        [
            py,
            "scripts/generate_dashboard_html.py",
            "--db-path",
            args.db_path,
            "--processed-dir",
            args.processed_dir,
            "--figures-dir",
            f"{args.reports_dir}/figures",
            "--out-dir",
            args.dashboard_dir,
        ]
    )
    print("Full platform build complete.")


if __name__ == "__main__":
    main()
