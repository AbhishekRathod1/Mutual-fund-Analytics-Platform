from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


RISK_CATEGORY_MAP = {
    "conservative": ["Debt", "Liquid", "Gilt"],
    "moderate": ["Hybrid", "Large Cap", "Index"],
    "aggressive": ["Equity", "Mid Cap", "Small Cap", "Sectoral"],
}


def recommend(scorecard: pd.DataFrame, risk_tier: str, limit: int) -> pd.DataFrame:
    categories = RISK_CATEGORY_MAP.get(risk_tier.lower())
    frame = scorecard.copy()
    if categories and "category" in frame.columns:
        pattern = "|".join(categories)
        frame = frame[frame["category"].str.contains(pattern, case=False, na=False)]
    sort_column = "score" if "score" in frame.columns else "sharpe"
    return frame.sort_values(sort_column, ascending=False).head(limit)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rule-based mutual fund recommendation helper.")
    parser.add_argument("--scorecard", default="data/processed/performance/fund_scorecard.csv")
    parser.add_argument("--risk-tier", choices=sorted(RISK_CATEGORY_MAP), default="moderate")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    scorecard_path = Path(args.scorecard)
    if not scorecard_path.exists():
        print(f"Missing scorecard file: {scorecard_path}")
        return

    recommendations = recommend(pd.read_csv(scorecard_path), args.risk_tier, args.limit)
    print(recommendations.to_string(index=False))


if __name__ == "__main__":
    main()
