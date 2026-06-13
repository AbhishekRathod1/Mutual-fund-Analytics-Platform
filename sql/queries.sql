-- 1. Top fund houses by latest AUM.
SELECT fund_house, date, aum_crore
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC
LIMIT 10;

-- 2. Monthly average NAV by category.
SELECT f.category, d.year, d.month, AVG(n.nav) AS avg_nav
FROM fact_nav n
JOIN dim_fund f ON f.amfi_code = n.amfi_code
JOIN dim_date d ON d.date_id = n.date_id
GROUP BY f.category, d.year, d.month
ORDER BY d.year, d.month, f.category;

-- 3. One-year return ranking from performance table.
SELECT f.scheme_name, f.fund_house, p.return_1yr
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.return_1yr DESC
LIMIT 10;

-- 4. Funds with expense ratio below 1 percent.
SELECT scheme_name, fund_house, category, expense_ratio
FROM dim_fund
WHERE expense_ratio < 1
ORDER BY expense_ratio;

-- 5. Transaction value by transaction type.
SELECT transaction_type, COUNT(*) AS tx_count, SUM(amount) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount DESC;

-- 6. Top investors by total transaction value.
SELECT investor_id, SUM(amount) AS total_amount
FROM fact_transactions
GROUP BY investor_id
ORDER BY total_amount DESC
LIMIT 20;

-- 7. NAV observation counts by scheme.
SELECT f.scheme_name, COUNT(*) AS nav_days
FROM fact_nav n
JOIN dim_fund f ON f.amfi_code = n.amfi_code
GROUP BY f.scheme_name
ORDER BY nav_days DESC;

-- 8. YoY AUM growth by fund house.
SELECT
    current.fund_house,
    current.date,
    current.aum_crore,
    previous.aum_crore AS previous_year_aum_crore,
    (current.aum_crore - previous.aum_crore) / NULLIF(previous.aum_crore, 0) AS yoy_growth
FROM fact_aum current
JOIN fact_aum previous
  ON previous.fund_house = current.fund_house
 AND previous.date = DATE(current.date, '-1 year')
ORDER BY yoy_growth DESC;

-- 9. Monthly SIP industry trend.
SELECT month, sip_inflow_crore, active_sip_accounts_crore
FROM fact_sip_industry
ORDER BY month;

-- 10. Maximum drawdown watchlist.
SELECT f.scheme_name, f.fund_house, p.max_dd, p.alpha, p.sharpe
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.max_dd ASC
LIMIT 10;
