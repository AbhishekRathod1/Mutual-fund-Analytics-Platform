from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

import pandas as pd


def read_sql(db_path: Path, query: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as connection:
        return pd.read_sql_query(query, connection)


def records(frame: pd.DataFrame) -> list[dict[str, object]]:
    clean = frame.copy()
    for column in clean.columns:
        if pd.api.types.is_datetime64_any_dtype(clean[column]):
            clean[column] = clean[column].dt.strftime("%Y-%m-%d")
    return clean.where(pd.notna(clean), None).to_dict(orient="records")


def build_payload(db_path: Path, processed_dir: Path) -> dict[str, object]:
    counts = read_sql(
        db_path,
        """
        SELECT 'Funds' AS label, COUNT(1) AS value FROM dim_fund
        UNION ALL SELECT 'NAV Rows', COUNT(1) FROM fact_nav
        UNION ALL SELECT 'Transactions', COUNT(1) FROM fact_transactions
        UNION ALL SELECT 'Portfolio Rows', COUNT(1) FROM fact_portfolio
        """,
    )
    latest_aum = read_sql(
        db_path,
        """
        SELECT fund_house, aum_crore
        FROM fact_aum
        WHERE date = (SELECT MAX(date) FROM fact_aum)
        ORDER BY aum_crore DESC
        LIMIT 10
        """,
    )
    performance = read_sql(
        db_path,
        """
        SELECT f.amfi_code, f.scheme_name, f.fund_house, f.category, f.expense_ratio,
               p.return_1yr, p.return_3yr, p.return_5yr, p.alpha, p.beta, p.sharpe,
               p.sortino, p.max_dd, p.morningstar_rating
        FROM fact_performance p
        JOIN dim_fund f ON f.amfi_code = p.amfi_code
        ORDER BY p.sharpe DESC
        """,
    )
    transactions = read_sql(
        db_path,
        """
        SELECT state, city_tier, transaction_type, age_group, gender,
               COUNT(1) AS transactions, SUM(amount) AS amount
        FROM fact_transactions
        GROUP BY state, city_tier, transaction_type, age_group, gender
        """,
    )
    sip = read_sql(
        db_path,
        """
        SELECT month, sip_inflow_crore, active_sip_accounts_crore, yoy_growth_pct
        FROM fact_sip_industry
        ORDER BY month
        """,
    )
    risk = pd.read_csv(processed_dir / "risk" / "var_cvar_report.csv")
    hhi = pd.read_csv(processed_dir / "risk" / "sector_hhi.csv")

    return {
        "counts": records(counts),
        "latestAum": records(latest_aum),
        "performance": records(performance),
        "transactions": records(transactions),
        "sip": records(sip),
        "risk": records(risk),
        "hhi": records(hhi),
    }


def html_template(payload: dict[str, object]) -> str:
    payload_json = json.dumps(payload)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Bluestock Mutual Fund Analytics</title>
  <style>
    :root {{
      --bg: #f6f8fb;
      --panel: #ffffff;
      --ink: #162033;
      --muted: #68758a;
      --line: #d9e0ea;
      --blue: #1254d1;
      --green: #0f8b62;
      --red: #bc3b3b;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: Segoe UI, Arial, sans-serif; color: var(--ink); background: var(--bg); }}
    header {{ padding: 20px 28px; background: #0d1f3f; color: white; }}
    header h1 {{ margin: 0 0 4px; font-size: 24px; letter-spacing: 0; }}
    header p {{ margin: 0; color: #c8d5ee; }}
    nav {{ display: flex; gap: 8px; padding: 12px 28px; background: white; border-bottom: 1px solid var(--line); position: sticky; top: 0; z-index: 5; }}
    nav button {{ border: 1px solid var(--line); background: white; color: var(--ink); padding: 8px 12px; border-radius: 6px; cursor: pointer; }}
    nav button.active {{ background: var(--blue); color: white; border-color: var(--blue); }}
    main {{ padding: 20px 28px 40px; }}
    section.page {{ display: none; }}
    section.page.active {{ display: block; }}
    .grid {{ display: grid; gap: 14px; }}
    .cards {{ grid-template-columns: repeat(4, minmax(140px, 1fr)); }}
    .two {{ grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); }}
    .three {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
    .panel {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 14px; overflow: hidden; }}
    .card strong {{ display: block; font-size: 26px; margin-top: 4px; }}
    .muted {{ color: var(--muted); font-size: 13px; }}
    .filters {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }}
    label {{ font-size: 12px; color: var(--muted); display: grid; gap: 4px; }}
    select {{ min-width: 150px; padding: 8px; border: 1px solid var(--line); border-radius: 6px; background: white; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ padding: 8px; border-bottom: 1px solid var(--line); text-align: left; }}
    th {{ background: #f0f3f8; font-weight: 600; }}
    .bar {{ height: 22px; background: #e9eef7; border-radius: 4px; position: relative; overflow: hidden; }}
    .bar span {{ display: block; height: 100%; background: var(--blue); }}
    .bar.green span {{ background: var(--green); }}
    .bar.red span {{ background: var(--red); }}
    .chart-row {{ display: grid; grid-template-columns: 170px 1fr 90px; gap: 10px; align-items: center; margin: 8px 0; }}
    img.figure {{ width: 100%; border: 1px solid var(--line); border-radius: 6px; background: white; }}
    footer {{ padding: 18px 28px; color: var(--muted); font-size: 12px; border-top: 1px solid var(--line); background: white; }}
    @media (max-width: 900px) {{
      .cards, .two, .three {{ grid-template-columns: 1fr; }}
      nav {{ overflow-x: auto; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Bluestock Mutual Fund Analytics Platform</h1>
    <p>ETL, SQLite analytics, fund performance, investor behavior, and risk monitoring</p>
  </header>
  <nav>
    <button class="active" data-page="overview">Industry Overview</button>
    <button data-page="performance">Fund Performance</button>
    <button data-page="investors">Investor Analytics</button>
    <button data-page="risk">Risk & Trends</button>
  </nav>
  <main>
    <section id="overview" class="page active">
      <div class="grid cards" id="cards"></div>
      <div class="grid two" style="margin-top:14px">
        <div class="panel"><h2>Top AMC AUM</h2><div id="aumBars"></div></div>
        <div class="panel"><h2>SIP Trend</h2><div id="sipBars"></div></div>
      </div>
      <div class="grid two" style="margin-top:14px">
        <img class="figure" src="figures/02_top_amc_aum.png" alt="Top AMC AUM">
        <img class="figure" src="figures/03_sip_inflow_trend.png" alt="SIP Trend">
      </div>
    </section>

    <section id="performance" class="page">
      <div class="panel">
        <div class="filters">
          <label>Fund House<select id="fundHouseFilter"></select></label>
          <label>Category<select id="categoryFilter"></select></label>
        </div>
        <h2>Performance Ranking</h2>
        <div id="performanceTable"></div>
      </div>
      <div class="grid three" style="margin-top:14px">
        <img class="figure" src="figures/09_risk_return_scatter.png" alt="Risk return scatter">
        <img class="figure" src="figures/14_top_sharpe_funds.png" alt="Top Sharpe funds">
        <img class="figure" src="figures/15_max_drawdown_watchlist.png" alt="Max drawdown">
      </div>
    </section>

    <section id="investors" class="page">
      <div class="panel">
        <div class="filters">
          <label>State<select id="stateFilter"></select></label>
          <label>City Tier<select id="tierFilter"></select></label>
          <label>Transaction Type<select id="txTypeFilter"></select></label>
        </div>
        <h2>Investor Segment Summary</h2>
        <div id="investorTable"></div>
      </div>
      <div class="grid three" style="margin-top:14px">
        <img class="figure" src="figures/06_state_transaction_amount.png" alt="State transaction amount">
        <img class="figure" src="figures/07_t30_b30_split.png" alt="T30 B30 split">
        <img class="figure" src="figures/13_transaction_type_split.png" alt="Transaction type split">
      </div>
    </section>

    <section id="risk" class="page">
      <div class="grid two">
        <div class="panel"><h2>VaR / CVaR</h2><div id="riskTable"></div></div>
        <div class="panel"><h2>Sector HHI</h2><div id="hhiTable"></div></div>
      </div>
      <div class="grid three" style="margin-top:14px">
        <img class="figure" src="figures/11_benchmark_chart.png" alt="Benchmark chart">
        <img class="figure" src="figures/12_rolling_sharpe_chart.png" alt="Rolling Sharpe">
        <img class="figure" src="figures/16_var_cvar_comparison.png" alt="VaR CVaR">
      </div>
    </section>
  </main>
  <footer>Educational analytics only. Mutual fund investments are subject to market risks.</footer>
  <script>
    const DATA = {payload_json};
    const fmt = new Intl.NumberFormat('en-IN');
    const pct = v => v == null ? '' : Number(v).toFixed(2);
    const money = v => v == null ? '' : fmt.format(Math.round(Number(v)));

    document.querySelectorAll('nav button').forEach(btn => btn.addEventListener('click', () => {{
      document.querySelectorAll('nav button').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(btn.dataset.page).classList.add('active');
    }}));

    function options(select, rows, key) {{
      const values = [...new Set(rows.map(r => r[key]).filter(Boolean))].sort();
      select.innerHTML = '<option value="">All</option>' + values.map(v => `<option>${{v}}</option>`).join('');
    }}

    function table(rows, columns) {{
      return `<table><thead><tr>${{columns.map(c => `<th>${{c.label}}</th>`).join('')}}</tr></thead><tbody>` +
        rows.map(r => `<tr>${{columns.map(c => `<td>${{c.format ? c.format(r[c.key]) : (r[c.key] ?? '')}}</td>`).join('')}}</tr>`).join('') +
        '</tbody></table>';
    }}

    function bars(rows, label, value, color='') {{
      const max = Math.max(...rows.map(r => Number(r[value]) || 0));
      return rows.map(r => `<div class="chart-row"><div>${{r[label]}}</div><div class="bar ${{color}}"><span style="width:${{(Number(r[value]) || 0) / max * 100}}%"></span></div><div>${{money(r[value])}}</div></div>`).join('');
    }}

    function renderCards() {{
      const fixed = [
        {{label:'Industry AUM', value:'Rs. 81L Cr'}},
        {{label:'Monthly SIP', value:'Rs. 31,002 Cr'}},
        {{label:'Industry Folios', value:'26.12 Cr'}},
        {{label:'Schemes', value:'1,908'}}
      ];
      const dbCards = DATA.counts.map(r => ({{label:r.label, value:fmt.format(r.value)}}));
      document.getElementById('cards').innerHTML = [...fixed, ...dbCards].slice(0, 8)
        .map(r => `<div class="panel card"><span class="muted">${{r.label}}</span><strong>${{r.value}}</strong></div>`).join('');
      document.getElementById('aumBars').innerHTML = bars(DATA.latestAum, 'fund_house', 'aum_crore');
      document.getElementById('sipBars').innerHTML = bars(DATA.sip.slice(-12), 'month', 'sip_inflow_crore', 'green');
    }}

    function renderPerformance() {{
      const house = document.getElementById('fundHouseFilter').value;
      const category = document.getElementById('categoryFilter').value;
      let rows = DATA.performance.filter(r => (!house || r.fund_house === house) && (!category || r.category === category)).slice(0, 25);
      document.getElementById('performanceTable').innerHTML = table(rows, [
        {{key:'scheme_name', label:'Scheme'}}, {{key:'fund_house', label:'Fund House'}}, {{key:'category', label:'Category'}},
        {{key:'return_3yr', label:'3Y Return', format:pct}}, {{key:'sharpe', label:'Sharpe', format:pct}},
        {{key:'alpha', label:'Alpha', format:pct}}, {{key:'max_dd', label:'Max DD', format:pct}}
      ]);
    }}

    function renderInvestors() {{
      const state = document.getElementById('stateFilter').value;
      const tier = document.getElementById('tierFilter').value;
      const txType = document.getElementById('txTypeFilter').value;
      let rows = DATA.transactions.filter(r => (!state || r.state === state) && (!tier || r.city_tier === tier) && (!txType || r.transaction_type === txType));
      rows = rows.sort((a,b) => Number(b.amount) - Number(a.amount)).slice(0, 30);
      document.getElementById('investorTable').innerHTML = table(rows, [
        {{key:'state', label:'State'}}, {{key:'city_tier', label:'Tier'}}, {{key:'transaction_type', label:'Type'}},
        {{key:'age_group', label:'Age'}}, {{key:'gender', label:'Gender'}}, {{key:'transactions', label:'Tx', format:money}},
        {{key:'amount', label:'Amount', format:money}}
      ]);
    }}

    function renderRisk() {{
      document.getElementById('riskTable').innerHTML = table(DATA.risk.slice(0, 15), [
        {{key:'amfi_code', label:'AMFI'}}, {{key:'var_95', label:'VaR 95', format:pct}}, {{key:'cvar_95', label:'CVaR 95', format:pct}}
      ]);
      document.getElementById('hhiTable').innerHTML = table(DATA.hhi.sort((a,b) => Number(b.sector_hhi) - Number(a.sector_hhi)).slice(0, 15), [
        {{key:'amfi_code', label:'AMFI'}}, {{key:'date', label:'Date'}}, {{key:'sector_hhi', label:'HHI', format:pct}}
      ]);
    }}

    options(document.getElementById('fundHouseFilter'), DATA.performance, 'fund_house');
    options(document.getElementById('categoryFilter'), DATA.performance, 'category');
    options(document.getElementById('stateFilter'), DATA.transactions, 'state');
    options(document.getElementById('tierFilter'), DATA.transactions, 'city_tier');
    options(document.getElementById('txTypeFilter'), DATA.transactions, 'transaction_type');
    ['fundHouseFilter','categoryFilter'].forEach(id => document.getElementById(id).addEventListener('change', renderPerformance));
    ['stateFilter','tierFilter','txTypeFilter'].forEach(id => document.getElementById(id).addEventListener('change', renderInvestors));
    renderCards(); renderPerformance(); renderInvestors(); renderRisk();
  </script>
</body>
</html>"""


def copy_figures(figures_dir: Path, dashboard_dir: Path) -> None:
    target = dashboard_dir / "figures"
    target.mkdir(parents=True, exist_ok=True)
    for figure in figures_dir.glob("*.png"):
        (target / figure.name).write_bytes(figure.read_bytes())


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a static interactive HTML dashboard.")
    parser.add_argument("--db-path", default="db/bluestock_mf.db")
    parser.add_argument("--processed-dir", default="data/processed")
    parser.add_argument("--figures-dir", default="reports/figures")
    parser.add_argument("--out-dir", default="dashboard")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = build_payload(Path(args.db_path), Path(args.processed_dir))
    (out_dir / "index.html").write_text(html_template(payload), encoding="utf-8")
    copy_figures(Path(args.figures_dir), out_dir)
    print(f"Wrote {out_dir / 'index.html'}")


if __name__ == "__main__":
    main()
