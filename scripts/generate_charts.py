from __future__ import annotations

import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(".matplotlib-cache").resolve()))

import matplotlib.pyplot as plt
import pandas as pd


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def save_current(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=160)
    plt.close()
    print(f"Wrote {path}")


def nav_paths(processed_dir: Path, out_dir: Path) -> None:
    nav = pd.read_csv(processed_dir / "nav_history.csv", parse_dates=["date"])
    funds = pd.read_csv(processed_dir / "fund_master.csv")
    top_codes = nav["amfi_code"].drop_duplicates().head(8)
    frame = nav[nav["amfi_code"].isin(top_codes)].merge(funds[["amfi_code", "scheme_name"]], on="amfi_code")

    plt.figure(figsize=(12, 6))
    for scheme, group in frame.groupby("scheme_name"):
        plt.plot(group["date"], group["nav"], linewidth=1.2, label=scheme[:32])
    plt.title("NAV Paths for Sample Funds")
    plt.xlabel("Date")
    plt.ylabel("NAV")
    plt.legend(fontsize=7, ncol=2)
    save_current(out_dir / "01_nav_paths.png")


def aum_bars(processed_dir: Path, out_dir: Path) -> None:
    aum = pd.read_csv(processed_dir / "aum_by_fund_house.csv", parse_dates=["date"])
    latest = aum[aum["date"].eq(aum["date"].max())].sort_values("aum_crore", ascending=False).head(10)
    plt.figure(figsize=(11, 6))
    plt.barh(latest["fund_house"], latest["aum_crore"])
    plt.gca().invert_yaxis()
    plt.title("Top AMC AUM")
    plt.xlabel("AUM, Rs. crore")
    save_current(out_dir / "02_top_amc_aum.png")


def sip_trend(processed_dir: Path, out_dir: Path) -> None:
    sip = pd.read_csv(processed_dir / "monthly_sip_inflows.csv")
    sip["month"] = pd.to_datetime(sip["month"], errors="coerce")
    plt.figure(figsize=(11, 5))
    plt.plot(sip["month"], sip["sip_inflow_crore"], marker="o", linewidth=1.8)
    plt.title("Monthly SIP Inflow Trend")
    plt.xlabel("Month")
    plt.ylabel("SIP inflow, Rs. crore")
    save_current(out_dir / "03_sip_inflow_trend.png")


def category_heatmap(processed_dir: Path, out_dir: Path) -> None:
    flows = pd.read_csv(processed_dir / "category_inflows.csv")
    flows["month"] = pd.to_datetime(flows["month"], errors="coerce").dt.strftime("%Y-%m")
    pivot = flows.pivot_table(index="category", columns="month", values="net_inflow_crore", aggfunc="sum")
    plt.figure(figsize=(12, 5))
    plt.imshow(pivot.fillna(0), aspect="auto", cmap="RdYlGn")
    plt.colorbar(label="Net inflow, Rs. crore")
    plt.yticks(range(len(pivot.index)), pivot.index)
    plt.xticks(range(len(pivot.columns)), pivot.columns, rotation=75, fontsize=7)
    plt.title("Category Net Inflow Heatmap")
    save_current(out_dir / "04_category_inflow_heatmap.png")


def investor_demographics(processed_dir: Path, out_dir: Path) -> None:
    tx = pd.read_csv(processed_dir / "investor_transactions.csv")
    age_counts = tx.groupby("age_group")["investor_id"].nunique().sort_index()
    plt.figure(figsize=(9, 5))
    plt.bar(age_counts.index, age_counts.values)
    plt.title("Investor Count by Age Group")
    plt.xlabel("Age group")
    plt.ylabel("Unique investors")
    save_current(out_dir / "05_age_distribution.png")

    state_amount = tx.groupby("state")["amount_inr"].sum().sort_values(ascending=False).head(12)
    plt.figure(figsize=(11, 5))
    plt.bar(state_amount.index, state_amount.values)
    plt.title("Transaction Amount by State")
    plt.xlabel("State")
    plt.ylabel("Amount, INR")
    plt.xticks(rotation=45, ha="right")
    save_current(out_dir / "06_state_transaction_amount.png")

    tier = tx.groupby("city_tier")["amount_inr"].sum()
    plt.figure(figsize=(6, 6))
    plt.pie(tier.values, labels=tier.index, autopct="%1.1f%%", startangle=90)
    plt.title("T30 vs B30 Transaction Split")
    save_current(out_dir / "07_t30_b30_split.png")

    tx_type = tx.groupby("transaction_type")["amount_inr"].sum().sort_values(ascending=False)
    plt.figure(figsize=(7, 7))
    plt.pie(tx_type.values, labels=tx_type.index, autopct="%1.1f%%", startangle=90)
    plt.title("Transaction Value Split by Type")
    save_current(out_dir / "13_transaction_type_split.png")


def folio_growth(processed_dir: Path, out_dir: Path) -> None:
    folio = pd.read_csv(processed_dir / "industry_folio_count.csv")
    folio["month"] = pd.to_datetime(folio["month"], errors="coerce")
    plt.figure(figsize=(11, 5))
    for column in ["total_folios_crore", "equity_folios_crore", "debt_folios_crore", "hybrid_folios_crore"]:
        if column in folio:
            plt.plot(folio["month"], folio[column], marker="o", label=column.replace("_", " "))
    plt.title("Industry Folio Growth")
    plt.xlabel("Month")
    plt.ylabel("Folios, crore")
    plt.legend(fontsize=8)
    save_current(out_dir / "08_folio_growth.png")


def performance_scatter(processed_dir: Path, out_dir: Path) -> None:
    perf = pd.read_csv(processed_dir / "scheme_performance.csv")
    plt.figure(figsize=(9, 6))
    sizes = perf.get("aum_crore", pd.Series([100] * len(perf))).fillna(100) / 20
    plt.scatter(perf["std_dev_ann_pct"], perf["return_3yr_pct"], s=sizes, alpha=0.55)
    plt.title("Risk-Return Scatter")
    plt.xlabel("Annualized standard deviation, %")
    plt.ylabel("3-year return, %")
    save_current(out_dir / "09_risk_return_scatter.png")


def sector_concentration(processed_dir: Path, out_dir: Path) -> None:
    holdings = pd.read_csv(processed_dir / "portfolio_holdings.csv")
    sector = holdings.groupby("sector")["weight_pct"].sum().sort_values(ascending=False).head(10)
    plt.figure(figsize=(7, 7))
    plt.pie(sector.values, labels=sector.index, autopct="%1.1f%%", startangle=90)
    plt.title("Top Sector Portfolio Weights")
    save_current(out_dir / "10_sector_concentration.png")


def benchmark_chart(processed_dir: Path, out_dir: Path) -> None:
    benchmark = pd.read_csv(processed_dir / "benchmark_indices.csv", parse_dates=["date"])
    plt.figure(figsize=(12, 6))
    for name, group in benchmark.groupby("index_name"):
        group = group.sort_values("date")
        normalized = group["close_value"] / group["close_value"].iloc[0] * 100
        plt.plot(group["date"], normalized, linewidth=1.2, label=name)
    plt.title("Benchmark Indices, Normalized to 100")
    plt.xlabel("Date")
    plt.ylabel("Indexed value")
    plt.legend(fontsize=8)
    save_current(out_dir / "11_benchmark_chart.png")


def rolling_sharpe_chart(processed_dir: Path, out_dir: Path) -> None:
    nav = pd.read_csv(processed_dir / "nav_history.csv", parse_dates=["date"])
    sample_code = nav["amfi_code"].iloc[0]
    frame = nav[nav["amfi_code"].eq(sample_code)].sort_values("date").copy()
    returns = frame["nav"].pct_change()
    rolling = returns.rolling(90).mean() / returns.rolling(90).std() * (252**0.5)
    plt.figure(figsize=(11, 5))
    plt.plot(frame["date"], rolling)
    plt.title(f"Rolling 90-Day Sharpe, AMFI {sample_code}")
    plt.xlabel("Date")
    plt.ylabel("Rolling Sharpe")
    save_current(out_dir / "12_rolling_sharpe_chart.png")


def metric_rankings(processed_dir: Path, out_dir: Path) -> None:
    performance_dir = processed_dir / "performance"
    risk_dir = processed_dir / "risk"

    sharpe = pd.read_csv(performance_dir / "sharpe_values.csv").sort_values("sharpe", ascending=False).head(10)
    plt.figure(figsize=(10, 5))
    plt.bar(sharpe["amfi_code"].astype(str), sharpe["sharpe"])
    plt.title("Top 10 Funds by Sharpe Ratio")
    plt.xlabel("AMFI code")
    plt.ylabel("Sharpe ratio")
    plt.xticks(rotation=45)
    save_current(out_dir / "14_top_sharpe_funds.png")

    drawdown = pd.read_csv(performance_dir / "max_drawdown.csv").sort_values("max_dd").head(10)
    plt.figure(figsize=(10, 5))
    plt.bar(drawdown["amfi_code"].astype(str), drawdown["max_dd"])
    plt.title("Maximum Drawdown Watchlist")
    plt.xlabel("AMFI code")
    plt.ylabel("Max drawdown")
    plt.xticks(rotation=45)
    save_current(out_dir / "15_max_drawdown_watchlist.png")

    var_cvar = pd.read_csv(risk_dir / "var_cvar_report.csv").head(12)
    x = range(len(var_cvar))
    plt.figure(figsize=(11, 5))
    plt.bar([i - 0.2 for i in x], var_cvar["var_95"], width=0.4, label="VaR 95")
    plt.bar([i + 0.2 for i in x], var_cvar["cvar_95"], width=0.4, label="CVaR 95")
    plt.title("VaR and CVaR Comparison")
    plt.xlabel("AMFI code")
    plt.ylabel("Return threshold")
    plt.xticks(list(x), var_cvar["amfi_code"].astype(str), rotation=45)
    plt.legend()
    save_current(out_dir / "16_var_cvar_comparison.png")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate EDA and analytics chart assets.")
    parser.add_argument("--processed-dir", default="data/processed")
    parser.add_argument("--out-dir", default="reports/figures")
    args = parser.parse_args()

    processed_dir = Path(args.processed_dir)
    out_dir = Path(args.out_dir)
    ensure_dir(out_dir)

    nav_paths(processed_dir, out_dir)
    aum_bars(processed_dir, out_dir)
    sip_trend(processed_dir, out_dir)
    category_heatmap(processed_dir, out_dir)
    investor_demographics(processed_dir, out_dir)
    folio_growth(processed_dir, out_dir)
    performance_scatter(processed_dir, out_dir)
    sector_concentration(processed_dir, out_dir)
    benchmark_chart(processed_dir, out_dir)
    rolling_sharpe_chart(processed_dir, out_dir)
    metric_rankings(processed_dir, out_dir)


if __name__ == "__main__":
    main()
