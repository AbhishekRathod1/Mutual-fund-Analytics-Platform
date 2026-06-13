from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


TRADING_DAYS = 252
RISK_FREE_RATE = 0.065


def annualised_return(daily_returns: pd.Series) -> float:
    returns = daily_returns.dropna()
    n = len(returns)
    if n == 0:
        return np.nan
    return float(np.prod(1 + returns) ** (TRADING_DAYS / n) - 1)


def cagr(nav_start: float, nav_end: float, years: float) -> float:
    if nav_start <= 0 or nav_end <= 0 or years <= 0:
        return np.nan
    return float((nav_end / nav_start) ** (1 / years) - 1)


def sharpe_ratio(daily_returns: pd.Series, risk_free_rate: float = RISK_FREE_RATE) -> float:
    annual_return = annualised_return(daily_returns)
    annual_volatility = daily_returns.dropna().std(ddof=1) * np.sqrt(TRADING_DAYS)
    if annual_volatility == 0 or pd.isna(annual_volatility):
        return np.nan
    return float((annual_return - risk_free_rate) / annual_volatility)


def sortino_ratio(daily_returns: pd.Series, risk_free_rate: float = RISK_FREE_RATE) -> float:
    returns = daily_returns.dropna()
    downside = returns[returns < 0]
    downside_deviation = downside.std(ddof=1) * np.sqrt(TRADING_DAYS)
    if downside_deviation == 0 or pd.isna(downside_deviation):
        return np.nan
    return float((annualised_return(returns) - risk_free_rate) / downside_deviation)


def alpha_beta(fund_returns: pd.Series, benchmark_returns: pd.Series) -> tuple[float, float]:
    aligned = pd.concat([fund_returns, benchmark_returns], axis=1).dropna()
    if len(aligned) < 2:
        return np.nan, np.nan
    y = aligned.iloc[:, 0].to_numpy()
    x = aligned.iloc[:, 1].to_numpy()
    beta, intercept = np.polyfit(x, y, 1)
    return float(intercept * TRADING_DAYS), float(beta)


def max_drawdown(nav: pd.Series) -> float:
    values = nav.dropna()
    if values.empty:
        return np.nan
    running_max = values.cummax()
    drawdown = values / running_max - 1
    return float(drawdown.min())


def _rank_score(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    return series.rank(ascending=not higher_is_better, pct=True)


def build_scorecard(metrics: pd.DataFrame) -> pd.DataFrame:
    frame = metrics.copy()
    frame["rank_3yr_return"] = _rank_score(frame["return_3yr"], True)
    frame["rank_sharpe"] = _rank_score(frame["sharpe"], True)
    frame["rank_alpha"] = _rank_score(frame["alpha"], True)
    frame["rank_expense_inverse"] = _rank_score(frame["expense_ratio"], False)
    frame["rank_max_dd_inverse"] = _rank_score(frame["max_dd"], True)
    frame["score"] = (
        0.30 * frame["rank_3yr_return"]
        + 0.25 * frame["rank_sharpe"]
        + 0.20 * frame["rank_alpha"]
        + 0.15 * frame["rank_expense_inverse"]
        + 0.10 * frame["rank_max_dd_inverse"]
    )
    return frame.sort_values("score", ascending=False)


def compute_from_nav(nav_history: pd.DataFrame, benchmark_returns: pd.DataFrame | None = None) -> pd.DataFrame:
    frame = nav_history.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["nav"] = pd.to_numeric(frame["nav"], errors="coerce")
    frame = frame.sort_values(["amfi_code", "date"])
    if "daily_return_pct" not in frame.columns:
        frame["daily_return_pct"] = frame.groupby("amfi_code")["nav"].pct_change()

    rows = []
    for amfi_code, group in frame.groupby("amfi_code"):
        returns = group["daily_return_pct"]
        row = {
            "amfi_code": amfi_code,
            "as_of_date": group["date"].max().date(),
            "annualised_return": annualised_return(returns),
            "sharpe": sharpe_ratio(returns),
            "sortino": sortino_ratio(returns),
            "max_dd": max_drawdown(group["nav"]),
        }
        for years in (1, 3, 5):
            cutoff = group["date"].max() - pd.DateOffset(years=years)
            period = group[group["date"] >= cutoff]
            row[f"return_{years}yr"] = cagr(
                float(period["nav"].iloc[0]),
                float(period["nav"].iloc[-1]),
                years,
            ) if len(period) > 1 else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute Day 4 fund performance analytics.")
    parser.add_argument("--nav", default="data/processed/nav_history.csv", help="Clean NAV CSV path.")
    parser.add_argument("--out-dir", default="data/processed/performance", help="Output directory.")
    args = parser.parse_args()

    nav_path = Path(args.nav)
    out_dir = Path(args.out_dir)

    if not nav_path.exists():
        print(f"Missing NAV file: {nav_path}")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    metrics = compute_from_nav(pd.read_csv(nav_path))
    metrics.to_csv(out_dir / "returns_computed.csv", index=False)
    metrics[["amfi_code", "return_1yr", "return_3yr", "return_5yr"]].to_csv(
        out_dir / "cagr_report.csv", index=False
    )
    metrics[["amfi_code", "sharpe"]].to_csv(out_dir / "sharpe_values.csv", index=False)
    metrics[["amfi_code", "sortino"]].to_csv(out_dir / "sortino_values.csv", index=False)
    metrics[["amfi_code", "max_dd"]].to_csv(out_dir / "max_drawdown.csv", index=False)
    print(f"Performance analytics written to {out_dir}")


if __name__ == "__main__":
    main()
