
PRAGMA foreign_keys = ON;

-- 1. FUND DIMENSION
CREATE TABLE IF NOT EXISTS dim_fund (
    fund_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT UNIQUE NOT NULL,
    scheme_name TEXT,
    fund_house TEXT,
    category TEXT,
    sub_category TEXT,
    plan TEXT,
    risk_category TEXT,
    expense_ratio_pct REAL
);

-- 2. DATE DIMENSION
CREATE TABLE IF NOT EXISTS dim_date (
    date_key TEXT PRIMARY KEY,
    year INTEGER,
    month INTEGER,
    day INTEGER,
    quarter INTEGER
);

-- 3. NAV FACT TABLE
CREATE TABLE IF NOT EXISTS fact_nav (
    nav_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT,
    date_key TEXT,
    nav REAL,
    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

-- 4. TRANSACTION FACT TABLE
CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT,
    date_key TEXT,
    transaction_type TEXT,
    amount REAL,
    state TEXT,
    kyc_status TEXT,
    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

-- 5. PERFORMANCE FACT TABLE
CREATE TABLE IF NOT EXISTS fact_performance (
    performance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT,
    date_key TEXT,
    return_value REAL,
    expense_ratio_pct REAL,
    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

-- 6. AUM FACT TABLE
CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house TEXT,
    date_key TEXT,
    aum REAL,
    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);
