-- ============================================================================
-- Deliverable 6: MySQL 8.0+ Business & Financial Performance SQL Analysis
-- Project: End-to-End Steel Company Business & Financial Performance Analytics
-- Database: steel_company_analytics (18 normalized 3NF tables)
-- ============================================================================
-- SQL Constructs Demonstrated:
--   * SELECT, WHERE, ORDER BY, DISTINCT, LIMIT
--   * GROUP BY and HAVING
--   * Verified INNER JOIN and LEFT JOIN (3NF fan-out-safe header/CTE joins)
--   * CASE expressions (accounting treatment, partial-month flags, Pareto tiers)
--   * Subqueries (scalar & derived tables) and Common Table Expressions (WITH)
--   * Window Functions: LAG(), SUM() OVER (), DENSE_RANK() OVER ()
--   * Aggregate Functions: SUM(), COUNT(), AVG(), MIN(), MAX(), ROUND()
--
-- Governance Rules Enforced:
--   1. Only verified Primary/Foreign Key relationships are joined.
--   2. Multi-child tables (lines, credit notes, payments) are pre-aggregated in
--      CTEs before joining across sibling tables to guarantee zero M-to-N fan-out.
--   3. Sales minus Purchases is NEVER reported as Gross or Net Profit because
--      closing inventory (Jan-2026 physical stock snapshot + open orders), warehouse
--      rent, depreciation, and bank/FX charges are outside the workbook scope.
--   4. All counterparty, payroll, and payment identifiers remain anonymized.
-- ============================================================================

USE steel_company_analytics;

-- ============================================================================
-- [Q01] EXECUTIVE KPI SCORECARD (All Supported Financial & Operational KPIs)
-- Purpose: Consolidated single-query executive summary of all 13 verified KPIs
--          across Mar 2025 - Sep 15, 2026, with explicit scope notes.
-- Constructs: Scalar subqueries, UNION ALL, CASE, aggregate SUM/COUNT/ROUND
-- ============================================================================
SELECT
    kpi_code,
    kpi_name,
    currency,
    amount,
    supporting_count,
    scope_and_limitation_note
FROM (
    SELECT
        1 AS sort_order,
        'KPI_01A' AS kpi_code,
        'Gross Domestic Revenue (Excl. VAT, Pre-Returns)' AS kpi_name,
        'AED' AS currency,
        ROUND(SUM(doc_net_aed), 2) AS amount,
        COUNT(*) AS supporting_count,
        '106 UAE Tax Invoices + 37 Aug-Sep 2026 Uninvoiced Delivery Notes (excludes 5% UAE VAT)' AS scope_and_limitation_note
    FROM domestic_sales_documents

    UNION ALL

    SELECT
        2 AS sort_order,
        'KPI_01B' AS kpi_code,
        'Domestic Sales Returns (Credit Notes Excl. VAT)' AS kpi_name,
        'AED' AS currency,
        ROUND(-SUM(net_credit_aed), 2) AS amount,
        COUNT(DISTINCT credit_note_no) AS supporting_count,
        '3 Jul-2026 Tax Credit Notes reversing SAL_INV_045, SAL_INV_055, and SAL_INV_082' AS scope_and_limitation_note
    FROM sales_credit_notes

    UNION ALL

    SELECT
        3 AS sort_order,
        'KPI_01C' AS kpi_code,
        'Export Sales Revenue (Zero-Rated KSA Overland)' AS kpi_name,
        'AED' AS currency,
        ROUND(SUM(invoice_net_aed), 2) AS amount,
        COUNT(*) AS supporting_count,
        '63 commercial invoices shipped to Riyadh, Saudi Arabia (0% zero-rated export VAT)' AS scope_and_limitation_note
    FROM export_invoices

    UNION ALL

    SELECT
        4 AS sort_order,
        'KPI_01_TOTAL' AS kpi_code,
        'Total Net Sales Revenue (Domestic Net + Export)' AS kpi_name,
        'AED' AS currency,
        ROUND(
            (SELECT SUM(doc_net_aed) FROM domestic_sales_documents)
            - (SELECT SUM(net_credit_aed) FROM sales_credit_notes)
            + (SELECT SUM(invoice_net_aed) FROM export_invoices),
            2
        ) AS amount,
        (SELECT COUNT(*) FROM domestic_sales_documents) + (SELECT COUNT(*) FROM export_invoices) AS supporting_count,
        'May 2025 - Sep 15, 2026 active net top-line revenue (excludes 5% UAE output VAT)' AS scope_and_limitation_note

    UNION ALL

    SELECT
        5 AS sort_order,
        'KPI_02A' AS kpi_code,
        'Net Domestic Steel Purchases (Excl. VAT, Net of CNs)' AS kpi_name,
        'AED' AS currency,
        ROUND(
            (SELECT SUM(invoice_net_aed) FROM purchase_invoices)
            - (SELECT SUM(net_credit_aed) FROM purchase_credit_notes),
            2
        ) AS amount,
        (SELECT COUNT(*) FROM purchase_invoices) AS supporting_count,
        '102 UAE supplier purchase invoices minus 5 supplier credit note lines (excl. 5% input VAT)' AS scope_and_limitation_note

    UNION ALL

    SELECT
        6 AS sort_order,
        'KPI_02B_USD' AS kpi_code,
        'Overseas Mill Import Shipments (CIF/CFR Value)' AS kpi_name,
        'USD' AS currency,
        ROUND(SUM(inv_value_usd), 2) AS amount,
        COUNT(*) AS supporting_count,
        '17 shipments across 12 contracts (China & India); AED equivalent computed dynamically @ 3.6725 peg' AS scope_and_limitation_note
    FROM import_shipments

    UNION ALL

    SELECT
        7 AS sort_order,
        'KPI_03A' AS kpi_code,
        'Direct Logistics, Slitting, Duty & Clearing OpEx' AS kpi_name,
        'AED' AS currency,
        ROUND(SUM(opex_net_aed), 2) AS amount,
        COUNT(*) AS supporting_count,
        'Excludes pass-through customs cargo principal and 6-ton pickup truck CapEx reclassified from Services' AS scope_and_limitation_note
    FROM service_lines
    WHERE opex_net_aed > 0

    UNION ALL

    SELECT
        8 AS sort_order,
        'KPI_03B' AS kpi_code,
        'General, Administrative, Payroll & Commission OpEx' AS kpi_name,
        'AED' AS currency,
        ROUND(SUM(amount_aed), 2) AS amount,
        COUNT(*) AS supporting_count,
        'Includes aggregated Payroll & Sales Commissions; excludes unrecorded office/yard rent & depreciation' AS scope_and_limitation_note
    FROM operating_expenses

    UNION ALL

    SELECT
        9 AS sort_order,
        'KPI_03_TOTAL' AS kpi_code,
        'Total Verified Operating Expenses (Direct + SG&A)' AS kpi_name,
        'AED' AS currency,
        ROUND(
            (SELECT SUM(opex_net_aed) FROM service_lines)
            + (SELECT SUM(amount_aed) FROM operating_expenses),
            2
        ) AS amount,
        (SELECT COUNT(*) FROM service_lines WHERE opex_net_aed > 0) + (SELECT COUNT(*) FROM operating_expenses) AS supporting_count,
        '3.85% of Total Net Revenue; partial OpEx (rent, utilities, depreciation, bank fees not in workbook)' AS scope_and_limitation_note

    UNION ALL

    SELECT
        10 AS sort_order,
        'KPI_10' AS kpi_code,
        'Customer Payments Received (Cash-Posted 2025 AR)' AS kpi_name,
        'AED' AS currency,
        ROUND(SUM(received_posted_aed), 2) AS amount,
        SUM(CASE WHEN received_posted_aed > 0 THEN 1 ELSE 0 END) AS supporting_count,
        'Covers 2025 domestic invoices only; 2026 AR sub-ledger not present in source workbook' AS scope_and_limitation_note
    FROM receivables_2025

    UNION ALL

    SELECT
        11 AS sort_order,
        'KPI_11' AS kpi_code,
        'Verified Payments Made (2025 AP + Import Wires + Paid SG&A)' AS kpi_name,
        'AED' AS currency,
        ROUND(
            (SELECT SUM(paid_reconciled_aed) FROM payables_2025)
            + (SELECT SUM(payment_aed_peg) FROM import_payments)
            + (SELECT SUM(amount_aed) FROM operating_expenses WHERE payment_status = 'PAID'),
            2
        ) AS amount,
        (SELECT SUM(CASE WHEN paid_reconciled_aed > 0 THEN 1 ELSE 0 END) FROM payables_2025)
            + (SELECT COUNT(*) FROM import_payments)
            + (SELECT COUNT(*) FROM operating_expenses WHERE payment_status = 'PAID') AS supporting_count,
        'Combined 2025 domestic AP payments + overseas mill USD wires (@ 3.6725 peg) + paid SG&A expenses' AS scope_and_limitation_note

    UNION ALL

    SELECT
        12 AS sort_order,
        'KPI_12' AS kpi_code,
        'Outstanding 2025 Customer Receivables (Unposted Balance)' AS kpi_name,
        'AED' AS currency,
        ROUND(SUM(billed_gross_tranche_aed - received_posted_aed), 2) AS amount,
        SUM(CASE WHEN billed_gross_tranche_aed > received_posted_aed THEN 1 ELSE 0 END) AS supporting_count,
        'Includes Open Unpaid + PDC in Hand + Marked Paid (Unposted Amount) net of minor customer credit offset' AS scope_and_limitation_note
    FROM receivables_2025

    UNION ALL

    SELECT
        13 AS sort_order,
        'KPI_13' AS kpi_code,
        'Outstanding Supplier Payables (2025 AP + Open Import Contracts)' AS kpi_name,
        'AED' AS currency,
        ROUND(
            (SELECT SUM(invoice_balance_reconciled_aed) FROM payables_2025)
            + (
                (SELECT SUM(contract_value_aed_peg) FROM import_contracts)
                - (SELECT SUM(payment_aed_peg) FROM import_payments)
            ),
            2
        ) AS amount,
        (SELECT SUM(CASE WHEN invoice_balance_reconciled_aed > 0 THEN 1 ELSE 0 END) FROM payables_2025) + 2 AS supporting_count,
        'Combined 2025 domestic AP + net unpaid balance on Jun-2026 overseas mill contracts (AED @ 3.6725 peg)' AS scope_and_limitation_note
) AS scorecard
ORDER BY sort_order;


-- ============================================================================
-- [Q02] MONTHLY & YEARLY SALES TRENDS WITH MoM GROWTH & YTD RUNNING TOTALS
-- Topic 1: Monthly and yearly sales (Domestic INV + DN - CN PRIME + Export)
-- Constructs: Multi-CTE pipeline, UNION ALL, CASE, GROUP BY, Window Functions
--             LAG() OVER () and SUM() OVER (PARTITION BY ...)
-- ============================================================================
WITH sales_events AS (
    -- 1. Domestic Tax Invoices & Aug-Sep 2026 Delivery Notes
    SELECT
        reporting_month,
        CASE WHEN document_type = 'TAX_INVOICE' THEN doc_net_aed ELSE 0.00 END AS dom_tax_inv_net_aed,
        CASE WHEN document_type = 'DELIVERY_NOTE' THEN doc_net_aed ELSE 0.00 END AS dom_dn_net_aed,
        0.00 AS dom_cn_net_aed,
        0.00 AS export_net_aed,
        1 AS doc_count
    FROM domestic_sales_documents

    UNION ALL

    -- 2. Deduct Customer Tax Credit Notes in the month issued (Jul 2026)
    SELECT
        reporting_month,
        0.00 AS dom_tax_inv_net_aed,
        0.00 AS dom_dn_net_aed,
        net_credit_aed AS dom_cn_net_aed,
        0.00 AS export_net_aed,
        0 AS doc_count
    FROM sales_credit_notes

    UNION ALL

    -- 3. Zero-Rated Export Commercial Invoices to Saudi Arabia
    SELECT
        reporting_month,
        0.00 AS dom_tax_inv_net_aed,
        0.00 AS dom_dn_net_aed,
        0.00 AS dom_cn_net_aed,
        invoice_net_aed AS export_net_aed,
        1 AS doc_count
    FROM export_invoices
),
monthly_sales AS (
    SELECT
        DATE_FORMAT(reporting_month, '%Y-%m') AS sales_month,
        YEAR(reporting_month) AS sales_year,
        SUM(doc_count) AS active_billing_docs,
        ROUND(SUM(dom_tax_inv_net_aed), 2) AS domestic_invoice_aed,
        ROUND(SUM(dom_dn_net_aed), 2) AS domestic_delivery_note_aed,
        ROUND(SUM(dom_cn_net_aed), 2) AS sales_returns_cn_aed,
        ROUND(SUM(dom_tax_inv_net_aed + dom_dn_net_aed - dom_cn_net_aed), 2) AS net_domestic_revenue_aed,
        ROUND(SUM(export_net_aed), 2) AS export_revenue_aed,
        ROUND(SUM(dom_tax_inv_net_aed + dom_dn_net_aed - dom_cn_net_aed + export_net_aed), 2) AS total_net_revenue_aed
    FROM sales_events
    GROUP BY DATE_FORMAT(reporting_month, '%Y-%m'), YEAR(reporting_month)
)
SELECT
    sales_month,
    sales_year,
    active_billing_docs,
    domestic_invoice_aed,
    domestic_delivery_note_aed,
    sales_returns_cn_aed,
    net_domestic_revenue_aed,
    export_revenue_aed,
    total_net_revenue_aed,
    ROUND(
        100.0 * export_revenue_aed / NULLIF(total_net_revenue_aed, 0),
        2
    ) AS export_share_pct,
    ROUND(
        total_net_revenue_aed - LAG(total_net_revenue_aed) OVER (ORDER BY sales_month),
        2
    ) AS mom_revenue_change_aed,
    ROUND(
        100.0 * (total_net_revenue_aed - LAG(total_net_revenue_aed) OVER (ORDER BY sales_month))
        / NULLIF(LAG(total_net_revenue_aed) OVER (ORDER BY sales_month), 0),
        2
    ) AS mom_growth_pct,
    ROUND(
        SUM(total_net_revenue_aed) OVER (
            PARTITION BY sales_year
            ORDER BY sales_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    ) AS ytd_cumulative_revenue_aed,
    CASE
        WHEN sales_month = '2026-09' THEN 'PARTIAL_MONTH (15 days ended 2026-09-15; exclude from full-month MoM)'
        WHEN domestic_delivery_note_aed > 0 AND domestic_invoice_aed = 0 THEN 'DELIVERY_NOTE_BILLING_REGIME'
        ELSE 'FULL_OPERATING_MONTH'
    END AS period_completeness_flag
FROM monthly_sales
ORDER BY sales_month;


-- ============================================================================
-- [Q03] YEARLY SALES SUMMARY BY REVENUE STREAM (2025 vs 2026 YTD)
-- Topic 1b: Yearly sales rollup comparing channel mix and average ticket size
-- Constructs: CTE, UNION ALL, GROUP BY, ROUND, NULLIF
-- ============================================================================
WITH stream_rows AS (
    SELECT
        YEAR(inv_date) AS sales_year,
        CASE
            WHEN document_type = 'TAX_INVOICE' THEN '1. UAE Domestic Tax Invoices'
            ELSE '2. UAE Domestic Delivery Notes (Uninvoiced)'
        END AS revenue_stream,
        COUNT(*) AS document_count,
        ROUND(SUM(COALESCE(total_qty_mt_clean, 0)), 3) AS known_tonnage_mt,
        ROUND(SUM(doc_net_aed), 2) AS net_revenue_aed,
        ROUND(SUM(doc_vat_aed), 2) AS output_vat_aed,
        ROUND(SUM(doc_gross_aed), 2) AS gross_billed_aed
    FROM domestic_sales_documents
    GROUP BY
        YEAR(inv_date),
        CASE
            WHEN document_type = 'TAX_INVOICE' THEN '1. UAE Domestic Tax Invoices'
            ELSE '2. UAE Domestic Delivery Notes (Uninvoiced)'
        END

    UNION ALL

    SELECT
        YEAR(cn_date) AS sales_year,
        '3. Less: UAE Customer Credit Notes (Returns)' AS revenue_stream,
        COUNT(DISTINCT credit_note_no) AS document_count,
        0.000 AS known_tonnage_mt,
        ROUND(-SUM(net_credit_aed), 2) AS net_revenue_aed,
        ROUND(-SUM(vat_credit_aed), 2) AS output_vat_aed,
        ROUND(-SUM(gross_credit_aed), 2) AS gross_billed_aed
    FROM sales_credit_notes
    GROUP BY YEAR(cn_date)

    UNION ALL

    SELECT
        YEAR(inv_date) AS sales_year,
        '4. KSA Overland Exports (Zero-Rated)' AS revenue_stream,
        COUNT(*) AS document_count,
        ROUND(SUM(total_qty_mt_clean), 3) AS known_tonnage_mt,
        ROUND(SUM(invoice_net_aed), 2) AS net_revenue_aed,
        0.00 AS output_vat_aed,
        ROUND(SUM(invoice_net_aed), 2) AS gross_billed_aed
    FROM export_invoices
    GROUP BY YEAR(inv_date)
)
SELECT
    sales_year,
    revenue_stream,
    document_count,
    known_tonnage_mt,
    net_revenue_aed,
    output_vat_aed,
    gross_billed_aed,
    ROUND(
        100.0 * net_revenue_aed / SUM(net_revenue_aed) OVER (PARTITION BY sales_year),
        2
    ) AS share_of_year_net_revenue_pct
FROM stream_rows
ORDER BY sales_year, revenue_stream;


-- ============================================================================
-- [Q04] MONTHLY PROCUREMENT TRENDS: DOMESTIC PURCHASES vs OVERSEAS MILL IMPORTS
-- Topic 2: Purchase trends across UAE stockists (AED) and Foreign Mills (USD/AED)
-- Constructs: Multi-CTE calendar spine, LEFT JOIN, COALESCE, Window cumulative SUM
-- ============================================================================
WITH domestic_pur_monthly AS (
    SELECT
        reporting_month,
        SUM(inv_cnt) AS domestic_inv_count,
        ROUND(SUM(known_mt), 3) AS domestic_known_mt,
        ROUND(SUM(gross_pur_net_aed), 2) AS domestic_gross_pur_net_aed,
        ROUND(SUM(cn_net_aed), 2) AS supplier_cn_net_aed,
        ROUND(SUM(gross_pur_net_aed - cn_net_aed), 2) AS net_domestic_purchases_aed
    FROM (
        SELECT
            reporting_month,
            COUNT(*) AS inv_cnt,
            SUM(COALESCE(total_qty_mt, 0)) AS known_mt,
            SUM(invoice_net_aed) AS gross_pur_net_aed,
            0.00 AS cn_net_aed
        FROM purchase_invoices
        GROUP BY reporting_month

        UNION ALL

        SELECT
            reporting_month,
            0 AS inv_cnt,
            -SUM(qty_mt) AS known_mt,
            0.00 AS gross_pur_net_aed,
            SUM(net_credit_aed) AS cn_net_aed
        FROM purchase_credit_notes
        GROUP BY reporting_month
    ) AS dom_events
    GROUP BY reporting_month
),
import_ship_monthly AS (
    SELECT
        reporting_month,
        COUNT(*) AS import_shipment_count,
        ROUND(SUM(COALESCE(qty_mt, 0)), 3) AS import_tonnage_mt,
        ROUND(SUM(inv_value_usd), 2) AS import_value_usd,
        ROUND(SUM(inv_value_aed_peg), 2) AS import_value_aed_peg
    FROM import_shipments
    GROUP BY reporting_month
),
procurement_months AS (
    SELECT reporting_month FROM domestic_pur_monthly
    UNION
    SELECT reporting_month FROM import_ship_monthly
)
SELECT
    DATE_FORMAT(m.reporting_month, '%Y-%m') AS procurement_month,
    YEAR(m.reporting_month) AS procurement_year,
    COALESCE(d.domestic_inv_count, 0) AS domestic_inv_count,
    COALESCE(d.domestic_known_mt, 0.000) AS domestic_known_mt,
    COALESCE(d.net_domestic_purchases_aed, 0.00) AS net_domestic_purchases_aed,
    COALESCE(i.import_shipment_count, 0) AS import_shipment_count,
    COALESCE(i.import_tonnage_mt, 0.000) AS import_tonnage_mt,
    COALESCE(i.import_value_usd, 0.00) AS import_value_usd,
    COALESCE(i.import_value_aed_peg, 0.00) AS import_value_aed_peg,
    ROUND(
        COALESCE(d.net_domestic_purchases_aed, 0.00) + COALESCE(i.import_value_aed_peg, 0.00),
        2
    ) AS combined_procurement_aed,
    ROUND(
        100.0 * COALESCE(i.import_value_aed_peg, 0.00)
        / NULLIF(COALESCE(d.net_domestic_purchases_aed, 0.00) + COALESCE(i.import_value_aed_peg, 0.00), 0),
        2
    ) AS import_share_of_month_pct,
    ROUND(
        SUM(COALESCE(d.net_domestic_purchases_aed, 0.00) + COALESCE(i.import_value_aed_peg, 0.00))
        OVER (ORDER BY m.reporting_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        2
    ) AS cumulative_procurement_aed
FROM procurement_months AS m
LEFT JOIN domestic_pur_monthly AS d
    ON m.reporting_month = d.reporting_month
LEFT JOIN import_ship_monthly AS i
    ON m.reporting_month = i.reporting_month
ORDER BY m.reporting_month;


-- ============================================================================
-- [Q05] CUSTOMER REVENUE CONCENTRATION, PARETO (80/20) TIERS & DUAL-ROLE FLAG
-- Topic 3: Revenue by customer across Domestic (Net of CN) & Export Channels
-- Constructs: Pre-aggregated CTEs (prevents fan-out!), INNER JOIN dim_counterparties,
--             GROUP BY, HAVING, DENSE_RANK() OVER (), cumulative SUM() OVER (), CASE
-- ============================================================================
WITH dom_sales_by_customer AS (
    SELECT
        customer_party_id,
        COUNT(*) AS dom_doc_count,
        SUM(doc_net_aed) AS dom_gross_sales_net_aed
    FROM domestic_sales_documents
    GROUP BY customer_party_id
),
dom_cn_by_customer AS (
    SELECT
        customer_party_id,
        COUNT(DISTINCT credit_note_no) AS cn_count,
        SUM(net_credit_aed) AS dom_returns_net_aed
    FROM sales_credit_notes
    GROUP BY customer_party_id
),
export_sales_by_customer AS (
    SELECT
        customer_party_id,
        COUNT(*) AS export_inv_count,
        SUM(total_qty_mt_clean) AS export_mt,
        SUM(invoice_net_aed) AS export_sales_net_aed
    FROM export_invoices
    GROUP BY customer_party_id
),
customer_combined AS (
    SELECT
        p.party_id,
        p.country,
        COALESCE(p.uae_emirate, 'Riyadh (KSA)') AS market_region,
        p.is_dual_role_trader,
        COALESCE(ds.dom_doc_count, 0) AS domestic_docs,
        COALESCE(ex.export_inv_count, 0) AS export_invoices,
        ROUND(COALESCE(ds.dom_gross_sales_net_aed, 0.00) - COALESCE(cn.dom_returns_net_aed, 0.00), 2) AS net_domestic_aed,
        ROUND(COALESCE(ex.export_sales_net_aed, 0.00), 2) AS export_aed,
        ROUND(
            COALESCE(ds.dom_gross_sales_net_aed, 0.00)
            - COALESCE(cn.dom_returns_net_aed, 0.00)
            + COALESCE(ex.export_sales_net_aed, 0.00),
            2
        ) AS total_net_revenue_aed
    FROM dim_counterparties AS p
    LEFT JOIN dom_sales_by_customer AS ds
        ON p.party_id = ds.customer_party_id
    LEFT JOIN dom_cn_by_customer AS cn
        ON p.party_id = cn.customer_party_id
    LEFT JOIN export_sales_by_customer AS ex
        ON p.party_id = ex.customer_party_id
    WHERE p.is_customer = 1
    GROUP BY
        p.party_id,
        p.country,
        COALESCE(p.uae_emirate, 'Riyadh (KSA)'),
        p.is_dual_role_trader,
        ds.dom_doc_count,
        ex.export_inv_count,
        ds.dom_gross_sales_net_aed,
        cn.dom_returns_net_aed,
        ex.export_sales_net_aed
    HAVING ROUND(
        COALESCE(ds.dom_gross_sales_net_aed, 0.00)
        - COALESCE(cn.dom_returns_net_aed, 0.00)
        + COALESCE(ex.export_sales_net_aed, 0.00),
        2
    ) > 0
),
ranked_customers AS (
    SELECT
        DENSE_RANK() OVER (ORDER BY total_net_revenue_aed DESC) AS revenue_rank,
        party_id,
        country,
        market_region,
        CASE WHEN is_dual_role_trader = 1 THEN 'DUAL_CUSTOMER_SUPPLIER' ELSE 'CUSTOMER_ONLY' END AS trading_relationship,
        domestic_docs,
        export_invoices,
        net_domestic_aed,
        export_aed,
        total_net_revenue_aed,
        ROUND(
            100.0 * total_net_revenue_aed / SUM(total_net_revenue_aed) OVER (),
            2
        ) AS revenue_share_pct,
        ROUND(
            100.0 * SUM(total_net_revenue_aed) OVER (
                ORDER BY total_net_revenue_aed DESC, party_id ASC
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) / SUM(total_net_revenue_aed) OVER (),
            2
        ) AS cumulative_share_pct
    FROM customer_combined
)
SELECT
    revenue_rank,
    party_id,
    country,
    market_region,
    trading_relationship,
    domestic_docs,
    export_invoices,
    net_domestic_aed,
    export_aed,
    total_net_revenue_aed,
    revenue_share_pct,
    cumulative_share_pct,
    CASE
        WHEN cumulative_share_pct <= 80.00 OR revenue_rank <= 8 THEN 'Tier A: Core Revenue Drivers (~80% Pareto)'
        WHEN cumulative_share_pct <= 95.00 THEN 'Tier B: Mid-Tier Accounts (80%-95%)'
        ELSE 'Tier C: Tail Accounts (Bottom 5%)'
    END AS pareto_segment
FROM ranked_customers
ORDER BY revenue_rank, party_id;


-- ============================================================================
-- [Q06] SALES BY PRODUCT CATEGORY & REALIZED UNIT PRICE (AED / MT)
-- Topic 4: Sales by product across Domestic & Export channels, separating
--          itemized steel lines from Feb-Sep 2026 summary-only invoices
-- Constructs: CTE, UNION ALL, CASE, NULLIF weighted-average pricing, Window %
-- ============================================================================
WITH combined_product_lines AS (
    SELECT
        'UAE Domestic' AS sales_channel,
        product_category,
        qty_pcs,
        qty_mt_clean,
        net_amount_aed
    FROM domestic_sales_lines

    UNION ALL

    SELECT
        'KSA Export' AS sales_channel,
        product_category,
        qty_pcs,
        qty_mt_clean,
        net_amount_aed
    FROM export_lines
)
SELECT
    sales_channel,
    product_category,
    CASE
        WHEN product_category = 'Unspecified (Invoice Summary)' THEN 'SUMMARY_ONLY_NO_LINE_WEIGHT'
        WHEN product_category = 'Transport & Handling Recharge' THEN 'ANCILLARY_RECHARGE'
        ELSE 'ITEMIZED_STEEL_PRODUCT'
    END AS granularity_class,
    COUNT(*) AS line_count,
    COALESCE(SUM(qty_pcs), 0) AS total_pieces,
    ROUND(COALESCE(SUM(qty_mt_clean), 0), 3) AS known_tonnage_mt,
    ROUND(SUM(net_amount_aed), 2) AS gross_line_revenue_aed,
    ROUND(
        100.0 * SUM(net_amount_aed) / SUM(SUM(net_amount_aed)) OVER (PARTITION BY sales_channel),
        2
    ) AS channel_revenue_share_pct,
    ROUND(
        SUM(CASE WHEN qty_mt_clean > 0 THEN net_amount_aed ELSE 0 END)
        / NULLIF(SUM(CASE WHEN qty_mt_clean > 0 THEN qty_mt_clean ELSE 0 END), 0),
        2
    ) AS weighted_avg_price_per_mt_aed
FROM combined_product_lines
GROUP BY
    sales_channel,
    product_category,
    CASE
        WHEN product_category = 'Unspecified (Invoice Summary)' THEN 'SUMMARY_ONLY_NO_LINE_WEIGHT'
        WHEN product_category = 'Transport & Handling Recharge' THEN 'ANCILLARY_RECHARGE'
        ELSE 'ITEMIZED_STEEL_PRODUCT'
    END
ORDER BY sales_channel, gross_line_revenue_aed DESC;


-- ============================================================================
-- [Q07] SUPPLIER PURCHASE PERFORMANCE (DOMESTIC STOCKISTS & OVERSEAS MILLS)
-- Topic 5: Supplier ranking, net purchase spend, returns rate, and credit days
-- Constructs: Pre-aggregated CTEs, INNER/LEFT JOIN, HAVING (>= AED 100k),
--             DENSE_RANK() OVER (), Window share %
-- ============================================================================
WITH dom_pur_by_supplier AS (
    SELECT
        supplier_party_id,
        COUNT(*) AS invoice_count,
        SUM(COALESCE(total_qty_mt, 0)) AS known_mt,
        SUM(invoice_net_aed) AS gross_purchase_net_aed
    FROM purchase_invoices
    GROUP BY supplier_party_id
),
dom_cn_by_supplier AS (
    SELECT
        supplier_party_id,
        COUNT(DISTINCT credit_note_no) AS cn_count,
        SUM(qty_mt) AS returned_mt,
        SUM(net_credit_aed) AS cn_net_aed
    FROM purchase_credit_notes
    GROUP BY supplier_party_id
),
ap_terms_by_supplier AS (
    SELECT
        supplier_party_id,
        ROUND(AVG(pdc_credit_days), 1) AS avg_2025_pdc_credit_days
    FROM payables_2025
    WHERE source_ledger = 'PURCHASE'
    GROUP BY supplier_party_id
),
imp_by_supplier AS (
    SELECT
        supplier_party_id,
        COUNT(*) AS shipment_count,
        SUM(COALESCE(qty_mt, 0)) AS import_mt,
        SUM(inv_value_usd) AS import_usd,
        SUM(inv_value_aed_peg) AS import_aed_peg
    FROM import_shipments
    GROUP BY supplier_party_id
),
all_steel_suppliers AS (
    -- Domestic UAE Stockist Suppliers
    SELECT
        p.party_id,
        'Domestic Stockist (UAE)' AS supplier_channel,
        p.country,
        COALESCE(p.uae_emirate, 'UAE') AS origin_region,
        p.is_dual_role_trader,
        dp.invoice_count AS order_or_shipment_count,
        ROUND(dp.known_mt - COALESCE(dc.returned_mt, 0), 3) AS net_known_mt,
        ROUND(dp.gross_purchase_net_aed, 2) AS gross_spend_aed,
        ROUND(COALESCE(dc.cn_net_aed, 0.00), 2) AS credit_note_returns_aed,
        ROUND(dp.gross_purchase_net_aed - COALESCE(dc.cn_net_aed, 0.00), 2) AS net_spend_aed,
        t.avg_2025_pdc_credit_days
    FROM dom_pur_by_supplier AS dp
    INNER JOIN dim_counterparties AS p
        ON dp.supplier_party_id = p.party_id
    LEFT JOIN dom_cn_by_supplier AS dc
        ON dp.supplier_party_id = dc.supplier_party_id
    LEFT JOIN ap_terms_by_supplier AS t
        ON dp.supplier_party_id = t.supplier_party_id

    UNION ALL

    -- Overseas Mill & Equipment Suppliers
    SELECT
        p.party_id,
        'Overseas Direct Import' AS supplier_channel,
        p.country,
        p.country AS origin_region,
        p.is_dual_role_trader,
        im.shipment_count AS order_or_shipment_count,
        ROUND(im.import_mt, 3) AS net_known_mt,
        ROUND(im.import_aed_peg, 2) AS gross_spend_aed,
        0.00 AS credit_note_returns_aed,
        ROUND(im.import_aed_peg, 2) AS net_spend_aed,
        NULL AS avg_2025_pdc_credit_days
    FROM imp_by_supplier AS im
    INNER JOIN dim_counterparties AS p
        ON im.supplier_party_id = p.party_id
)
SELECT
    DENSE_RANK() OVER (ORDER BY net_spend_aed DESC) AS overall_supplier_rank,
    DENSE_RANK() OVER (PARTITION BY supplier_channel ORDER BY net_spend_aed DESC) AS channel_rank,
    party_id,
    supplier_channel,
    origin_region,
    CASE WHEN is_dual_role_trader = 1 THEN 'YES' ELSE 'NO' END AS dual_role_trader,
    order_or_shipment_count,
    net_known_mt,
    gross_spend_aed,
    credit_note_returns_aed,
    net_spend_aed,
    ROUND(net_spend_aed / NULLIF(order_or_shipment_count, 0), 2) AS avg_order_value_aed,
    ROUND(100.0 * credit_note_returns_aed / NULLIF(gross_spend_aed, 0), 2) AS return_rate_pct,
    ROUND(100.0 * net_spend_aed / SUM(net_spend_aed) OVER (), 2) AS total_procurement_share_pct,
    avg_2025_pdc_credit_days
FROM all_steel_suppliers
WHERE net_spend_aed >= 100000.00
ORDER BY overall_supplier_rank;


-- ============================================================================
-- [Q08] MONTHLY OPERATING EXPENSES & SERVICES ACCOUNTING RECLASSIFICATION
-- Topic 6: Monthly operating expenses (SG&A/Payroll + True Direct Logistics OpEx)
--          while isolating pass-through cargo customs base & pickup truck CapEx
-- Constructs: CTEs, UNION ALL, CASE pivot by category, Window running total
-- ============================================================================
WITH combined_cost_lines AS (
    -- SG&A, Aggregated Payroll & Sales Commissions (`Expenses` sheet)
    SELECT
        reporting_month,
        'SG&A_AND_PAYROLL' AS cost_pool,
        expense_category AS cost_category,
        amount_aed AS true_opex_aed,
        0.00 AS passthrough_cargo_base_aed,
        0.00 AS capex_fixed_asset_aed
    FROM operating_expenses

    UNION ALL

    -- Logistics, Slitting, Duty, Clearing & CapEx (`Services` sheet)
    SELECT
        reporting_month,
        'SERVICES_AND_LOGISTICS' AS cost_pool,
        service_category AS cost_category,
        opex_net_aed AS true_opex_aed,
        passthrough_cargo_base_aed,
        capex_net_aed AS capex_fixed_asset_aed
    FROM service_lines
)
SELECT
    DATE_FORMAT(reporting_month, '%Y-%m') AS expense_month,
    YEAR(reporting_month) AS expense_year,
    ROUND(SUM(CASE WHEN cost_category = 'Payroll & Salaries' THEN true_opex_aed ELSE 0 END), 2) AS payroll_salaries_aed,
    ROUND(SUM(CASE WHEN cost_category = 'Sales Commissions' THEN true_opex_aed ELSE 0 END), 2) AS sales_commissions_aed,
    ROUND(SUM(CASE WHEN cost_pool = 'SG&A_AND_PAYROLL'
                    AND cost_category NOT IN ('Payroll & Salaries', 'Sales Commissions')
                   THEN true_opex_aed ELSE 0 END), 2) AS admin_regulatory_pro_aed,
    ROUND(SUM(CASE WHEN cost_pool = 'SERVICES_AND_LOGISTICS' THEN true_opex_aed ELSE 0 END), 2) AS direct_logistics_clearing_opex_aed,
    ROUND(SUM(true_opex_aed), 2) AS total_true_opex_aed,
    ROUND(SUM(passthrough_cargo_base_aed), 2) AS memo_excluded_cargo_base_aed,
    ROUND(SUM(capex_fixed_asset_aed), 2) AS memo_excluded_vehicle_capex_aed,
    ROUND(
        SUM(SUM(true_opex_aed)) OVER (ORDER BY reporting_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        2
    ) AS cumulative_true_opex_aed
FROM combined_cost_lines
GROUP BY reporting_month, DATE_FORMAT(reporting_month, '%Y-%m'), YEAR(reporting_month)
ORDER BY reporting_month;


-- ============================================================================
-- [Q09] CROSS-BORDER TRADE ANALYSIS: MONTHLY IMPORTS vs EXPORTS & STOCK STATUS
-- Topic 7a: Monthly Import (China/India -> UAE) vs Export (UAE -> Riyadh, KSA)
-- Constructs: CTEs, UNION calendar spine, LEFT JOIN, unit-value realization
-- ============================================================================
WITH imp_monthly AS (
    SELECT
        reporting_month,
        COUNT(*) AS import_shipments,
        ROUND(SUM(COALESCE(qty_mt, 0)), 3) AS import_mt,
        ROUND(SUM(inv_value_usd), 2) AS import_usd,
        ROUND(SUM(inv_value_aed_peg), 2) AS import_aed_peg,
        ROUND(
            SUM(CASE WHEN qty_mt > 0 THEN inv_value_aed_peg ELSE 0 END)
            / NULLIF(SUM(CASE WHEN qty_mt > 0 THEN qty_mt ELSE 0 END), 0),
            2
        ) AS avg_import_cif_aed_per_mt
    FROM import_shipments
    GROUP BY reporting_month
),
exp_monthly AS (
    SELECT
        reporting_month,
        COUNT(*) AS export_invoices,
        ROUND(SUM(total_qty_mt_clean), 3) AS export_mt,
        ROUND(SUM(invoice_net_aed), 2) AS export_aed,
        ROUND(SUM(invoice_net_aed) / NULLIF(SUM(total_qty_mt_clean), 0), 2) AS avg_export_fob_aed_per_mt
    FROM export_invoices
    GROUP BY reporting_month
),
trade_months AS (
    SELECT reporting_month FROM imp_monthly
    UNION
    SELECT reporting_month FROM exp_monthly
)
SELECT
    DATE_FORMAT(tm.reporting_month, '%Y-%m') AS trade_month,
    COALESCE(im.import_shipments, 0) AS import_shipments,
    COALESCE(im.import_mt, 0.000) AS import_mt,
    COALESCE(im.import_usd, 0.00) AS import_usd,
    COALESCE(im.import_aed_peg, 0.00) AS import_aed_peg,
    im.avg_import_cif_aed_per_mt,
    COALESCE(ex.export_invoices, 0) AS export_invoices_ksa,
    COALESCE(ex.export_mt, 0.000) AS export_mt_ksa,
    COALESCE(ex.export_aed, 0.00) AS export_aed_ksa,
    ex.avg_export_fob_aed_per_mt,
    ROUND(COALESCE(ex.export_aed, 0.00) - COALESCE(im.import_aed_peg, 0.00), 2) AS net_monthly_cross_border_aed
FROM trade_months AS tm
LEFT JOIN imp_monthly AS im
    ON tm.reporting_month = im.reporting_month
LEFT JOIN exp_monthly AS ex
    ON tm.reporting_month = ex.reporting_month
ORDER BY tm.reporting_month;


-- ============================================================================
-- [Q09B] IMPORT CARGO ORIGIN & INVENTORY DISPOSITION BREAKDOWN
-- Topic 7b: Origin country, product family, and stock disposition (`SOLD` vs
--           `IN STOCK JAN-26` vs `OPEN_ORDER`), proving why closing inventory
--           cannot be assumed zero when evaluating profitability.
-- Constructs: GROUP BY, COALESCE, Window share %
-- ============================================================================
SELECT
    origin_country,
    stock_disposition_tag,
    cargo_status,
    COUNT(*) AS shipment_count,
    ROUND(COALESCE(SUM(qty_mt), 0), 3) AS total_tonnage_mt,
    ROUND(SUM(inv_value_usd), 2) AS total_cif_usd,
    ROUND(SUM(inv_value_aed_peg), 2) AS total_cif_aed_peg,
    ROUND(
        SUM(CASE WHEN qty_mt > 0 THEN inv_value_usd ELSE 0 END)
        / NULLIF(SUM(CASE WHEN qty_mt > 0 THEN qty_mt ELSE 0 END), 0),
        2
    ) AS weighted_avg_usd_per_mt,
    ROUND(100.0 * SUM(inv_value_usd) / SUM(SUM(inv_value_usd)) OVER (), 2) AS share_of_import_value_pct
FROM import_shipments
GROUP BY origin_country, stock_disposition_tag, cargo_status
ORDER BY total_cif_usd DESC;


-- ============================================================================
-- [Q10] PAYMENTS RECEIVED & PAYMENTS MADE BY LEDGER AND PAYMENT METHOD
-- Topic 8: Cash settlement methods across 2025 AR, 2025 AP, Import USD Wires,
--          and SG&A Operating Expenses
-- Constructs: UNION ALL, CASE, GROUP BY, Window share within direction
-- ============================================================================
WITH payment_flows AS (
    -- 1. Customer Payments Received (2025 Domestic AR Sub-Ledger)
    SELECT
        'INFLOW (Customer Receipts)' AS flow_direction,
        '2025 Domestic Accounts Receivable' AS source_subledger,
        CASE
            WHEN cheque_token IS NOT NULL THEN 'Customer Cheque / PDC'
            ELSE 'Direct Receipt / Unspecified'
        END AS settlement_method,
        reconciled_collection_status AS settlement_status,
        COUNT(*) AS record_count,
        ROUND(SUM(billed_gross_tranche_aed), 2) AS gross_obligation_aed,
        ROUND(SUM(received_posted_aed), 2) AS cash_settled_aed,
        ROUND(SUM(billed_gross_tranche_aed - received_posted_aed), 2) AS unsettled_or_unposted_aed
    FROM receivables_2025
    GROUP BY
        CASE
            WHEN cheque_token IS NOT NULL THEN 'Customer Cheque / PDC'
            ELSE 'Direct Receipt / Unspecified'
        END,
        reconciled_collection_status

    UNION ALL

    -- 2. Domestic Supplier & Service Vendor Payments Made (2025 AP Sub-Ledger)
    SELECT
        'OUTFLOW (Supplier & Vendor)' AS flow_direction,
        CONCAT('2025 AP - ', source_ledger) AS source_subledger,
        payment_method AS settlement_method,
        reconciled_payment_status AS settlement_status,
        COUNT(*) AS record_count,
        ROUND(SUM(billed_net_of_cn_aed), 2) AS gross_obligation_aed,
        ROUND(SUM(paid_reconciled_aed), 2) AS cash_settled_aed,
        ROUND(SUM(invoice_balance_reconciled_aed), 2) AS unsettled_or_unposted_aed
    FROM payables_2025
    GROUP BY source_ledger, payment_method, reconciled_payment_status

    UNION ALL

    -- 3. Overseas Mill USD Wire Transfers (`Import` Sheet)
    SELECT
        'OUTFLOW (Supplier & Vendor)' AS flow_direction,
        'Overseas Import Mill Wires (USD @ 3.6725)' AS source_subledger,
        CONCAT('USD Bank Wire - ', payment_type) AS settlement_method,
        'WIRED_SETTLED' AS settlement_status,
        COUNT(*) AS record_count,
        ROUND(SUM(payment_aed_peg), 2) AS gross_obligation_aed,
        ROUND(SUM(payment_aed_peg), 2) AS cash_settled_aed,
        0.00 AS unsettled_or_unposted_aed
    FROM import_payments
    GROUP BY payment_type

    UNION ALL

    -- 4. SG&A, Payroll & Commission Disbursements (`Expenses` Sheet)
    SELECT
        'OUTFLOW (SG&A & Payroll)' AS flow_direction,
        'Operating Expenses Register' AS source_subledger,
        payment_method AS settlement_method,
        payment_status AS settlement_status,
        COUNT(*) AS record_count,
        ROUND(SUM(amount_aed), 2) AS gross_obligation_aed,
        ROUND(SUM(CASE WHEN payment_status = 'PAID' THEN amount_aed ELSE 0 END), 2) AS cash_settled_aed,
        ROUND(SUM(CASE WHEN payment_status <> 'PAID' THEN amount_aed ELSE 0 END), 2) AS unsettled_or_unposted_aed
    FROM operating_expenses
    GROUP BY payment_method, payment_status
)
SELECT
    flow_direction,
    source_subledger,
    settlement_method,
    settlement_status,
    record_count,
    gross_obligation_aed,
    cash_settled_aed,
    unsettled_or_unposted_aed
FROM payment_flows
ORDER BY flow_direction, source_subledger, cash_settled_aed DESC, gross_obligation_aed DESC, settlement_method, settlement_status;


-- ============================================================================
-- [Q11] OUTSTANDING 2025 CUSTOMER RECEIVABLES & COLLECTION STATUS BY CUSTOMER
-- Topic 9a: Customer-level AR exposure separating genuinely open receivables,
--           PDC cheques in hand, and items marked STATUS=1 without posted cash
-- Constructs: INNER JOIN on verified FKs (`receivables_2025` ->
--             `domestic_sales_documents` -> `dim_counterparties`), CASE pivot,
--             GROUP BY, HAVING
-- ============================================================================
SELECT
    ar.customer_party_id,
    p.uae_emirate,
    CASE WHEN p.is_dual_role_trader = 1 THEN 'YES' ELSE 'NO' END AS dual_role_trader,
    COUNT(DISTINCT ar.sales_inv_no) AS tracked_2025_invoices,
    ROUND(AVG(ar.payment_terms_days), 1) AS avg_credit_terms_days,
    MIN(ar.due_date) AS earliest_due_date,
    MAX(ar.due_date) AS latest_due_date,
    ROUND(SUM(ar.billed_gross_tranche_aed), 2) AS total_billed_gross_aed,
    ROUND(SUM(ar.received_posted_aed), 2) AS cash_collected_posted_aed,
    ROUND(SUM(CASE WHEN ar.reconciled_collection_status = 'OPEN_UNPAID'
                   THEN ar.billed_gross_tranche_aed - ar.received_posted_aed ELSE 0 END), 2) AS open_unpaid_aed,
    ROUND(SUM(CASE WHEN ar.reconciled_collection_status = 'PDC_CHEQUE_IN_HAND'
                   THEN ar.billed_gross_tranche_aed - ar.received_posted_aed ELSE 0 END), 2) AS pdc_cheque_in_hand_aed,
    ROUND(SUM(CASE WHEN ar.reconciled_collection_status = 'MARKED_PAID_UNPOSTED_AMOUNT'
                   THEN ar.billed_gross_tranche_aed - ar.received_posted_aed ELSE 0 END), 2) AS marked_paid_unposted_aed,
    ROUND(SUM(ar.billed_gross_tranche_aed - ar.received_posted_aed), 2) AS net_unposted_balance_aed
FROM receivables_2025 AS ar
INNER JOIN domestic_sales_documents AS d
    ON ar.sales_inv_no = d.document_no
INNER JOIN dim_counterparties AS p
    ON ar.customer_party_id = p.party_id
GROUP BY ar.customer_party_id, p.uae_emirate, p.is_dual_role_trader
HAVING ROUND(SUM(ar.billed_gross_tranche_aed - ar.received_posted_aed), 2) <> 0.00
ORDER BY net_unposted_balance_aed DESC;


-- ============================================================================
-- [Q12A] OUTSTANDING 2025 DOMESTIC SUPPLIER & VENDOR PAYABLES BY COUNTERPARTY
-- Topic 9b: Reconciled unpaid domestic purchase & service payables, leveraging
--           typed nullable FKs (`linked_purchase_invoice_id`, `linked_service_invoice_id`)
-- Constructs: LEFT JOIN to `purchase_invoices` & `service_invoices`, INNER JOIN
--             `dim_counterparties`, GROUP BY, HAVING
-- ============================================================================
SELECT
    ap.supplier_party_id,
    ap.source_ledger,
    COALESCE(p.uae_emirate, p.country) AS vendor_region,
    CASE WHEN p.is_dual_role_trader = 1 THEN 'YES' ELSE 'NO' END AS dual_role_trader,
    COUNT(*) AS ap_tranche_count,
    COUNT(ap.linked_purchase_invoice_id) + COUNT(ap.linked_service_invoice_id) AS fk_verified_headers,
    ROUND(AVG(ap.pdc_credit_days), 1) AS avg_pdc_credit_days,
    ROUND(SUM(ap.billed_net_of_cn_aed), 2) AS total_2025_billed_aed,
    ROUND(SUM(ap.paid_reconciled_aed), 2) AS total_paid_reconciled_aed,
    ROUND(SUM(CASE WHEN ap.reconciled_payment_status = 'OPEN_UNPAID'
                   THEN ap.invoice_balance_reconciled_aed ELSE 0 END), 2) AS open_unpaid_aed,
    ROUND(SUM(CASE WHEN ap.reconciled_payment_status = 'CHEQUE_ISSUED_UNPOSTED_AMT'
                   THEN ap.invoice_balance_reconciled_aed ELSE 0 END), 2) AS cheque_issued_unposted_aed,
    ROUND(SUM(ap.invoice_balance_reconciled_aed), 2) AS total_outstanding_ap_aed
FROM payables_2025 AS ap
INNER JOIN dim_counterparties AS p
    ON ap.supplier_party_id = p.party_id
LEFT JOIN purchase_invoices AS pi
    ON ap.linked_purchase_invoice_id = pi.purchase_invoice_id
LEFT JOIN service_invoices AS si
    ON ap.linked_service_invoice_id = si.service_invoice_id
GROUP BY ap.supplier_party_id, ap.source_ledger, COALESCE(p.uae_emirate, p.country), p.is_dual_role_trader
HAVING ROUND(SUM(ap.invoice_balance_reconciled_aed), 2) > 0.00
ORDER BY total_outstanding_ap_aed DESC;


-- ============================================================================
-- [Q12B] OVERSEAS MILL IMPORT CONTRACT RECONCILIATION & OPEN USD PAYABLES
-- Topic 9c: Fan-out-safe reconciliation of 12 parent `import_contracts` against
--           17 child `import_shipments` and 36 child `import_payments`
-- Constructs: Pre-aggregated CTEs joined via parent PK `contract_key`, CASE
-- ============================================================================
WITH shipments_by_contract AS (
    SELECT
        contract_key,
        COUNT(*) AS shipment_rows,
        ROUND(COALESCE(SUM(qty_mt), 0), 3) AS shipped_mt,
        ROUND(SUM(inv_value_usd), 2) AS total_shipped_usd,
        MIN(inv_date) AS first_shipment_date,
        MAX(inv_date) AS last_shipment_date
    FROM import_shipments
    GROUP BY contract_key
),
payments_by_contract AS (
    SELECT
        contract_key,
        COUNT(*) AS wire_count,
        ROUND(SUM(CASE WHEN payment_type = 'ADVANCE' THEN payment_usd ELSE 0 END), 2) AS advance_paid_usd,
        ROUND(SUM(CASE WHEN payment_type = 'BALANCE_SETTLEMENT' THEN payment_usd ELSE 0 END), 2) AS balance_paid_usd,
        ROUND(SUM(payment_usd), 2) AS total_wired_usd,
        MAX(payment_date) AS last_payment_date
    FROM import_payments
    GROUP BY contract_key
)
SELECT
    c.contract_key,
    c.supplier_party_id,
    c.origin_country,
    c.contract_date,
    c.primary_item_family,
    s.shipment_rows,
    s.shipped_mt,
    s.total_shipped_usd AS invoiced_usd,
    COALESCE(pm.wire_count, 0) AS wire_instalments,
    COALESCE(pm.advance_paid_usd, 0.00) AS advance_paid_usd,
    COALESCE(pm.balance_paid_usd, 0.00) AS balance_paid_usd,
    COALESCE(pm.total_wired_usd, 0.00) AS total_paid_usd,
    ROUND(c.contract_value_usd - COALESCE(pm.total_wired_usd, 0.00), 2) AS outstanding_balance_usd,
    ROUND((c.contract_value_usd - COALESCE(pm.total_wired_usd, 0.00)) * 3.6725, 2) AS outstanding_balance_aed_peg,
    CASE
        WHEN ABS(c.contract_value_usd - COALESCE(pm.total_wired_usd, 0.00)) <= 1.00 THEN 'SETTLED (<= $1 FX/Bank Rounding)'
        WHEN COALESCE(pm.total_wired_usd, 0.00) > 0 THEN 'PARTIALLY_PAID_ADVANCE_OPEN_BALANCE'
        ELSE 'UNPAID_OPEN_CONTRACT'
    END AS contract_settlement_status
FROM import_contracts AS c
INNER JOIN shipments_by_contract AS s
    ON c.contract_key = s.contract_key
LEFT JOIN payments_by_contract AS pm
    ON c.contract_key = pm.contract_key
ORDER BY outstanding_balance_usd DESC, c.contract_date ASC;
