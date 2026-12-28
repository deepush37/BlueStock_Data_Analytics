
-- ==========================================
-- DAY 2: ANALYTICAL SQL QUERIES
-- ==========================================

-- 1. TOP 5 FUNDS BY AUM
SELECT
    fund_house,
    SUM(aum) AS total_aum
FROM fact_aum
GROUP BY fund_house
ORDER BY total_aum DESC
LIMIT 5;


-- 2. AVERAGE NAV PER MONTH
SELECT
    d.year,
    d.month,
    AVG(n.nav) AS average_nav
FROM fact_nav n
JOIN dim_date d
    ON n.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;


-- 3. SIP YEAR-OVER-YEAR GROWTH
WITH yearly_sip AS (
    SELECT
        d.year,
        SUM(t.amount) AS total_sip
    FROM fact_transactions t
    JOIN dim_date d
        ON t.date_key = d.date_key
    WHERE UPPER(t.transaction_type) = 'SIP'
    GROUP BY d.year
)
SELECT
    year,
    total_sip,
    LAG(total_sip) OVER (ORDER BY year) AS previous_year,
    ROUND(
        100.0 * (total_sip - LAG(total_sip)
        OVER (ORDER BY year))
        / NULLIF(LAG(total_sip)
        OVER (ORDER BY year), 0),
        2
    ) AS yoy_growth_percentage
FROM yearly_sip;


-- 4. TRANSACTIONS BY STATE
SELECT
    state,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC;


-- 5. FUNDS WITH EXPENSE RATIO BELOW 1%
SELECT
    scheme_name,
    fund_house,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;


-- 6. TOP 10 FUNDS BY ONE-YEAR RETURN
SELECT
    f.scheme_name,
    p.return_value
FROM fact_performance p
JOIN dim_fund f
    ON p.amfi_code = f.amfi_code
ORDER BY p.return_value DESC
LIMIT 10;


-- 7. TRANSACTIONS BY TYPE
SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY transaction_count DESC;


-- 8. FUND HOUSES WITH MOST SCHEMES
SELECT
    fund_house,
    COUNT(*) AS total_schemes
FROM dim_fund
GROUP BY fund_house
ORDER BY total_schemes DESC;


-- 9. AVERAGE EXPENSE RATIO BY CATEGORY
SELECT
    category,
    ROUND(AVG(expense_ratio_pct), 2)
        AS average_expense_ratio
FROM dim_fund
GROUP BY category;


-- 10. MONTHLY AUM
SELECT
    d.year,
    d.month,
    SUM(a.aum) AS total_aum
FROM fact_aum a
JOIN dim_date d
    ON a.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;
