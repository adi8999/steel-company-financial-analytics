-- ============================================================================
-- Phase 2 — Advanced MySQL Financial Views & Window-Function Analytics Suite
-- ============================================================================
-- Database: `steel_company_analytics` (MySQL 8.0+ / 26.10.0)
-- Non-Destructive Extension: Preserves all 18 existing 3NF tables and all 22
-- existing queries (`sql/01`..`sql/05`). Adds 5 reusable analytical SQL views
-- and 6 advanced financial intelligence queries (`[Q17]`..`[Q22]`) demonstrating
-- CTEs, LAG, LEAD, ROW_NUMBER, RANK, DENSE_RANK, running totals, 3-month rolling
-- averages, conditional aggregation, MoM/YoY growth, and strict accounting
-- guardrails (never fabricating COGS, Net Profit, or full Working Capital).
-- ============================================================================

USE steel_company_analytics;

-- ----------------------------------------------------------------------------
-- VIEW 1: `vw_monthly_financial_timeseries`
-- Continuous monthly financial spine (2025-03 .. 2026-09) feeding the Python
-- Time-Series Forecasting Engine and Executive BI Dashboard.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_monthly_financial_timeseries AS
WITH all_months AS (
    SELECT DISTINCT SUBSTRING(reporting_month, 1, 7) AS ym FROM domestic_sales_documents WHERE reporting_month IS NOT NULL
    UNION
    SELECT DISTINCT SUBSTRING(reporting_month, 1, 7) AS ym FROM sales_credit_notes WHERE reporting_month IS NOT NULL
    UNION
    SELECT DISTINCT SUBSTRING(reporting_month, 1, 7) AS ym FROM export_invoices WHERE reporting_month IS NOT NULL
    UNION
    SELECT DISTINCT SUBSTRING(reporting_month, 1, 7) AS ym FROM purchase_invoices WHERE reporting_month IS NOT NULL
    UNION
    SELECT DISTINCT SUBSTRING(reporting_month, 1, 7) AS ym FROM purchase_credit_notes WHERE reporting_month IS NOT NULL
    UNION
    SELECT DISTINCT SUBSTRING(COALESCE(inv_date, contract_date), 1, 7) AS ym FROM import_shipments WHERE COALESCE(inv_date, contract_date) IS NOT NULL
    UNION
    SELECT DISTINCT SUBSTRING(reporting_month, 1, 7) AS ym FROM service_lines WHERE reporting_month IS NOT NULL
    UNION
    SELECT DISTINCT SUBSTRING(reporting_month, 1, 7) AS ym FROM operating_expenses WHERE reporting_month IS NOT NULL
),
dom_sales_m AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS ym,
        COUNT(*) AS dom_doc_count,
        SUM(CASE WHEN document_type = 'TAX_INVOICE' THEN doc_net_aed ELSE 0 END) AS dom_tax_inv_net_aed,
        SUM(CASE WHEN document_type = 'DELIVERY_NOTE' THEN doc_net_aed ELSE 0 END) AS dom_dn_net_aed,
        SUM(doc_vat_aed) AS dom_gross_vat_aed
    FROM domestic_sales_documents
    GROUP BY SUBSTRING(reporting_month, 1, 7)
),
sal_cn_m AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS ym,
        SUM(net_credit_aed) AS sales_cn_net_aed,
        SUM(vat_credit_aed) AS sales_cn_vat_aed
    FROM sales_credit_notes
    GROUP BY SUBSTRING(reporting_month, 1, 7)
),
exp_sales_m AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS ym,
        COUNT(*) AS exp_doc_count,
        SUM(invoice_net_aed) AS export_net_aed
    FROM export_invoices
    GROUP BY SUBSTRING(reporting_month, 1, 7)
),
dom_pur_m AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS ym,
        COUNT(*) AS pur_doc_count,
        SUM(invoice_net_aed) AS dom_pur_gross_net_aed
    FROM purchase_invoices
    GROUP BY SUBSTRING(reporting_month, 1, 7)
),
pur_cn_m AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS ym,
        SUM(net_credit_aed) AS pur_cn_net_aed
    FROM purchase_credit_notes
    GROUP BY SUBSTRING(reporting_month, 1, 7)
),
imp_m AS (
    SELECT
        SUBSTRING(COALESCE(inv_date, contract_date), 1, 7) AS ym,
        COUNT(*) AS imp_shipment_count,
        SUM(inv_value_usd) AS import_cif_usd,
        SUM(inv_value_aed_peg) AS import_cif_aed_peg
    FROM import_shipments
    WHERE COALESCE(inv_date, contract_date) IS NOT NULL
    GROUP BY SUBSTRING(COALESCE(inv_date, contract_date), 1, 7)
),
srv_m AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS ym,
        SUM(opex_net_aed) AS direct_logistics_opex_aed,
        SUM(passthrough_cargo_base_aed) AS passthrough_cargo_aed,
        SUM(capex_net_aed) AS capex_aed
    FROM service_lines
    GROUP BY SUBSTRING(reporting_month, 1, 7)
),
expn_m AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS ym,
        SUM(amount_aed) AS sga_opex_aed,
        SUM(CASE WHEN expense_category = 'Payroll & Salaries' THEN amount_aed ELSE 0 END) AS payroll_opex_aed,
        SUM(CASE WHEN expense_category = 'Sales Commissions' THEN amount_aed ELSE 0 END) AS commission_opex_aed
    FROM operating_expenses
    GROUP BY SUBSTRING(reporting_month, 1, 7)
)
SELECT
    am.ym AS reporting_month,
    CAST(SUBSTRING(am.ym, 1, 4) AS UNSIGNED) AS calendar_year,
    CAST(SUBSTRING(am.ym, 6, 2) AS UNSIGNED) AS calendar_month,
    CASE WHEN am.ym = '2026-09' THEN 0 ELSE 1 END AS is_complete_month,
    CASE
        WHEN am.ym < '2025-05' THEN 'PRE_REVENUE_PROCUREMENT_SETUP'
        WHEN am.ym IN ('2026-08', '2026-09') THEN 'UNINVOICED_DELIVERY_NOTE_REGIME'
        WHEN am.ym >= '2026-02' THEN 'DOMESTIC_ONLY_POST_EXPORT_HALT'
        ELSE 'DUAL_CHANNEL_UAE_AND_KSA_EXPORT'
    END AS business_regime,
    COALESCE(ds.dom_doc_count, 0) + COALESCE(es.exp_doc_count, 0) AS revenue_doc_count,
    ROUND(COALESCE(ds.dom_tax_inv_net_aed, 0), 2) AS dom_tax_invoice_net_aed,
    ROUND(COALESCE(ds.dom_dn_net_aed, 0), 2) AS dom_delivery_note_net_aed,
    ROUND(COALESCE(scn.sales_cn_net_aed, 0), 2) AS sales_return_cn_net_aed,
    ROUND(COALESCE(ds.dom_tax_inv_net_aed, 0) + COALESCE(ds.dom_dn_net_aed, 0) - COALESCE(scn.sales_cn_net_aed, 0), 2) AS net_domestic_revenue_aed,
    ROUND(COALESCE(es.export_net_aed, 0), 2) AS export_revenue_aed,
    ROUND(COALESCE(ds.dom_tax_inv_net_aed, 0) + COALESCE(ds.dom_dn_net_aed, 0) - COALESCE(scn.sales_cn_net_aed, 0) + COALESCE(es.export_net_aed, 0), 2) AS total_net_revenue_aed,
    ROUND(COALESCE(ds.dom_gross_vat_aed, 0) - COALESCE(scn.sales_cn_vat_aed, 0), 2) AS net_output_vat_aed,
    ROUND(
        COALESCE(ds.dom_tax_inv_net_aed, 0) + COALESCE(ds.dom_dn_net_aed, 0) - COALESCE(scn.sales_cn_net_aed, 0)
        + COALESCE(es.export_net_aed, 0)
        + COALESCE(ds.dom_gross_vat_aed, 0) - COALESCE(scn.sales_cn_vat_aed, 0),
        2
    ) AS total_gross_revenue_incl_vat_aed,
    ROUND(COALESCE(dp.dom_pur_gross_net_aed, 0) - COALESCE(pcn.pur_cn_net_aed, 0), 2) AS net_domestic_purchases_aed,
    ROUND(COALESCE(im.import_cif_usd, 0), 2) AS import_cif_usd,
    ROUND(COALESCE(im.import_cif_aed_peg, 0), 2) AS import_cif_aed_peg,
    ROUND(COALESCE(dp.dom_pur_gross_net_aed, 0) - COALESCE(pcn.pur_cn_net_aed, 0) + COALESCE(im.import_cif_aed_peg, 0), 2) AS total_procurement_aed,
    ROUND(COALESCE(sv.direct_logistics_opex_aed, 0), 2) AS direct_logistics_opex_aed,
    ROUND(COALESCE(ex.sga_opex_aed, 0), 2) AS sga_opex_aed,
    ROUND(COALESCE(ex.payroll_opex_aed, 0), 2) AS payroll_opex_aed,
    ROUND(COALESCE(ex.commission_opex_aed, 0), 2) AS commission_opex_aed,
    ROUND(COALESCE(sv.direct_logistics_opex_aed, 0) + COALESCE(ex.sga_opex_aed, 0), 2) AS total_verified_opex_aed
FROM all_months am
LEFT JOIN dom_sales_m ds ON am.ym = ds.ym
LEFT JOIN sal_cn_m scn ON am.ym = scn.ym
LEFT JOIN exp_sales_m es ON am.ym = es.ym
LEFT JOIN dom_pur_m dp ON am.ym = dp.ym
LEFT JOIN pur_cn_m pcn ON am.ym = pcn.ym
LEFT JOIN imp_m im ON am.ym = im.ym
LEFT JOIN srv_m sv ON am.ym = sv.ym
LEFT JOIN expn_m ex ON am.ym = ex.ym
ORDER BY am.ym;


-- ----------------------------------------------------------------------------
-- VIEW 2: `vw_customer_revenue_intelligence`
-- Customer concentration, ranking functions, Pareto tiers & YoY retention
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_customer_revenue_intelligence AS
WITH cust_dom AS (
    SELECT
        customer_party_id AS party_id,
        COUNT(*) AS dom_docs,
        SUM(CASE WHEN SUBSTRING(reporting_month, 1, 4) = '2025' THEN doc_net_aed ELSE 0 END) AS dom_2025_aed,
        SUM(CASE WHEN SUBSTRING(reporting_month, 1, 4) = '2026' THEN doc_net_aed ELSE 0 END) AS dom_2026_aed,
        SUM(doc_net_aed) AS dom_gross_net_aed
    FROM domestic_sales_documents
    GROUP BY customer_party_id
),
cust_cn AS (
    SELECT
        customer_party_id AS party_id,
        SUM(CASE WHEN SUBSTRING(reporting_month, 1, 4) = '2025' THEN net_credit_aed ELSE 0 END) AS cn_2025_aed,
        SUM(CASE WHEN SUBSTRING(reporting_month, 1, 4) = '2026' THEN net_credit_aed ELSE 0 END) AS cn_2026_aed,
        SUM(net_credit_aed) AS cn_total_aed
    FROM sales_credit_notes
    GROUP BY customer_party_id
),
cust_exp AS (
    SELECT
        customer_party_id AS party_id,
        COUNT(*) AS exp_docs,
        SUM(CASE WHEN SUBSTRING(reporting_month, 1, 4) = '2025' THEN invoice_net_aed ELSE 0 END) AS exp_2025_aed,
        SUM(CASE WHEN SUBSTRING(reporting_month, 1, 4) = '2026' THEN invoice_net_aed ELSE 0 END) AS exp_2026_aed,
        SUM(invoice_net_aed) AS exp_total_aed
    FROM export_invoices
    GROUP BY customer_party_id
),
cust_merged AS (
    SELECT
        p.party_id,
        p.country,
        COALESCE(p.uae_emirate, p.country) AS market_region,
        p.is_dual_role_trader,
        COALESCE(d.dom_docs, 0) + COALESCE(e.exp_docs, 0) AS total_billing_docs,
        ROUND(COALESCE(d.dom_2025_aed, 0) - COALESCE(c.cn_2025_aed, 0) + COALESCE(e.exp_2025_aed, 0), 2) AS sales_2025_aed,
        ROUND(COALESCE(d.dom_2026_aed, 0) - COALESCE(c.cn_2026_aed, 0) + COALESCE(e.exp_2026_aed, 0), 2) AS sales_2026_ytd_aed,
        ROUND(COALESCE(d.dom_gross_net_aed, 0) - COALESCE(c.cn_total_aed, 0), 2) AS net_domestic_aed,
        ROUND(COALESCE(e.exp_total_aed, 0), 2) AS export_aed,
        ROUND(COALESCE(d.dom_gross_net_aed, 0) - COALESCE(c.cn_total_aed, 0) + COALESCE(e.exp_total_aed, 0), 2) AS total_net_revenue_aed
    FROM dim_counterparties p
    LEFT JOIN cust_dom d ON p.party_id = d.party_id
    LEFT JOIN cust_cn c ON p.party_id = c.party_id
    LEFT JOIN cust_exp e ON p.party_id = e.party_id
    WHERE COALESCE(d.dom_docs, 0) + COALESCE(e.exp_docs, 0) > 0
)
SELECT
    ROW_NUMBER() OVER (ORDER BY total_net_revenue_aed DESC, party_id ASC) AS row_num,
    RANK() OVER (ORDER BY total_net_revenue_aed DESC) AS revenue_rank,
    DENSE_RANK() OVER (ORDER BY total_net_revenue_aed DESC) AS revenue_dense_rank,
    party_id,
    country,
    market_region,
    is_dual_role_trader,
    total_billing_docs,
    sales_2025_aed,
    sales_2026_ytd_aed,
    net_domestic_aed,
    export_aed,
    total_net_revenue_aed,
    ROUND(100.0 * total_net_revenue_aed / NULLIF(SUM(total_net_revenue_aed) OVER (), 0), 2) AS revenue_share_pct,
    ROUND(
        100.0 * SUM(total_net_revenue_aed) OVER (
            ORDER BY total_net_revenue_aed DESC, party_id ASC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / NULLIF(SUM(total_net_revenue_aed) OVER (), 0),
        2
    ) AS cumulative_share_pct,
    CASE
        WHEN sales_2025_aed > 0 AND sales_2026_ytd_aed = 0 THEN 'INACTIVE_IN_2026_YTD'
        WHEN sales_2025_aed > 0 AND sales_2026_ytd_aed < sales_2025_aed THEN 'REPEAT_LOWER_2026_YTD'
        WHEN sales_2025_aed > 0 AND sales_2026_ytd_aed >= sales_2025_aed THEN 'REPEAT_EXPANDING'
        ELSE 'NEW_2026_BUYER'
    END AS retention_cohort
FROM cust_merged;


-- ----------------------------------------------------------------------------
-- VIEW 3: `vw_supplier_procurement_intelligence`
-- Supplier concentration across UAE stockists & overseas mills
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_supplier_procurement_intelligence AS
WITH dom_sup AS (
    SELECT
        supplier_party_id AS party_id,
        COUNT(*) AS dom_bills,
        SUM(invoice_net_aed) AS dom_gross_net_aed
    FROM purchase_invoices
    GROUP BY supplier_party_id
),
dom_sup_cn AS (
    SELECT
        supplier_party_id AS party_id,
        SUM(net_credit_aed) AS dom_cn_net_aed
    FROM purchase_credit_notes
    GROUP BY supplier_party_id
),
imp_sup AS (
    SELECT
        supplier_party_id AS party_id,
        COUNT(*) AS imp_shipments,
        SUM(inv_value_usd) AS imp_usd,
        SUM(inv_value_aed_peg) AS imp_aed_peg
    FROM import_shipments
    GROUP BY supplier_party_id
),
sup_merged AS (
    SELECT
        p.party_id,
        p.country,
        p.is_dual_role_trader,
        CASE WHEN COALESCE(i.imp_shipments, 0) > 0 THEN 'OVERSEAS_MILL' ELSE 'UAE_DOMESTIC_STOCKIST' END AS supplier_channel,
        COALESCE(d.dom_bills, 0) + COALESCE(i.imp_shipments, 0) AS order_or_shipment_count,
        ROUND(COALESCE(d.dom_gross_net_aed, 0) - COALESCE(c.dom_cn_net_aed, 0), 2) AS net_domestic_purchases_aed,
        ROUND(COALESCE(i.imp_usd, 0), 2) AS import_purchases_usd,
        ROUND(COALESCE(i.imp_aed_peg, 0), 2) AS import_purchases_aed_peg,
        ROUND(COALESCE(d.dom_gross_net_aed, 0) - COALESCE(c.dom_cn_net_aed, 0) + COALESCE(i.imp_aed_peg, 0), 2) AS total_procurement_aed
    FROM dim_counterparties p
    LEFT JOIN dom_sup d ON p.party_id = d.party_id
    LEFT JOIN dom_sup_cn c ON p.party_id = c.party_id
    LEFT JOIN imp_sup i ON p.party_id = i.party_id
    WHERE COALESCE(d.dom_bills, 0) + COALESCE(i.imp_shipments, 0) > 0
)
SELECT
    ROW_NUMBER() OVER (ORDER BY total_procurement_aed DESC, party_id ASC) AS row_num,
    RANK() OVER (ORDER BY total_procurement_aed DESC) AS supplier_rank,
    DENSE_RANK() OVER (ORDER BY total_procurement_aed DESC) AS supplier_dense_rank,
    party_id,
    country,
    supplier_channel,
    is_dual_role_trader,
    order_or_shipment_count,
    net_domestic_purchases_aed,
    import_purchases_usd,
    import_purchases_aed_peg,
    total_procurement_aed,
    ROUND(100.0 * total_procurement_aed / NULLIF(SUM(total_procurement_aed) OVER (), 0), 2) AS procurement_share_pct,
    ROUND(
        100.0 * SUM(total_procurement_aed) OVER (
            ORDER BY total_procurement_aed DESC, party_id ASC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / NULLIF(SUM(total_procurement_aed) OVER (), 0),
        2
    ) AS cumulative_share_pct
FROM sup_merged;


-- ----------------------------------------------------------------------------
-- VIEW 4: `vw_product_category_price_trends`
-- Monthly buy-price vs sell-price trends (AED/MT) on itemized steel rows only
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_product_category_price_trends AS
WITH buy_cat AS (
    SELECT
        SUBSTRING(reporting_month, 1, 7) AS reporting_month,
        product_category,
        SUM(CASE WHEN COALESCE(qty_mt, 0) > 0 THEN qty_mt ELSE 0 END) AS buy_mt,
        SUM(CASE WHEN COALESCE(qty_mt, 0) > 0 THEN net_amount_aed ELSE 0 END) AS buy_itemized_aed,
        SUM(net_amount_aed) AS buy_all_aed
    FROM purchase_lines
    GROUP BY SUBSTRING(reporting_month, 1, 7), product_category
),
sell_lines_union AS (
    SELECT SUBSTRING(reporting_month, 1, 7) AS reporting_month, product_category, COALESCE(qty_mt_clean, 0) AS qty_mt, net_amount_aed
    FROM domestic_sales_lines
    UNION ALL
    SELECT SUBSTRING(reporting_month, 1, 7) AS reporting_month, product_category, COALESCE(qty_mt_clean, 0) AS qty_mt, net_amount_aed
    FROM export_lines
),
sell_cat AS (
    SELECT
        reporting_month,
        product_category,
        SUM(CASE WHEN qty_mt > 0 THEN qty_mt ELSE 0 END) AS sell_mt,
        SUM(CASE WHEN qty_mt > 0 THEN net_amount_aed ELSE 0 END) AS sell_itemized_aed,
        SUM(net_amount_aed) AS sell_all_aed
    FROM sell_lines_union
    GROUP BY reporting_month, product_category
),
keys_union AS (
    SELECT reporting_month, product_category FROM buy_cat
    UNION
    SELECT reporting_month, product_category FROM sell_cat
)
SELECT
    k.reporting_month,
    k.product_category,
    ROUND(COALESCE(b.buy_mt, 0), 3) AS purchase_itemized_mt,
    ROUND(COALESCE(b.buy_all_aed, 0), 2) AS purchase_net_aed,
    ROUND(COALESCE(b.buy_itemized_aed, 0) / NULLIF(COALESCE(b.buy_mt, 0), 0), 2) AS avg_purchase_aed_per_mt,
    ROUND(COALESCE(s.sell_mt, 0), 3) AS sales_itemized_mt,
    ROUND(COALESCE(s.sell_all_aed, 0), 2) AS sales_gross_line_aed,
    ROUND(COALESCE(s.sell_itemized_aed, 0) / NULLIF(COALESCE(s.sell_mt, 0), 0), 2) AS avg_sales_aed_per_mt
FROM keys_union k
LEFT JOIN buy_cat b ON k.reporting_month = b.reporting_month AND k.product_category = b.product_category
LEFT JOIN sell_cat s ON k.reporting_month = s.reporting_month AND k.product_category = s.product_category
ORDER BY k.reporting_month, k.product_category;


-- ----------------------------------------------------------------------------
-- VIEW 5: `vw_ar_ap_settlement_and_timing`
-- AR collection & AP settlement status + contractual credit vs actual timing
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_ar_ap_settlement_and_timing AS
SELECT
    '2025_DOMESTIC_AR' AS subledger,
    customer_party_id AS party_id,
    sales_inv_no AS document_ref,
    inv_date,
    due_date,
    receipt_date AS settlement_date,
    payment_terms_days AS agreed_credit_days,
    CASE WHEN receipt_date IS NOT NULL THEN DATEDIFF(receipt_date, inv_date) ELSE NULL END AS actual_days_to_settle,
    reconciled_collection_status AS settlement_status,
    ROUND(billed_gross_tranche_aed, 2) AS obligation_aed,
    ROUND(received_posted_aed, 2) AS settled_aed,
    ROUND(billed_gross_tranche_aed - received_posted_aed, 2) AS open_or_unposted_aed
FROM receivables_2025
UNION ALL
SELECT
    CONCAT('2025_DOMESTIC_AP_', source_ledger) AS subledger,
    supplier_party_id AS party_id,
    COALESCE(supplier_inv_no, CONCAT('AP_ROW_', ap_line_id)) AS document_ref,
    inv_date,
    due_date,
    cheque_date AS settlement_date,
    pdc_credit_days AS agreed_credit_days,
    CASE WHEN cheque_date IS NOT NULL THEN DATEDIFF(cheque_date, inv_date) ELSE NULL END AS actual_days_to_settle,
    reconciled_payment_status AS settlement_status,
    ROUND(billed_net_of_cn_aed, 2) AS obligation_aed,
    ROUND(paid_reconciled_aed, 2) AS settled_aed,
    ROUND(invoice_balance_reconciled_aed, 2) AS open_or_unposted_aed
FROM payables_2025
ORDER BY subledger, inv_date, party_id, document_ref, obligation_aed;


-- ============================================================================
-- [Q17] ADVANCED MONTHLY REVENUE INTELLIGENCE (LAG, LEAD, RUNNING TOTAL,
--       3M ROLLING AVG, MoM %, SAME-MONTH YoY % & CHANNEL REGIME)
-- ============================================================================
WITH rev_base AS (
    SELECT
        reporting_month,
        calendar_year,
        calendar_month,
        is_complete_month,
        business_regime,
        net_domestic_revenue_aed,
        export_revenue_aed,
        total_net_revenue_aed,
        net_output_vat_aed,
        total_gross_revenue_incl_vat_aed,
        LAG(total_net_revenue_aed, 1) OVER (ORDER BY reporting_month) AS prev_month_net_aed,
        LEAD(total_net_revenue_aed, 1) OVER (ORDER BY reporting_month) AS next_month_net_aed
    FROM vw_monthly_financial_timeseries
    WHERE reporting_month >= '2025-05'
),
yoy_join AS (
    SELECT
        cur.*,
        py.total_net_revenue_aed AS prior_year_same_month_aed,
        py.is_complete_month AS py_complete
    FROM rev_base cur
    LEFT JOIN rev_base py
        ON cur.calendar_year = py.calendar_year + 1
       AND cur.calendar_month = py.calendar_month
)
SELECT
    reporting_month,
    business_regime,
    is_complete_month,
    net_domestic_revenue_aed,
    export_revenue_aed,
    total_net_revenue_aed,
    total_gross_revenue_incl_vat_aed,
    prev_month_net_aed,
    next_month_net_aed,
    CASE
        WHEN is_complete_month = 1 AND COALESCE(prev_month_net_aed, 0) > 0
        THEN ROUND(100.0 * (total_net_revenue_aed - prev_month_net_aed) / prev_month_net_aed, 2)
        ELSE NULL
    END AS full_month_mom_growth_pct,
    CASE
        WHEN is_complete_month = 1 AND COALESCE(py_complete, 0) = 1 AND COALESCE(prior_year_same_month_aed, 0) > 0
        THEN ROUND(100.0 * (total_net_revenue_aed - prior_year_same_month_aed) / prior_year_same_month_aed, 2)
        ELSE NULL
    END AS matched_month_yoy_growth_pct,
    ROUND(
        AVG(total_net_revenue_aed) OVER (
            ORDER BY reporting_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_3m_avg_revenue_aed,
    ROUND(
        SUM(total_net_revenue_aed) OVER (
            PARTITION BY calendar_year
            ORDER BY reporting_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    ) AS ytd_running_revenue_aed
FROM yoy_join
ORDER BY reporting_month;


-- ============================================================================
-- [Q18] MONTHLY PROCUREMENT, EXPENSE-TO-REVENUE & PROCUREMENT-TO-REVENUE RATIOS
--       WITH 3-MONTH ROLLING SMOOTHING
-- ============================================================================
SELECT
    reporting_month,
    is_complete_month,
    total_net_revenue_aed,
    net_domestic_purchases_aed,
    import_cif_aed_peg,
    total_procurement_aed,
    direct_logistics_opex_aed,
    payroll_opex_aed,
    commission_opex_aed,
    total_verified_opex_aed,
    ROUND(
        AVG(total_procurement_aed) OVER (
            ORDER BY reporting_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_3m_procurement_aed,
    ROUND(
        AVG(total_verified_opex_aed) OVER (
            ORDER BY reporting_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_3m_opex_aed,
    ROUND(100.0 * total_procurement_aed / NULLIF(total_net_revenue_aed, 0), 2) AS procurement_to_revenue_pct,
    ROUND(100.0 * total_verified_opex_aed / NULLIF(total_net_revenue_aed, 0), 2) AS opex_to_revenue_pct
FROM vw_monthly_financial_timeseries
ORDER BY reporting_month;


-- ============================================================================
-- [Q19] TOP CUSTOMER & SUPPLIER CONCENTRATION LEADERBOARD
--       (ROW_NUMBER, RANK, DENSE_RANK, PARETO SHARE & HHI SQUARED SHARE)
-- ============================================================================
SELECT
    'CUSTOMER_REVENUE' AS dimension_type,
    row_num,
    revenue_rank AS entity_rank,
    revenue_dense_rank AS entity_dense_rank,
    party_id,
    country,
    is_dual_role_trader,
    total_billing_docs AS transaction_docs,
    total_net_revenue_aed AS amount_aed,
    revenue_share_pct AS share_pct,
    cumulative_share_pct,
    ROUND(revenue_share_pct * revenue_share_pct, 2) AS hhi_points_contribution
FROM vw_customer_revenue_intelligence
WHERE row_num <= 10
UNION ALL
SELECT
    'SUPPLIER_PROCUREMENT' AS dimension_type,
    row_num,
    supplier_rank AS entity_rank,
    supplier_dense_rank AS entity_dense_rank,
    party_id,
    country,
    is_dual_role_trader,
    order_or_shipment_count AS transaction_docs,
    total_procurement_aed AS amount_aed,
    procurement_share_pct AS share_pct,
    cumulative_share_pct,
    ROUND(procurement_share_pct * procurement_share_pct, 2) AS hhi_points_contribution
FROM vw_supplier_procurement_intelligence
WHERE row_num <= 10
ORDER BY dimension_type, row_num;


-- ============================================================================
-- [Q20] PRODUCT CATEGORY PURCHASE-PRICE TRENDS & REVENUE CONTRIBUTION
--       (Itemized AED/MT vs Summary-Only Post-Jan-2026 Separation)
-- ============================================================================
WITH cat_rollup AS (
    SELECT
        product_category,
        ROUND(SUM(purchase_itemized_mt), 3) AS total_buy_mt,
        ROUND(SUM(purchase_net_aed), 2) AS total_buy_aed,
        ROUND(
            SUM(CASE WHEN purchase_itemized_mt > 0 THEN purchase_itemized_mt * avg_purchase_aed_per_mt ELSE 0 END)
            / NULLIF(SUM(purchase_itemized_mt), 0),
            2
        ) AS weighted_buy_aed_per_mt,
        ROUND(SUM(sales_itemized_mt), 3) AS total_sell_mt,
        ROUND(SUM(sales_gross_line_aed), 2) AS total_sell_line_aed,
        ROUND(
            SUM(CASE WHEN sales_itemized_mt > 0 THEN sales_itemized_mt * avg_sales_aed_per_mt ELSE 0 END)
            / NULLIF(SUM(sales_itemized_mt), 0),
            2
        ) AS weighted_sell_aed_per_mt
    FROM vw_product_category_price_trends
    GROUP BY product_category
)
SELECT
    ROW_NUMBER() OVER (ORDER BY total_sell_line_aed DESC, product_category ASC) AS category_rank,
    product_category,
    total_buy_mt,
    total_buy_aed,
    weighted_buy_aed_per_mt,
    total_sell_mt,
    total_sell_line_aed,
    weighted_sell_aed_per_mt,
    ROUND(100.0 * total_sell_line_aed / NULLIF(SUM(total_sell_line_aed) OVER (), 0), 2) AS gross_line_revenue_share_pct
FROM cat_rollup
ORDER BY total_sell_line_aed DESC, product_category ASC;


-- ============================================================================
-- [Q21] AR COLLECTION & AP PAYMENT TIMING INTELLIGENCE
--       (Contractual Credit Tenor vs Actual Settlement Lag & Status Buckets)
-- ============================================================================
SELECT
    subledger,
    settlement_status,
    COUNT(*) AS line_count,
    ROUND(AVG(agreed_credit_days), 1) AS avg_agreed_credit_days,
    ROUND(AVG(actual_days_to_settle), 1) AS avg_actual_days_to_settle,
    ROUND(SUM(obligation_aed), 2) AS total_obligation_aed,
    ROUND(SUM(settled_aed), 2) AS total_settled_aed,
    ROUND(SUM(open_or_unposted_aed), 2) AS total_open_or_unposted_aed
FROM vw_ar_ap_settlement_and_timing
GROUP BY subledger, settlement_status
ORDER BY subledger, total_obligation_aed DESC, settlement_status;


-- ============================================================================
-- [Q22] FINANCIAL PERFORMANCE & ACCOUNTING GUARDRAIL SCORECARD
--       (Verified Ratios vs Guardrailed Unavailable GAAP Metrics)
-- ============================================================================
SELECT
    1 AS metric_order,
    'VERIFIED_EXPENSE_TO_REVENUE_PCT' AS metric_code,
    'Verified Operating Expense-to-Net-Revenue Ratio (%)' AS metric_label,
    'COMPUTABLE_PARTIAL_OPEX' AS availability_status,
    ROUND(
        100.0 * (SELECT SUM(total_verified_opex_aed) FROM vw_monthly_financial_timeseries)
        / NULLIF((SELECT SUM(total_net_revenue_aed) FROM vw_monthly_financial_timeseries), 0),
        2
    ) AS numeric_value,
    '%' AS unit,
    'Tracked OpEx / Net Sales; excludes unrecorded warehouse rent, depreciation & bank LC fees' AS accounting_note
UNION ALL
SELECT
    2,
    'VERIFIED_PROCUREMENT_TO_REVENUE_PCT',
    'Total Steel Procurement-to-Net-Revenue Ratio (%)',
    'COMPUTABLE_CASH_STOCK_BUILD',
    ROUND(
        100.0 * (SELECT SUM(total_procurement_aed) FROM vw_monthly_financial_timeseries)
        / NULLIF((SELECT SUM(total_net_revenue_aed) FROM vw_monthly_financial_timeseries), 0),
        2
    ),
    '%',
    'Exceeds 100% because Jan-26 received mill stock and Jun-26 open POs remain outside sold COGS'
UNION ALL
SELECT
    3,
    'RECORDED_2025_AR_POSTED_COLLECTION_PCT',
    '2025 Domestic AR Cash-Posted Collection Rate (%)',
    'COMPUTABLE_2025_SUBLEDGER_ONLY',
    ROUND(
        100.0 * (SELECT SUM(received_posted_aed) FROM receivables_2025)
        / NULLIF((SELECT SUM(billed_gross_tranche_aed) FROM receivables_2025), 0),
        2
    ),
    '%',
    'Posted receipts only; additional 50.8% of apparent unpaid 2025 AR sits in STATUS=1 unposted backlog'
UNION ALL
SELECT
    4,
    'COMPANY_WIDE_GROSS_PROFIT',
    'Company-Wide GAAP Gross Profit / Gross Margin',
    'UNAVAILABLE_MISSING_COGS_AND_CLOSING_STOCK',
    NULL,
    'AED',
    'Intentionally NULL: 77.5% of post-Jan-2026 domestic sales omit item/MT weights & closing yard count is absent'
UNION ALL
SELECT
    5,
    'COMPANY_WIDE_NET_PROFIT',
    'Company-Wide GAAP Net Profit',
    'UNAVAILABLE_MISSING_COGS_RENT_DEPR_BANK_FEES',
    NULL,
    'AED',
    'Intentionally NULL: Sales minus Purchases is never Net Profit without COGS and full accrual overheads'
UNION ALL
SELECT
    6,
    'COMPLETE_BALANCE_SHEET_WORKING_CAPITAL',
    'Complete GAAP Net Working Capital (Current Assets - Current Liabilities)',
    'UNAVAILABLE_PARTIAL_SUBLEDGERS',
    NULL,
    'AED',
    'Intentionally NULL: Cash balance, 2026 AR/AP ledgers, and live Sep-2026 domestic inventory count are outside workbook'
ORDER BY metric_order;
