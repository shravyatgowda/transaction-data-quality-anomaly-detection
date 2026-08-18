-- ============================================================
-- validation_checks.sql
-- Exception-based control testing for transaction data quality.
--
-- Purpose: Run against the `transactions` table to flag records
-- that fail expected business rules. Each query represents a
-- distinct control test, similar to audit sampling / exception
-- reporting used in data quality and compliance reviews.
--
-- Assumes a table `transactions` loaded from data/transactions.csv
-- with schema:
--   transaction_id, customer_id, product_id, category,
--   quantity, unit_price, transaction_amount, transaction_date, region
-- ============================================================

-- ------------------------------------------------------------
-- CHECK 1: Duplicate transaction IDs
-- Business rule: transaction_id should be unique.
-- ------------------------------------------------------------
SELECT
    transaction_id,
    COUNT(*) AS occurrence_count
FROM transactions
GROUP BY transaction_id
HAVING COUNT(*) > 1;

-- ------------------------------------------------------------
-- CHECK 2: Negative quantities
-- Business rule: quantity must be a positive integer.
-- ------------------------------------------------------------
SELECT *
FROM transactions
WHERE quantity <= 0;

-- ------------------------------------------------------------
-- CHECK 3: Price outliers (exception-based statistical test)
-- Business rule: unit_price should fall within 3 standard
-- deviations of the category mean. Flags likely fat-finger
-- entries or fraud-pattern pricing.
-- ------------------------------------------------------------
WITH category_stats AS (
    SELECT
        category,
        AVG(unit_price) AS avg_price,
        STDEV(unit_price) AS stddev_price   -- use STDDEV() on Postgres/MySQL
    FROM transactions
    WHERE unit_price > 0
    GROUP BY category
)
SELECT
    t.transaction_id,
    t.category,
    t.unit_price,
    c.avg_price,
    c.stddev_price,
    (t.unit_price - c.avg_price) / NULLIF(c.stddev_price, 0) AS z_score
FROM transactions t
JOIN category_stats c ON t.category = c.category
WHERE ABS((t.unit_price - c.avg_price) / NULLIF(c.stddev_price, 0)) > 3;

-- ------------------------------------------------------------
-- CHECK 4: Zero-amount transactions
-- Business rule: transaction_amount should never be zero for a
-- completed sale. Flags broken records or failed calculations.
-- ------------------------------------------------------------
SELECT *
FROM transactions
WHERE transaction_amount = 0;

-- ------------------------------------------------------------
-- CHECK 5: Missing / orphaned customer_id
-- Business rule: every transaction must be tied to a valid
-- customer record. Flags referential integrity failures.
-- ------------------------------------------------------------
SELECT *
FROM transactions
WHERE customer_id IS NULL OR TRIM(customer_id) = '';

-- ------------------------------------------------------------
-- CHECK 6: Transactions outside the valid business date window
-- Business rule: transaction_date must fall within the fiscal
-- year under review (2025-01-01 to 2025-12-31). Flags backdated
-- or future-dated entries.
-- ------------------------------------------------------------
SELECT *
FROM transactions
WHERE transaction_date < '2025-01-01'
   OR transaction_date > '2025-12-31';

-- ------------------------------------------------------------
-- CHECK 7: Invalid / non-standard region codes
-- Business rule: region must be one of the five approved values.
-- ------------------------------------------------------------
SELECT DISTINCT region
FROM transactions
WHERE region NOT IN ('North', 'South', 'East', 'West', 'Central');

-- ------------------------------------------------------------
-- SUMMARY: Exception count by check (control-testing dashboard feed)
-- Combines all checks into one exception summary, the kind of
-- output that would feed a Power BI / Tableau data-quality dashboard.
-- ------------------------------------------------------------
SELECT 'Duplicate transaction_id' AS check_name, COUNT(*) AS exception_count
FROM (
    SELECT transaction_id FROM transactions
    GROUP BY transaction_id HAVING COUNT(*) > 1
) x
UNION ALL
SELECT 'Negative quantity', COUNT(*) FROM transactions WHERE quantity <= 0
UNION ALL
SELECT 'Zero transaction amount', COUNT(*) FROM transactions WHERE transaction_amount = 0
UNION ALL
SELECT 'Missing customer_id', COUNT(*) FROM transactions WHERE customer_id IS NULL OR TRIM(customer_id) = ''
UNION ALL
SELECT 'Date outside fiscal window', COUNT(*) FROM transactions
    WHERE transaction_date < '2025-01-01' OR transaction_date > '2025-12-31'
UNION ALL
SELECT 'Invalid region code', COUNT(*) FROM transactions
    WHERE region NOT IN ('North', 'South', 'East', 'West', 'Central');
