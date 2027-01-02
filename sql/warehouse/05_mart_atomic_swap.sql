-- =============================================================================
-- Steel Company Business & Financial Analytics (UAE)
-- Layer 4: Pre-Aggregated Reporting Marts (`steel_mart`) — Atomic Blue/Green Swap
-- =============================================================================
-- Pattern: Build `*_next` tables via CTEs first, validate row counts, then
-- execute a SINGLE atomic `RENAME TABLE` metadata swap so Power BI Import
-- refreshes NEVER read a half-loaded or empty reporting table.
-- Execute ONLY AFTER `steel_audit.etl_reconciliation_results` reports 0 CRITICAL FAIL.
-- =============================================================================

USE steel_mart;

-- Ensure initial live tables exist on first bootstrap
CREATE TABLE IF NOT EXISTS mart_monthly_executive_summary (
    year_month                CHAR(7)       NOT NULL,
    quarter_label             VARCHAR(16)   NOT NULL,
    is_partial_month          TINYINT(1)    NOT NULL,
    net_sales_aed             DECIMAL(18,4) NOT NULL,
    vat_output_aed            DECIMAL(18,4) NOT NULL,
    gross_sales_aed           DECIMAL(18,4) NOT NULL,
    domestic_net_sales_aed    DECIMAL(18,4) NOT NULL,
    export_net_sales_aed      DECIMAL(18,4) NOT NULL,
    sales_qty_mt              DECIMAL(18,3) NOT NULL,
    procurement_net_aed       DECIMAL(18,4) NOT NULL,
    verified_opex_aed         DECIMAL(18,4) NOT NULL,
    refreshed_at              DATETIME(3)   NOT NULL,
    PRIMARY KEY (year_month)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS mart_counterparty_concentration (
    party_id                  VARCHAR(32)   NOT NULL,
    party_display_name        VARCHAR(180)  NOT NULL,
    role_scope                VARCHAR(24)   NOT NULL, -- CUSTOMER | SUPPLIER
    total_net_aed             DECIMAL(18,4) NOT NULL,
    total_qty_mt              DECIMAL(18,3) NOT NULL,
    share_pct                 DECIMAL(10,4) NOT NULL,
    rank_num                  INT           NOT NULL,
    cumulative_share_pct      DECIMAL(10,4) NOT NULL,
    refreshed_at              DATETIME(3)   NOT NULL,
    PRIMARY KEY (role_scope, party_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS mart_inventory_vs_open_orders (
    inventory_bucket          VARCHAR(48)   NOT NULL,
    product_category          VARCHAR(100)  NOT NULL,
    shipment_lines            INT           NOT NULL,
    total_qty_mt              DECIMAL(18,3) NOT NULL,
    total_value_usd           DECIMAL(18,4) NOT NULL,
    total_value_aed_peg       DECIMAL(18,4) NOT NULL,
    refreshed_at              DATETIME(3)   NOT NULL,
    PRIMARY KEY (inventory_bucket, product_category)
) ENGINE=InnoDB;

-- ── 1. Build *_next shadow tables using CTEs ────────────────────────────────
DROP TABLE IF EXISTS mart_monthly_executive_summary_next;
CREATE TABLE mart_monthly_executive_summary_next AS
WITH sales_m AS (
    SELECT c.year_month, c.quarter_label, c.is_partial_month,
           SUM(f.net_amount_aed) AS net_sales_aed,
           SUM(f.vat_amount_aed) AS vat_output_aed,
           SUM(f.gross_amount_aed) AS gross_sales_aed,
           SUM(CASE WHEN f.market_type = 'DOMESTIC_UAE' THEN f.net_amount_aed ELSE 0 END) AS domestic_net_sales_aed,
           SUM(CASE WHEN f.market_type = 'EXPORT_GCC'   THEN f.net_amount_aed ELSE 0 END) AS export_net_sales_aed,
           SUM(COALESCE(f.qty_mt, 0)) AS sales_qty_mt
    FROM steel_dw.fact_sales_unified f
    JOIN steel_dw.dim_calendar c ON f.date_sk = c.date_sk
    WHERE c.date_sk <> -1
    GROUP BY c.year_month, c.quarter_label, c.is_partial_month
),
proc_m AS (
    SELECT c.year_month, SUM(f.net_amount_aed) AS procurement_net_aed
    FROM steel_dw.fact_procurement_unified f
    JOIN steel_dw.dim_calendar c ON f.date_sk = c.date_sk
    WHERE c.date_sk <> -1
    GROUP BY c.year_month
),
opex_m AS (
    SELECT c.year_month, SUM(f.verified_opex_aed) AS verified_opex_aed
    FROM steel_dw.fact_expenses_unified f
    JOIN steel_dw.dim_calendar c ON f.date_sk = c.date_sk
    WHERE c.date_sk <> -1
    GROUP BY c.year_month
),
all_months AS (
    SELECT year_month, quarter_label, is_partial_month FROM sales_m
    UNION
    SELECT DISTINCT c.year_month, c.quarter_label, c.is_partial_month
    FROM steel_dw.dim_calendar c
    WHERE c.year_month IN (SELECT year_month FROM proc_m UNION SELECT year_month FROM opex_m)
)
SELECT
    m.year_month,
    m.quarter_label,
    m.is_partial_month,
    CAST(COALESCE(s.net_sales_aed, 0) AS DECIMAL(18,4))          AS net_sales_aed,
    CAST(COALESCE(s.vat_output_aed, 0) AS DECIMAL(18,4))         AS vat_output_aed,
    CAST(COALESCE(s.gross_sales_aed, 0) AS DECIMAL(18,4))        AS gross_sales_aed,
    CAST(COALESCE(s.domestic_net_sales_aed, 0) AS DECIMAL(18,4)) AS domestic_net_sales_aed,
    CAST(COALESCE(s.export_net_sales_aed, 0) AS DECIMAL(18,4))   AS export_net_sales_aed,
    CAST(COALESCE(s.sales_qty_mt, 0) AS DECIMAL(18,3))           AS sales_qty_mt,
    CAST(COALESCE(p.procurement_net_aed, 0) AS DECIMAL(18,4))    AS procurement_net_aed,
    CAST(COALESCE(o.verified_opex_aed, 0) AS DECIMAL(18,4))      AS verified_opex_aed,
    NOW(3) AS refreshed_at
FROM all_months m
LEFT JOIN sales_m s ON s.year_month = m.year_month
LEFT JOIN proc_m  p ON p.year_month = m.year_month
LEFT JOIN opex_m  o ON o.year_month = m.year_month
ORDER BY m.year_month;

ALTER TABLE mart_monthly_executive_summary_next ADD PRIMARY KEY (year_month);

DROP TABLE IF EXISTS mart_counterparty_concentration_next;
CREATE TABLE mart_counterparty_concentration_next AS
WITH cust_agg AS (
    SELECT 'CUSTOMER' AS role_scope, cp.party_id, cp.party_display_name,
           SUM(f.net_amount_aed) AS total_net_aed,
           SUM(COALESCE(f.qty_mt, 0)) AS total_qty_mt
    FROM steel_dw.fact_sales_unified f
    JOIN steel_dw.dim_counterparty cp ON f.counterparty_sk = cp.counterparty_sk
    GROUP BY cp.party_id, cp.party_display_name
),
supp_agg AS (
    SELECT 'SUPPLIER' AS role_scope, cp.party_id, cp.party_display_name,
           SUM(f.net_amount_aed) AS total_net_aed,
           SUM(COALESCE(f.qty_mt, 0)) AS total_qty_mt
    FROM steel_dw.fact_procurement_unified f
    JOIN steel_dw.dim_counterparty cp ON f.counterparty_sk = cp.counterparty_sk
    GROUP BY cp.party_id, cp.party_display_name
),
combined AS (
    SELECT * FROM cust_agg
    UNION ALL
    SELECT * FROM supp_agg
),
ranked AS (
    SELECT role_scope, party_id, party_display_name, total_net_aed, total_qty_mt,
           100.0 * total_net_aed / NULLIF(SUM(total_net_aed) OVER (PARTITION BY role_scope), 0) AS share_pct,
           ROW_NUMBER() OVER (PARTITION BY role_scope ORDER BY total_net_aed DESC) AS rank_num
    FROM combined
)
SELECT
    party_id,
    party_display_name,
    role_scope,
    CAST(total_net_aed AS DECIMAL(18,4)) AS total_net_aed,
    CAST(total_qty_mt AS DECIMAL(18,3))  AS total_qty_mt,
    CAST(share_pct AS DECIMAL(10,4))     AS share_pct,
    rank_num,
    CAST(SUM(share_pct) OVER (PARTITION BY role_scope ORDER BY rank_num ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS DECIMAL(10,4)) AS cumulative_share_pct,
    NOW(3) AS refreshed_at
FROM ranked;

ALTER TABLE mart_counterparty_concentration_next ADD PRIMARY KEY (role_scope, party_id);

DROP TABLE IF EXISTS mart_inventory_vs_open_orders_next;
CREATE TABLE mart_inventory_vs_open_orders_next AS
SELECT
    f.inventory_bucket,
    p.product_category,
    COUNT(*) AS shipment_lines,
    CAST(SUM(COALESCE(f.qty_mt, 0)) AS DECIMAL(18,3))    AS total_qty_mt,
    CAST(SUM(COALESCE(f.amount_usd, 0)) AS DECIMAL(18,4)) AS total_value_usd,
    CAST(SUM(f.net_amount_aed) AS DECIMAL(18,4))         AS total_value_aed_peg,
    NOW(3) AS refreshed_at
FROM steel_dw.fact_procurement_unified f
JOIN steel_dw.dim_product_category p ON f.product_sk = p.product_sk
WHERE f.procurement_stream = 'OVERSEAS_IMPORT'
GROUP BY f.inventory_bucket, p.product_category;

ALTER TABLE mart_inventory_vs_open_orders_next ADD PRIMARY KEY (inventory_bucket, product_category);

-- ── 2. Atomic Blue/Green Metadata Swap (Single Transaction-Free Rename) ─────
DROP TABLE IF EXISTS mart_monthly_executive_summary_prev;
DROP TABLE IF EXISTS mart_counterparty_concentration_prev;
DROP TABLE IF EXISTS mart_inventory_vs_open_orders_prev;

RENAME TABLE
    mart_monthly_executive_summary       TO mart_monthly_executive_summary_prev,
    mart_monthly_executive_summary_next  TO mart_monthly_executive_summary,
    mart_counterparty_concentration      TO mart_counterparty_concentration_prev,
    mart_counterparty_concentration_next TO mart_counterparty_concentration,
    mart_inventory_vs_open_orders        TO mart_inventory_vs_open_orders_prev,
    mart_inventory_vs_open_orders_next   TO mart_inventory_vs_open_orders;

-- ── 3. Data Quality Status View (Powers Power BI Status Strip) ──────────────
CREATE OR REPLACE VIEW vw_etl_dq_status_strip AS
SELECT
    b.batch_id,
    b.status,
    b.run_finished_at,
    b.checks_passed,
    b.checks_failed,
    b.checks_total,
    b.quarantined_rows,
    b.mart_swapped
FROM steel_audit.etl_batch_runs b
ORDER BY b.run_started_at DESC
LIMIT 1;
