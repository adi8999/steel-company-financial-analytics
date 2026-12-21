# Master Phase 3: Beginner-Friendly SQL Architecture & Line-by-Line Query Guide

**MySQL 8.0+ Schema (`18` Tables · `28` FKs):** [01_schema_mysql.sql](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/sql/01_schema_mysql.sql)  
**Import Scripts:** [02_seed_cleaned_data_mysql.sql](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/sql/02_seed_cleaned_data_mysql.sql) & [02b_load_csv_infile_mysql.sql](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/sql/02b_load_csv_infile_mysql.sql)  
**Core Analytical Suite (`14` Queries):** [03_analytical_queries_mysql.sql](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/sql/03_analytical_queries_mysql.sql)  
**Validation & Extended BI Suite (`8` Queries):** [04_database_validation_and_advanced_bi_mysql.sql](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/sql/04_database_validation_and_advanced_bi_mysql.sql)

---

## 1. Why We Normalized 10 Excel Tabs into 18 MySQL Tables (Simple Explanation)

In Excel, one invoice with 5 steel items takes up 5 rows. If you try to join a 5-row invoice table directly to a 3-row payment table, SQL multiplies every combination (`5 × 3 = 15` rows) — accidentally tripling your sales and multiplying your payments by 5!

To stop that bug permanently (**Third Normal Form / 3NF**), we split multi-line sheets into **Header tables** (`1` row per invoice or contract) and **Line tables** (`N` rows per item or payment):
- `purchase_invoices` (`102`) -> `purchase_lines` (`138`) & `purchase_credit_notes` (`5`)
- `domestic_sales_documents` (`143`) -> `domestic_sales_lines` (`174`), `sales_credit_notes` (`6`) & `receivables_2025` (`41`)
- `export_invoices` (`63`) -> `export_lines` (`271`)
- `import_contracts` (`12`) -> `import_shipments` (`17`) & `import_payments` (`36`)
- `service_invoices` (`145`) -> `service_lines` (`171`)
- Shared master dimension: `dim_counterparties` (`97` anonymized entities, linked by `party_id` Foreign Keys).

---

## 2. All 9 SQL Concepts Mastered Across Our 22 Queries

| SQL Concept | Plain-English Meaning | Where Used in Our Project |
| :--- | :--- | :--- |
| **`SELECT` & `WHERE`** | Pick specific columns and filter individual rows *before* grouping | `[Q01]`, `[Q07]`, `[V02]`, `[Q14]` |
| **`GROUP BY` & `HAVING`** | Collapse rows into summary buckets (e.g., per month or per customer) and filter *after* summing | `[Q05]`, `[Q11]`, `[Q12A]`, `[V02]`, `[Q14]` |
| **`ORDER BY`** | Sort results chronologically or highest-to-lowest | Every query (`[Q01]`–`[Q16]`, `[V01]`–`[V04]`) |
| **`INNER JOIN` & `LEFT JOIN`** | Combine related tables on verified PK/FK keys (`LEFT JOIN ... IS NULL` proves `0` orphan rows!) | `[Q04]`, `[Q05]`, `[Q07]`, `[Q11]`, `[Q12A]`, `[Q12B]`, `[V03]`, `[Q15]` |
| **`CASE WHEN`** | SQL's `IF / ELSE` rule — used to bucket aging days (`0–30`, `31–60`, `61–90`, `>90d`), flag partial months, and separate OpEx from CapEx | `[Q02]`, `[Q05]`, `[Q06]`, `[Q08]`, `[Q13]`, `[Q14]`, `[Q15]` |
| **Subqueries** | A query nested inside another query (e.g., Executive Scorecard `[Q01]` and Header-vs-Line conservation `[V04]`) | `[Q01]`, `[V01]`, `[V04]` |
| **CTEs (`WITH ... AS`)** | Clean, named building blocks that pre-aggregate child tables before joining so numbers never double-count | `[Q02]`–`[Q10]`, `[Q12B]`, `[Q14]`–`[Q16]` |
| **Window Functions (`LAG`, `DENSE_RANK`, `SUM() OVER`)** | Calculate MoM prior-month comparison, rankings, and running YTD / Pareto totals *without* collapsing rows | `[Q02]`, `[Q03]`, `[Q04]`, `[Q05]`, `[Q06]`, `[Q07]`, `[Q08]` |
| **Aggregate Functions (`SUM`, `COUNT`, `AVG`, `MIN`, `MAX`, `ROUND`)** | Summarize money, tonnage, invoice counts, and date spans safely with `COALESCE` & `NULLIF` | All `22` queries |

---

## 3. Line-by-Line Walkthrough of 4 Key Validation & BI Queries

### Walkthrough 1: Proving Zero Orphan Foreign Keys (`[V03]`)
```sql
SELECT 'receivables_2025 -> domestic_sales_documents' AS relationship_check,
       COUNT(*) AS child_rows_checked,
       SUM(CASE WHEN h.document_no IS NULL THEN 1 ELSE 0 END) AS orphan_rows_found
FROM receivables_2025 ar
LEFT JOIN domestic_sales_documents h
    ON ar.sales_inv_no = h.document_no;
```
- **`LEFT JOIN`:** Keeps every single row from `receivables_2025` (`ar`), even if no matching invoice exists in `domestic_sales_documents` (`h`).
- **`CASE WHEN h.document_no IS NULL THEN 1 ELSE 0 END`:** Counts `1` whenever a receivable row fails to find its parent sales invoice.
- **Result (`0` orphans across `41/41` rows):** Proves `100%` referential integrity across all 7 parent-child relationships (`[V03]`).

### Walkthrough 2: Why Invoice-Level Grouping Fixed a Real `AED 91.9k` Aging Bug (`[Q14]`)
```sql
WITH net_open_ar_customers AS (
    SELECT customer_party_id
    FROM receivables_2025
    GROUP BY customer_party_id
    HAVING ROUND(SUM(billed_gross_tranche_aed - received_posted_aed), 2) > 0.50
),
ar_invoice_level AS (
    SELECT ar.customer_party_id AS party_id,
           ar.sales_inv_no AS doc_no,
           MIN(ar.due_date) AS due_date,
           ROUND(SUM(ar.billed_gross_tranche_aed - ar.received_posted_aed), 2) AS inv_open_aed
    FROM receivables_2025 AS ar
    INNER JOIN net_open_ar_customers AS nz
        ON ar.customer_party_id = nz.customer_party_id
    GROUP BY ar.customer_party_id, ar.sales_inv_no
    HAVING ROUND(SUM(ar.billed_gross_tranche_aed - ar.received_posted_aed), 2) > 0.01
)
```
- **First CTE (`net_open_ar_customers`):** Sums all 2025 invoices per customer and keeps only customers with a positive net balance — automatically filtering out **`PARTY_014`**, whose overpayment on `SAL_INV_004` fully paid `SAL_INV_005` and `SAL_INV_006` (`AED 0.00` net!).
- **Second CTE (`ar_invoice_level`):** Collapses multi-instalment rows into **1 row per invoice** *before* putting them into aging buckets. Without this step, a paid two-instalment invoice (`SAL_INV_013`: Row 1 `+AED 91,917.79`, Row 2 `-AED 91,917.79`) would falsely appear as `AED 91,917.79` overdue!
- **Result:** All 4 aging buckets sum to **`AED 1,868,750.72`** (`AR`) and **`AED 1,141,297.46`** (`AP`) to the exact fil!

### Walkthrough 3: Separating Available Import Stock from Open Purchase Orders (`[Q13]`)
```sql
SELECT stock_disposition_tag, product_category,
       COUNT(*) AS shipment_lots,
       ROUND(SUM(inv_value_aed_peg), 2) AS total_cif_aed_peg,
       ROUND(AVG(DATEDIFF('2026-09-15', COALESCE(received_date, inv_date))), 0) AS avg_days_held_to_cutoff,
       CASE
           WHEN stock_disposition_tag = 'IN STOCK JAN-26' THEN 'AVAILABLE_IMPORT_SNAPSHOT (Static Jan-26 Tag)'
           WHEN stock_disposition_tag = 'OPEN_ORDER'      THEN 'OPEN_PURCHASE_ORDER (Exclude from On-Hand Stock)'
           ELSE 'COMPLETED_OR_SOLD'
       END AS inventory_classification
FROM import_shipments
GROUP BY stock_disposition_tag, product_category;
```
- **`COALESCE(received_date, inv_date)`:** Uses the warehouse receipt date when cargo has arrived, and falls back to the mill invoice date for in-transit `OPEN_ORDER` shipments.
- **`CASE WHEN`:** Enforces a strict inventory rule — **`OPEN_ORDER` (`2,210.06 MT` / `AED 4.76M`) is never counted as available warehouse inventory**.

### Walkthrough 4: Matched-Window Year-over-Year Growth (`[Q16]`)
```sql
SELECT 'Net Sales Revenue' AS metric_stream,
       SUM(CASE WHEN DATE_FORMAT(reporting_month, '%Y-%m') IN ('2025-05','2025-06','2025-07','2025-08') THEN amt ELSE 0 END) AS py_2025_aed,
       SUM(CASE WHEN DATE_FORMAT(reporting_month, '%Y-%m') IN ('2026-05','2026-06','2026-07','2026-08') THEN amt ELSE 0 END) AS cy_2026_aed
FROM sales_m;
```
- **Why `IN ('2025-05'..'2025-08')` vs. `IN ('2026-05'..'2026-08')`?** Because 2025 data begins in May 2025 and 2026 data ends partway through September (`2026-09-15`). Comparing the **exact 4 overlapping full calendar months (`May–Aug`)** prevents partial-month distortion (`+670.83%` Sales YoY, `+307.05%` Procurement YoY, and `+717.02%` OpEx YoY over the 5 overlapping `Apr–Aug` months).

---

## 4. Phase 3 Automated Validation Summary (`[V01]`–`[V04]`)

| Validation Query | Scope Checked | Result |
| :--- | :--- | :---: |
| **`[V01]` Record Counts** | All `18` MySQL tables (`1,500` total rows across dims, headers, lines, AR, AP, imports, expenses) | **18 / 18 PASS (`0` variance)** |
| **`[V02]` Duplicate Keys** | All header PKs & composite natural keys (`0` unexpected duplicates; `2` known flagged audit items `SAL_DN_034` & `EXP_VCH_012` listed cleanly) | **PASS** |
| **`[V03]` Orphan Foreign Keys** | All `7` major child-to-parent relationships (`357` child rows checked) | **7 / 7 PASS (`0` orphans)** |
| **`[V04]` Header vs. Line Conservation** | Domestic Sales (`AED 16.60M`), Exports (`AED 6.81M`), Purchases (`AED 13.84M`), Imports (`\$4.21M`), Services OpEx (`AED 341.4k`) | **5 / 5 PASS (`0.00` drift)** |
