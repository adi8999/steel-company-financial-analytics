# Phase 4 & Deliverable 5: MySQL Relational Database Design

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


> **MySQL 8.0+ DDL Schema:** [01_schema_mysql.sql](../sql/01_schema_mysql.sql)  
> **Portable MySQL Seed Script (`INSERT INTO`):** [02_seed_cleaned_data_mysql.sql](../sql/02_seed_cleaned_data_mysql.sql)  
> **Bulk CSV Loader (`LOAD DATA LOCAL INFILE`):** [02b_load_csv_infile_mysql.sql](../sql/02b_load_csv_infile_mysql.sql)  
> **Schema Builder & Constraint Verifier:** [04_build_and_verify_sql_db.py](../scripts/04_build_and_verify_sql_db.py)

---

## 1. Why We Normalized Into 18 Tables (3NF & Fan-Out Prevention)

If you load raw spreadsheet tabs directly into SQL as 10 flat tables, **two serious database failures occur**:

1. **MySQL InnoDB Rejects Non-Unique Foreign Keys (`ERROR 1822`):**
   - On `SALSE`, multi-item invoices like `SAL_INV_xxx` appear on **multiple rows** (one row per steel item). In MySQL 8.0+, a child table (`receivables_2025` or `sales_credit_notes`) **cannot** declare `FOREIGN KEY (sales_inv_no) REFERENCES domestic_sales_lines(document_no)` unless `document_no` is `UNIQUE` in the parent table!
2. **M-to-N Join Fan-Out (Double-Counting Revenue & Cash):**
   - Suppose Invoice `SAL_INV_004` has `2` steel line items in `SALSE` and `2` payment instalments in `PAYMENT RECEIVABLE`. Joining those two line-level tables directly on `INV NO` produces `2 × 2 = 4` rows—**doubling both sales revenue and payments received**!
   - The exact same fan-out happens on `Import` Contract `#6` (`4` shipments × `9` USD wire payments = `36` multiplied rows!) and multi-line `PURCHASE` / `Services` bills paid via multiple post-dated cheques in `PAYMENT PAYBLE`.

### Our 3NF Solution: Header + Line Separation
We separated multi-line commercial documents into **Document Header tables (`1` unique row per invoice/contract)** and **Document Line tables (`N` item rows per invoice/contract)**, all anchored to a unified **`dim_counterparties`** master table (`PARTY_001`–`PARTY_097`).

---

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    dim_counterparties ||--o{ purchase_invoices : "supplier_party_id"
    purchase_invoices ||--|{ purchase_lines : "purchase_invoice_id"
    purchase_invoices ||--o{ purchase_credit_notes : "purchase_invoice_id"
    purchase_invoices ||--o{ payables_2025 : "linked_purchase_invoice_id"

    dim_counterparties ||--o{ domestic_sales_documents : "customer_party_id"
    domestic_sales_documents ||--|{ domestic_sales_lines : "document_no"
    domestic_sales_documents ||--o{ sales_credit_notes : "linked_sales_inv_no"
    domestic_sales_documents ||--o{ receivables_2025 : "sales_inv_no"

    dim_counterparties ||--o{ export_invoices : "customer_party_id"
    export_invoices ||--|{ export_lines : "export_inv_no"

    dim_counterparties ||--o{ import_contracts : "supplier_party_id"
    import_contracts ||--|{ import_shipments : "contract_key"
    import_contracts ||--|{ import_payments : "contract_key"

    dim_counterparties ||--o{ service_invoices : "vendor_party_id"
    service_invoices ||--|{ service_lines : "service_invoice_id"
    service_invoices ||--o{ payables_2025 : "linked_service_invoice_id"

    dim_counterparties ||--o{ operating_expenses : "vendor_party_id (nullable)"
```

---

## 3. Complete Table, Primary Key & Foreign Key Justification Matrix

| # | MySQL Table Name | Grain (1 Row Per...) | Rows | Primary Key (`PK`) | Unique / Check Constraints | Enforced Foreign Keys (`28` Total) |
|---:|---|---|---:|---|---|---|
| 1 | `dim_counterparties` | Canonical corporate entity | 97 | `party_id` | — | *Parent dimension* (`9` flagged `is_dual_role_trader=1`) |
| 2 | `purchase_invoices` | Domestic supplier invoice | 102 | `purchase_invoice_id` | `UNIQUE (supplier_party_id, supplier_inv_no)` | `supplier_party_id` → `dim_counterparties` |
| 3 | `purchase_lines` | Domestic purchase line item | 138 | `purchase_line_id` | — | `purchase_invoice_id` → `purchase_invoices`; `supplier_party_id` → `dim_counterparties` |
| 4 | `purchase_credit_notes` | Supplier credit note line | 5 | `purchase_cn_line_id` | — | `purchase_invoice_id` → `purchase_invoices`; `supplier_party_id` → `dim_counterparties` |
| 5 | `domestic_sales_documents` | Domestic `INV` or `DN` header | 143 | `document_no` | `CHECK (document_type IN ('TAX_INVOICE','DELIVERY_NOTE'))` | `customer_party_id` → `dim_counterparties` |
| 6 | `domestic_sales_lines` | Domestic sales line item | 174 | `sales_line_id` | — | `document_no` → `domestic_sales_documents`; `customer_party_id` → `dim_counterparties` |
| 7 | `voided_sales_invoices` | Cancelled invoice sequence ID | 15 | `sales_inv_no` | — | *Standalone sequence audit table* |
| 8 | `sales_credit_notes` | Customer tax credit note line | 6 | `sales_cn_line_id` | — | `linked_sales_inv_no` → `domestic_sales_documents`; `customer_party_id` → `dim_counterparties` |
| 9 | `export_invoices` | Export commercial invoice | 63 | `export_inv_no` | — | `customer_party_id` → `dim_counterparties` |
| 10 | `export_lines` | Export packing/invoice line | 271 | `export_line_id` | — | `export_inv_no` → `export_invoices`; `customer_party_id` → `dim_counterparties` |
| 11 | `import_contracts` | Overseas mill contract | 12 | `contract_key` | — | `supplier_party_id` → `dim_counterparties` |
| 12 | `import_shipments` | Overseas commercial invoice | 17 | `import_shipment_id` | `UNIQUE (mill_inv_no)` | `contract_key` → `import_contracts`; `supplier_party_id` → `dim_counterparties` |
| 13 | `import_payments` | USD wire transfer instalment | 36 | `import_payment_id` | — | `contract_key` → `import_contracts`; `supplier_party_id` → `dim_counterparties` |
| 14 | `service_invoices` | Logistics/clearing vendor bill | 145 | `service_invoice_id` | `UNIQUE (vendor_party_id, service_inv_no)` | `vendor_party_id` → `dim_counterparties` |
| 15 | `service_lines` | Service/clearing bill line | 171 | `service_line_id` | *(Note: `linked_doc_ref` indexed, not hard FK)* | `service_invoice_id` → `service_invoices`; `vendor_party_id` → `dim_counterparties` |
| 16 | `operating_expenses` | Overhead / payroll voucher | 63 | `expense_id` | — | `vendor_party_id` (nullable) → `dim_counterparties` |
| 17 | `receivables_2025` | 2025 AR receipt/tracking line | 41 | `ar_line_id` | — | `sales_inv_no` → `domestic_sales_documents`; `customer_party_id` → `dim_counterparties` |
| 18 | `payables_2025` | 2025 AP PDC/payment line | 96 | `ap_line_id` | `CHECK` exclusive purchase vs. service FK | `supplier_party_id` → `dim_counterparties`; `linked_purchase_invoice_id` → `purchase_invoices`; `linked_service_invoice_id` → `service_invoices` |

### Why We Deliberately Did NOT Force Hard Foreign Keys in Two Places
1. **`service_lines.linked_doc_ref` (`28` populated rows):** Contains slash-concatenated multi-invoice strings (`SAL_INV_xxx/SAL_INV_xxx`) and mixed document types (`PO`, `INV`, `DN`, `Export`, `Import`). Inventing a single-column FK would reject valid multi-drop truck trips.
2. **`operating_expenses.vendor_party_id` (`NULL` on non-corporate rows):** Salaries (`PAYROLL_POOL`), government fees (`GOVT_VISA_SERVICES`, `GOVT_ECONOMIC_DEPT`), and individual sales agents (`COMMISSION_AGENT_01`/`02`) are not B2B corporate trade counterparties, so `vendor_party_id` is cleanly `NULL` while corporate service vendors (accounting & typing centers) link to `dim_counterparties`.

---

## 4. How to Load the Database in MySQL 8.0+ (CLI or MySQL Workbench)

### Option A — Instant Portable Load (Recommended — No `local_infile` Setup Needed)
Run from the project root in your terminal:
```bash
/usr/local/mysql/bin/mysql -u root -p < sql/01_schema_mysql.sql
/usr/local/mysql/bin/mysql -u root -p steel_company_analytics < sql/02_seed_cleaned_data_mysql.sql
```
*(Or open `sql/01_schema_mysql.sql` followed by `sql/02_seed_cleaned_data_mysql.sql` in **MySQL Workbench** and click Execute ⚡.)*

### Option B — Bulk CSV Import (`LOAD DATA LOCAL INFILE`)
```bash
/usr/local/mysql/bin/mysql -u root -p < sql/01_schema_mysql.sql
/usr/local/mysql/bin/mysql --local-infile=1 -u root -p steel_company_analytics < sql/02b_load_csv_infile_mysql.sql
```
