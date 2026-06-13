PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS fact_sip_industry;
DROP TABLE IF EXISTS fact_aum;
DROP TABLE IF EXISTS fact_portfolio;
DROP TABLE IF EXISTS fact_performance;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS fact_nav;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_fund;

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_fund (
    amfi_code TEXT PRIMARY KEY,
    scheme_name TEXT NOT NULL,
    fund_house TEXT NOT NULL,
    category TEXT NOT NULL,
    sub_category TEXT,
    plan TEXT,
    launch_date DATE,
    benchmark TEXT,
    expense_ratio REAL,
    exit_load_pct REAL,
    risk_category TEXT,
    fund_manager TEXT,
    sebi_category_code TEXT
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id INTEGER PRIMARY KEY,
    date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    is_weekday INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_nav (
    amfi_code TEXT NOT NULL,
    date_id INTEGER NOT NULL,
    nav REAL NOT NULL,
    daily_return_pct REAL,
    PRIMARY KEY (amfi_code, date_id),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code),
    FOREIGN KEY (date_id) REFERENCES dim_date (date_id)
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    tx_id INTEGER PRIMARY KEY,
    investor_id TEXT NOT NULL,
    amfi_code TEXT NOT NULL,
    date_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    transaction_type TEXT NOT NULL,
    state TEXT,
    city TEXT,
    city_tier TEXT,
    age_group TEXT,
    gender TEXT,
    annual_income_lakh REAL,
    payment_mode TEXT,
    kyc_status TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code),
    FOREIGN KEY (date_id) REFERENCES dim_date (date_id)
);

CREATE TABLE IF NOT EXISTS fact_performance (
    amfi_code TEXT PRIMARY KEY,
    as_of_date DATE,
    return_1yr REAL,
    return_3yr REAL,
    return_5yr REAL,
    benchmark_3yr REAL,
    sharpe REAL,
    sortino REAL,
    alpha REAL,
    beta REAL,
    std_dev_ann REAL,
    max_dd REAL,
    morningstar_rating INTEGER,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_portfolio (
    portfolio_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT NOT NULL,
    stock_symbol TEXT NOT NULL,
    weight_pct REAL NOT NULL,
    sector TEXT,
    date DATE NOT NULL,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house TEXT NOT NULL,
    date DATE NOT NULL,
    aum_crore REAL NOT NULL,
    num_schemes INTEGER
);

CREATE TABLE IF NOT EXISTS fact_sip_industry (
    sip_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month DATE NOT NULL UNIQUE,
    sip_inflow_crore REAL NOT NULL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh REAL,
    sip_aum_lakh_crore REAL,
    yoy_growth_pct REAL
);

CREATE INDEX IF NOT EXISTS idx_fact_nav_date
ON fact_nav (date_id);

CREATE INDEX IF NOT EXISTS idx_fact_transactions_fund_date
ON fact_transactions (amfi_code, date_id);

CREATE INDEX IF NOT EXISTS idx_fact_transactions_investor
ON fact_transactions (investor_id);

CREATE INDEX IF NOT EXISTS idx_fact_portfolio_fund_date
ON fact_portfolio (amfi_code, date);

CREATE INDEX IF NOT EXISTS idx_fact_aum_house_date
ON fact_aum (fund_house, date);
