-- ============================================================================
-- Standalone Practice / Sample Module: `sales` Table (MySQL 8.0+ Workbench)
-- Project: End-to-End Steel Company Business & Financial Performance Analytics
-- ============================================================================
-- IMPORTANT SAFETY & DATA NOTICE:
--   1. NON-DESTRUCTIVE: This script NEVER drops, alters, truncates, or modifies
--      any of the 18 existing tables in `steel_company_analytics`.
--   2. SAMPLE DATA ONLY: Every row inserted below is FICTIONAL sample data
--      created strictly for SQL testing, learning, and practice. It is kept
--      completely separate from the core company analytics tables.
--   3. MYSQL WORKBENCH READY: Uses standard MySQL 8.0+ syntax (`utf8mb4`,
--      `InnoDB`, `DECIMAL`, `GENERATED ALWAYS AS ... STORED`, and `CHECK`
--      constraints).
-- ============================================================================

-- Step 1: Select your existing database (creates it safely only if missing)
CREATE DATABASE IF NOT EXISTS steel_company_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE steel_company_analytics;

-- ============================================================================
-- Step 2: Create the standalone `sales` table with data validation rules
-- ============================================================================
-- Note: `CREATE TABLE IF NOT EXISTS` ensures existing data is never overwritten.
--       `total_amount` is a STORED GENERATED COLUMN so MySQL automatically
--       calculates `ROUND(quantity * unit_price, 2)` on every INSERT/UPDATE.
-- ============================================================================
CREATE TABLE IF NOT EXISTS sales (
    sale_id       INT UNSIGNED   NOT NULL AUTO_INCREMENT,
    product_name  VARCHAR(120)   NOT NULL,
    department    VARCHAR(80)    NOT NULL,
    quantity      INT UNSIGNED   NOT NULL,
    unit_price    DECIMAL(12, 2) NOT NULL,
    total_amount  DECIMAL(14, 2) GENERATED ALWAYS AS (ROUND(quantity * unit_price, 2)) STORED,
    sale_date     DATE           NOT NULL,

    PRIMARY KEY (sale_id),

    -- Validation constraints (enforced automatically in MySQL 8.0.16+)
    CONSTRAINT chk_sales_product_nonempty
        CHECK (CHAR_LENGTH(TRIM(product_name)) > 0),
    CONSTRAINT chk_sales_department_nonempty
        CHECK (CHAR_LENGTH(TRIM(department)) > 0),
    CONSTRAINT chk_sales_quantity_positive
        CHECK (quantity > 0),
    CONSTRAINT chk_sales_unit_price_positive
        CHECK (unit_price > 0.00),
    CONSTRAINT chk_sales_date_valid_range
        CHECK (sale_date >= '2020-01-01' AND sale_date <= '2030-12-31'),

    -- Helpful indexes to speed up product, department, and date queries
    INDEX idx_sales_date       (sale_date),
    INDEX idx_sales_department (department),
    INDEX idx_sales_product    (product_name)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='SAMPLE DATA ONLY - Standalone practice sales table (separate from core 18 analytics tables)';

-- ----------------------------------------------------------------------------
-- OPTIONAL EXTRA DATE VALIDATION (MySQL Workbench Trigger for Future Dates):
-- MySQL CHECK constraints cannot call CURDATE() directly because CURDATE()
-- changes every day. If you ALSO want to block future sale dates beyond today,
-- you may optionally uncomment and run the block below in MySQL Workbench:
--
-- DELIMITER $$
-- CREATE TRIGGER trg_sales_no_future_date_ins
-- BEFORE INSERT ON sales
-- FOR EACH ROW
-- BEGIN
--     IF NEW.sale_date > CURDATE() THEN
--         SIGNAL SQLSTATE '45000'
--             SET MESSAGE_TEXT = 'Invalid sale_date: future dates are not allowed.';
--     END IF;
-- END$$
-- DELIMITER ;
-- ----------------------------------------------------------------------------


-- ============================================================================
-- Step 3: Insert 15 Realistic SAMPLE Sales Records (Run Once for Testing)
-- ============================================================================
-- NOTE: Notice we do NOT pass `sale_id` (auto-incremented by MySQL) or
--       `total_amount` (automatically calculated as quantity * unit_price).
--       All records below are FICTIONAL SAMPLE DATA for practice/testing.
-- ============================================================================
INSERT INTO sales (product_name, department, quantity, unit_price, sale_date)
VALUES
    -- January 2026 (SAMPLE DATA)
    ('Hot Rolled Steel Coil (2.0mm)',     'Flat Products',       18, 2450.00, '2026-01-08'),
    ('Deformed Steel Rebar (16mm)',       'Long Products',       25, 2180.50, '2026-01-15'),
    ('ERW Mild Steel Pipe (4 inch)',      'Pipes & Tubes',       30,  940.00, '2026-01-24'),

    -- February 2026 (SAMPLE DATA)
    ('Cold Rolled Steel Sheet (1.2mm)',   'Flat Products',       14, 2890.00, '2026-02-06'),
    ('Structural Steel I-Beam (200mm)',   'Long Products',       12, 3150.00, '2026-02-14'),
    ('Custom Coil Slitting Service',      'Processing Services', 40,  185.00, '2026-02-21'),

    -- March 2026 (SAMPLE DATA)
    ('Hot Rolled Steel Coil (2.0mm)',     'Flat Products',       22, 2480.00, '2026-03-05'),
    ('Galvanized Steel Coil (1.5mm)',     'Flat Products',       16, 3220.00, '2026-03-17'),
    ('Seamless Carbon Steel Pipe (6 in)', 'Pipes & Tubes',       15, 1650.00, '2026-03-26'),

    -- April 2026 (SAMPLE DATA)
    ('Deformed Steel Rebar (16mm)',       'Long Products',       32, 2210.00, '2026-04-09'),
    ('ERW Mild Steel Pipe (4 inch)',      'Pipes & Tubes',       28,  955.00, '2026-04-19'),

    -- May 2026 (SAMPLE DATA)
    ('Galvanized Steel Coil (1.5mm)',     'Flat Products',       20, 3260.00, '2026-05-07'),
    ('Structural Steel I-Beam (200mm)',   'Long Products',       10, 3190.00, '2026-05-18'),

    -- June 2026 (SAMPLE DATA)
    ('Cold Rolled Steel Sheet (1.2mm)',   'Flat Products',       19, 2910.00, '2026-06-04'),
    ('Custom Coil Slitting Service',      'Processing Services', 55,  190.00, '2026-06-22');


-- ============================================================================
-- Step 4: Verification Queries (Confirm Table, Structure, Math & Data Quality)
-- ============================================================================

-- V1. Confirm the new `sales` table exists alongside your 18 existing tables
SHOW TABLES;

-- V2. Inspect the `sales` columns, data types, keys, and generated formula
DESCRIBE sales;

-- V3. Verify total sample rows loaded and preview all rows
SELECT COUNT(*) AS total_sample_rows FROM sales;

SELECT
    sale_id,
    product_name,
    department,
    quantity,
    unit_price,
    total_amount,
    sale_date
FROM sales
ORDER BY sale_id;

-- V4. Verify calculation accuracy: total_amount MUST equal quantity * unit_price
--     Expected result: 0 mismatched rows
SELECT
    COUNT(*) AS calculation_mismatch_rows
FROM sales
WHERE total_amount <> ROUND(quantity * unit_price, 2);

-- V5. Verify data quality: check for any invalid quantities, prices, blanks, or dates
--     Expected result: 0 invalid rows
SELECT
    COUNT(*) AS invalid_rows
FROM sales
WHERE quantity <= 0
   OR unit_price <= 0
   OR TRIM(product_name) = ''
   OR TRIM(department) = ''
   OR sale_date < '2020-01-01'
   OR sale_date > '2030-12-31';

-- ----------------------------------------------------------------------------
-- V6. OPTIONAL NEGATIVE TESTS (Uncomment ONE line at a time to test validation)
-- Each statement below SHOULD FAIL with a MySQL CHECK constraint error!
-- ----------------------------------------------------------------------------
-- Test A (Invalid zero quantity -> should fail chk_sales_quantity_positive):
-- INSERT INTO sales (product_name, department, quantity, unit_price, sale_date)
-- VALUES ('Test Product', 'Flat Products', 0, 1000.00, '2026-06-25');

-- Test B (Invalid negative price -> should fail chk_sales_unit_price_positive):
-- INSERT INTO sales (product_name, department, quantity, unit_price, sale_date)
-- VALUES ('Test Product', 'Flat Products', 5, -250.00, '2026-06-25');

-- Test C (Invalid date out of range -> should fail chk_sales_date_valid_range):
-- INSERT INTO sales (product_name, department, quantity, unit_price, sale_date)
-- VALUES ('Test Product', 'Flat Products', 5, 1000.00, '1999-01-01');


-- ============================================================================
-- Step 5: Analytical SQL Queries (MySQL 8.0+ Workbench Compatible)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Q1. Total Sales Revenue (Overall Summary)
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                        AS total_transactions,
    ROUND(SUM(total_amount), 2)     AS total_sales_revenue,
    ROUND(AVG(total_amount), 2)     AS avg_revenue_per_sale,
    MIN(sale_date)                  AS first_sale_date,
    MAX(sale_date)                  AS last_sale_date
FROM sales;

-- ----------------------------------------------------------------------------
-- Q2. Total Quantity Sold (Overall Volume Summary)
-- ----------------------------------------------------------------------------
SELECT
    SUM(quantity)                   AS total_quantity_sold,
    ROUND(AVG(quantity), 2)         AS avg_quantity_per_sale,
    MIN(quantity)                   AS min_order_quantity,
    MAX(quantity)                   AS max_order_quantity
FROM sales;

-- ----------------------------------------------------------------------------
-- Q3. Sales by Product (Volume, Average Price, Revenue & Revenue Share %)
-- ----------------------------------------------------------------------------
SELECT
    product_name,
    department,
    COUNT(*)                                                                  AS sale_count,
    SUM(quantity)                                                             AS total_quantity_sold,
    ROUND(SUM(total_amount) / SUM(quantity), 2)                               AS weighted_avg_unit_price,
    ROUND(SUM(total_amount), 2)                                               AS total_revenue,
    ROUND(100.0 * SUM(total_amount) / (SELECT SUM(total_amount) FROM sales), 2) AS revenue_share_pct
FROM sales
GROUP BY product_name, department
ORDER BY total_revenue DESC;

-- ----------------------------------------------------------------------------
-- Q4. Sales by Department (Category Performance & Revenue Share %)
-- ----------------------------------------------------------------------------
SELECT
    department,
    COUNT(*)                                                                  AS sale_count,
    SUM(quantity)                                                             AS total_quantity_sold,
    ROUND(SUM(total_amount), 2)                                               AS total_revenue,
    ROUND(AVG(total_amount), 2)                                               AS avg_sale_value,
    ROUND(100.0 * SUM(total_amount) / (SELECT SUM(total_amount) FROM sales), 2) AS revenue_share_pct
FROM sales
GROUP BY department
ORDER BY total_revenue DESC;

-- ----------------------------------------------------------------------------
-- Q5. Monthly Sales Trends (Chronological Revenue, Quantity & MoM Change %)
-- ----------------------------------------------------------------------------
WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(sale_date, '%Y-%m') AS sale_month,
        COUNT(*)                        AS sale_count,
        SUM(quantity)                   AS total_quantity_sold,
        ROUND(SUM(total_amount), 2)     AS monthly_revenue
    FROM sales
    GROUP BY DATE_FORMAT(sale_date, '%Y-%m')
)
SELECT
    sale_month,
    sale_count,
    total_quantity_sold,
    monthly_revenue,
    LAG(monthly_revenue) OVER (ORDER BY sale_month) AS prev_month_revenue,
    CASE
        WHEN LAG(monthly_revenue) OVER (ORDER BY sale_month) IS NULL THEN NULL
        WHEN LAG(monthly_revenue) OVER (ORDER BY sale_month) = 0     THEN NULL
        ELSE ROUND(
            100.0 * (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY sale_month))
                  / LAG(monthly_revenue) OVER (ORDER BY sale_month),
            2
        )
    END AS mom_growth_pct
FROM monthly_sales
ORDER BY sale_month ASC;

-- ----------------------------------------------------------------------------
-- Q6. Top 5 Products by Revenue
-- ----------------------------------------------------------------------------
SELECT
    product_name,
    department,
    SUM(quantity)                                                             AS total_quantity_sold,
    ROUND(SUM(total_amount), 2)                                               AS total_revenue,
    ROUND(100.0 * SUM(total_amount) / (SELECT SUM(total_amount) FROM sales), 2) AS revenue_share_pct
FROM sales
GROUP BY product_name, department
ORDER BY total_revenue DESC
LIMIT 5;
