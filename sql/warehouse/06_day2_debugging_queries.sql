-- =============================================================================
-- Steel Company Business & Financial Analytics (UAE)
-- Day-2 Operations & Debugging SQL Playbook
-- =============================================================================

-- Q1. Latest 10 ETL batch runs (check status, duration, quarantine & recon gate)
SELECT batch_id, status, engine_mode, stg_rows_loaded, quarantined_rows,
       checks_passed, checks_failed, checks_total, mart_swapped,
       run_started_at, run_finished_at, error_message
FROM steel_audit.etl_batch_runs
ORDER BY run_started_at DESC
LIMIT 10;

-- Q2. Failed or warning reconciliation checks for the latest batch
SELECT r.check_id, r.check_category, r.check_name, r.criticality,
       r.source_value, r.target_value, r.variance_value, r.status, r.details
FROM steel_audit.etl_reconciliation_results r
WHERE r.batch_id = (SELECT batch_id FROM steel_audit.etl_batch_runs ORDER BY run_started_at DESC LIMIT 1)
  AND r.status <> 'PASS'
ORDER BY r.criticality, r.check_id;

-- Q3. Quarantine breakdown by sheet, rule, and severity (latest batch)
SELECT q.source_sheet, q.rule_id, q.severity, COUNT(*) AS row_count,
       MIN(q.source_row_num) AS first_row, MAX(q.source_row_num) AS last_row
FROM steel_audit.etl_quarantine_rows q
WHERE q.batch_id = (SELECT batch_id FROM steel_audit.etl_batch_runs ORDER BY run_started_at DESC LIMIT 1)
GROUP BY q.source_sheet, q.rule_id, q.severity
ORDER BY row_count DESC;

-- Q4. SK = -1 (Unknown / Unassigned) leak audit across all 4 DW fact tables
SELECT 'fact_sales_unified' AS fact_table,
       SUM(CASE WHEN date_sk = -1 THEN 1 ELSE 0 END) AS unknown_date,
       SUM(CASE WHEN counterparty_sk = -1 THEN 1 ELSE 0 END) AS unknown_party,
       SUM(CASE WHEN product_sk = -1 THEN 1 ELSE 0 END) AS unknown_product
FROM steel_dw.fact_sales_unified
UNION ALL
SELECT 'fact_procurement_unified',
       SUM(CASE WHEN date_sk = -1 THEN 1 ELSE 0 END),
       SUM(CASE WHEN counterparty_sk = -1 THEN 1 ELSE 0 END),
       SUM(CASE WHEN product_sk = -1 THEN 1 ELSE 0 END)
FROM steel_dw.fact_procurement_unified
UNION ALL
SELECT 'fact_expenses_unified',
       SUM(CASE WHEN date_sk = -1 THEN 1 ELSE 0 END),
       SUM(CASE WHEN counterparty_sk = -1 THEN 1 ELSE 0 END),
       0
FROM steel_dw.fact_expenses_unified
UNION ALL
SELECT 'fact_payments_and_balances',
       SUM(CASE WHEN date_sk = -1 THEN 1 ELSE 0 END),
       SUM(CASE WHEN counterparty_sk = -1 THEN 1 ELSE 0 END),
       0
FROM steel_dw.fact_payments_and_balances;

-- Q5. SCD Type 2 version history check (detect historical attribute changes)
SELECT party_id, COUNT(*) AS versions, MIN(valid_from) AS first_seen,
       MAX(CASE WHEN is_current = 1 THEN party_display_name END) AS current_name
FROM steel_dw.dim_counterparty
WHERE counterparty_sk <> -1
GROUP BY party_id
HAVING COUNT(*) > 1
ORDER BY versions DESC;

-- Q6. Verify Physical Stock vs. Open Purchase Orders remain strictly separated
SELECT inventory_bucket, COUNT(*) AS lines,
       ROUND(SUM(COALESCE(qty_mt,0)),3) AS total_mt,
       ROUND(SUM(COALESCE(amount_usd,0)),2) AS total_usd,
       ROUND(SUM(net_amount_aed),2) AS total_aed_peg
FROM steel_dw.fact_procurement_unified
WHERE procurement_stream = 'OVERSEAS_IMPORT'
GROUP BY inventory_bucket
ORDER BY total_aed_peg DESC;

-- Q7. Emergency rollback of atomic mart swap (run ONLY if downstream reports issue)
-- RENAME TABLE
--     steel_mart.mart_monthly_executive_summary      TO steel_mart.mart_monthly_executive_summary_bad,
--     steel_mart.mart_monthly_executive_summary_prev TO steel_mart.mart_monthly_executive_summary;
