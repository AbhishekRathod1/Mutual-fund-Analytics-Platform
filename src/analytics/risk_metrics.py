from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.analytics.performance_metrics import TRADING_DAYS


def historical_var(returns: pd.Series, confidence: float = 0.95) -> float:
    clean = returns.dropna()
    if clean.empty:
        return np.nan
    return float(clean.quantile(1 - confidence))


def conditional_var(returns: pd.Series, confidence: float = 0.95) -> float:
    clean = returns.dropna()
    if clean.empty:
        return np.nan
    threshold = historical_var(clean, confidence)
    return float(clean[clean <= threshold].mean())


def rolling_sharpe(returns: pd.Series, window: int = 90) -> pd.Series:
    rolling_mean = returns.rolling(window).mean()
    rolling_std = returns.rolling(window).std(ddof=1)
    return (rolling_mean / rolling_std) * np.sqrt(TRADING_DAYS)


def herfindahl_hirschman(weights: pd.Series) -> float:
    normalized = pd.to_numeric(weights, errors="coerce").dropna() / 100
    return float((normalized**2).sum())


def compute_var_cvar(nav_history: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for amfi_code, group in nav_history.groupby("amfi_code"):
        returns = group["daily_return_pct"] if "daily_return_pct" in group else group["nav"].pct_change()
        rows.append(
            {
                "amfi_code": amfi_code,
                "var_95": historical_var(returns, 0.95),
                "cvar_95": conditional_var(returns, 0.95),
            }
        )
    return pd.DataFrame(rows)


def compute_sector_hhi(portfolio: pd.DataFrame) -> pd.DataFrame:
    frame = portfolio.rename(columns={"portfolio_date": "date"}).copy()
    rows = []
    for (amfi_code, date), group in frame.groupby(["amfi_code", "date"]):
        rows.append(
            {
                "amfi_code": amfi_code,
                "date": date,
                "sector_hhi": herfindahl_hirschman(group["weight_pct"]),
            }
        )
    return pd.DataFrame(rows)


def compute_cohort_analysis(transactions: pd.DataFrame) -> pd.DataFrame:
    frame = transactions.copy()
    frame["transaction_date"] = pd.to_datetime(frame["transaction_date"], errors="coerce")
    frame["amount_inr"] = pd.to_numeric(frame["amount_inr"], errors="coerce")
    first_dates = frame.groupby("investor_id")["transaction_date"].min().rename("first_transaction_date")
    enriched = frame.join(first_dates, on="investor_id")
    enriched["cohort_year"] = enriched["first_transaction_date"].dt.year
    cohorts = enriched[enriched["cohort_year"].isin([2024, 2025])]
    if cohorts.empty:
        return pd.DataFrame(columns=["cohort_year", "investors", "transactions", "total_amount_inr", "avg_contribution_inr"])

    return (
        cohorts.groupby("cohort_year")
        .agg(
            investors=("investor_id", "nunique"),
            transactions=("investor_id", "size"),
            total_amount_inr=("amount_inr", "sum"),
            avg_contribution_inr=("amount_inr", "mean"),
        )
        .reset_index()
    )


def compute_sip_continuity(transactions: pd.DataFrame, max_gap_days: int = 35) -> pd.DataFrame:
    frame = transactions.copy()
    frame["transaction_date"] = pd.to_datetime(frame["transaction_date"], errors="coerce")
    frame = frame[frame["transaction_type"].str.lower().eq("sip")].sort_values(["investor_id", "transaction_date"])
    frame["previous_sip_date"] = frame.groupby("investor_id")["transaction_date"].shift(1)
    frame["gap_days"] = (frame["transaction_date"] - frame["previous_sip_date"]).dt.days
    at_risk = frame[frame["gap_days"] > max_gap_days].copy()
    if at_risk.empty:
        return pd.DataFrame(
            columns=["investor_id", "amfi_code", "previous_sip_date", "transaction_date", "gap_days", "state", "city_tier"]
        )
    return at_risk[
        ["investor_id", "amfi_code", "previous_sip_date", "transaction_date", "gap_days", "state", "city_tier"]
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute Day 6 advanced risk metrics.")
    parser.add_argument("--nav", default="data/processed/nav_history.csv", help="Clean NAV CSV path.")
    parser.add_argument("--portfolio", default="data/processed/portfolio_holdings.csv", help="Portfolio CSV path.")
    parser.add_argument("--transactions", default="data/processed/investor_transactions.csv", help="Transactions CSV path.")
    parser.add_argument("--out-dir", default="data/processed/risk", help="Output directory.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)

    nav_path = Path(args.nav)
    portfolio_path = Path(args.portfolio)
    transactions_path = Path(args.transactions)
    if nav_path.exists() or portfolio_path.exists() or transactions_path.exists():
        out_dir.mkdir(parents=True, exist_ok=True)

    if nav_path.exists():
        nav = pd.read_csv(nav_path)
        compute_var_cvar(nav).to_csv(out_dir / "var_cvar_report.csv", index=False)
        print(f"Wrote {out_dir / 'var_cvar_report.csv'}")
    else:
        print(f"Missing NAV file: {nav_path}")

    if portfolio_path.exists():
        portfolio = pd.read_csv(portfolio_path)
        compute_sector_hhi(portfolio).to_csv(out_dir / "sector_hhi.csv", index=False)
        print(f"Wrote {out_dir / 'sector_hhi.csv'}")
    else:
        print(f"Missing portfolio file: {portfolio_path}")

    if transactions_path.exists():
        transactions = pd.read_csv(transactions_path)
        compute_cohort_analysis(transactions).to_csv(out_dir / "cohort_analysis.csv", index=False)
        print(f"Wrote {out_dir / 'cohort_analysis.csv'}")
        compute_sip_continuity(transactions).to_csv(out_dir / "sip_continuity.csv", index=False)
        print(f"Wrote {out_dir / 'sip_continuity.csv'}")
    else:
        print(f"Missing transactions file: {transactions_path}")


if __name__ == "__main__":
    main()
