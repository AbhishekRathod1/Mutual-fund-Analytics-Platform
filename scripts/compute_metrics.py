from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.performance_metrics import main as performance_main
from src.analytics.risk_metrics import main as risk_main


def main() -> None:
    parser = argparse.ArgumentParser(description="Run performance or risk metric computations.")
    parser.add_argument("--mode", choices=["performance", "risk"], default="performance")
    args, remaining = parser.parse_known_args()

    sys.argv = [sys.argv[0], *remaining]
    if args.mode == "performance":
        performance_main()
    else:
        risk_main()


if __name__ == "__main__":
    main()
