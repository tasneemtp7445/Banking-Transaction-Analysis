-- ============================================================================
-- Project 2: Banking Transaction Analysis (BFSI Domain)
-- Step 2B: Core & Analytical SQL Queries
-- Sign Convention:
--   Positive (+) amount = Money flowing IN (Deposits, Incoming Transfers)
--   Negative (-) amount = Money flowing OUT (Withdrawals, Outgoing Transfers, Bills, POS)
-- ============================================================================

USE retail_banking_db;

-- 1. Total Transaction Volume (Completed Transactions)
SELECT COUNT(*) AS total_transactions
FROM transactions
WHERE status = 'Completed';

-- 2. Total Gross Transaction Value & Net Cash Flow
SELECT 
    ROUND(SUM(ABS(amount)), 2) AS gross_transaction_value_inr,
    ROUND(SUM(amount), 2) AS net_cash_flow_inr
FROM transactions
WHERE status = 'Completed';

-- 3. Transactions by Type (Respecting Sign Convention)
SELECT 
    transaction_type,
    COUNT(*) AS transaction_count,
    ROUND(SUM(ABS(amount)), 2) AS gross_amount_inr,
    ROUND(SUM(amount), 2) AS net_amount_inr,
    ROUND(AVG(ABS(amount)), 2) AS avg_transaction_size_inr
FROM transactions
WHERE status = 'Completed'
GROUP BY transaction_type
ORDER BY gross_amount_inr DESC;

-- 4. Monthly Transaction Trends (2025)
SELECT
    YEAR(transaction_date) AS transaction_year,
    MONTH(transaction_date) AS transaction_month,
    DATE_FORMAT(transaction_date, '%Y-%m') AS year_month_label,
    COUNT(*) AS transaction_count,
    ROUND(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END), 2) AS total_inflows_inr,
    ROUND(SUM(CASE WHEN amount < 0 THEN ABS(amount) ELSE 0 END), 2) AS total_outflows_inr,
    ROUND(SUM(amount), 2) AS net_cash_flow_inr
FROM transactions
WHERE status = 'Completed'
GROUP BY YEAR(transaction_date), MONTH(transaction_date), DATE_FORMAT(transaction_date, '%Y-%m')
ORDER BY transaction_year, transaction_month;

-- 5. Top 10 Customers by Gross Transaction Activity (Joined with Customer Profile)
SELECT 
    c.customer_id,
    c.full_name,
    c.city,
    c.account_type,
    c.customer_segment,
    COUNT(t.transaction_id) AS transaction_count,
    ROUND(SUM(ABS(t.amount)), 2) AS gross_activity_inr,
    ROUND(SUM(t.amount), 2) AS net_flow_inr
FROM customers c
JOIN transactions t ON c.customer_id = t.customer_id
WHERE t.status = 'Completed'
GROUP BY c.customer_id, c.full_name, c.city, c.account_type, c.customer_segment
ORDER BY gross_activity_inr DESC
LIMIT 10;

-- 6. Channel Utilization Breakdown
SELECT 
    channel,
    COUNT(*) AS transaction_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM transactions WHERE status = 'Completed'), 2) AS share_pct,
    ROUND(SUM(ABS(amount)), 2) AS gross_volume_inr
FROM transactions
WHERE status = 'Completed'
GROUP BY channel
ORDER BY transaction_count DESC;

-- 7. Account Type & Segment Behavior Matrix
SELECT 
    c.account_type,
    c.customer_segment,
    COUNT(DISTINCT c.customer_id) AS active_customers,
    COUNT(t.transaction_id) AS total_txns,
    ROUND(COUNT(t.transaction_id) * 1.0 / COUNT(DISTINCT c.customer_id), 1) AS avg_txns_per_customer,
    ROUND(SUM(ABS(t.amount)), 2) AS gross_volume_inr
FROM customers c
JOIN transactions t ON c.customer_id = t.customer_id
WHERE t.status = 'Completed'
GROUP BY c.account_type, c.customer_segment
ORDER BY gross_volume_inr DESC;
