# Phase 2 — Native MySQL Execution & Validation Report

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


**Project:** End-to-End Steel Company Business & Financial Performance Analytics  
**Native MySQL Execution Status:** **`PENDING (Local MySQL Authentication Required)`**  
**SQLite 3.53 Mirror Validation Status:** **`PASS (18 Tables · 27 FKs · 1,595 Rows · 22 / 22 Queries Verified)`**  
**Automation Runner:** [`05c_verify_native_mysql.py`](../scripts/05c_verify_native_mysql.py) *(upgraded to execute and compare all `22` queries across `sql/03` + `sql/04` natively on MySQL)*

> [!IMPORTANT]
> **Strict Honesty Rule:** SQLite mirror validation and native MySQL execution are tracked **strictly separately**. Because passwordless `root@localhost` access returned `ERROR 1045 (28000)`, live native MySQL execution is marked **`PENDING`** until executed locally with authenticated credentials. No credentials were guessed, bypassed, or requested in chat.

---

## 1. MySQL Environment & Connectivity Inspection

| Environment Check | Observed Result | Status |
| :--- | :--- | :---: |
| **MySQL Client Binary** | `/usr/local/mysql/bin/mysql Ver 26.10.0 for macos15 on arm64 (MySQL Community Server - GPL)` | **INSTALLED** |
| **MySQL Server Daemon (`mysqld`)** | Running (`PID 856`, `/usr/local/mysql/bin/mysqld --user=_mysql --datadir=/usr/local/mysql/data`) | **RUNNING** |
| **Passwordless Connectivity Test** | `mysql -u root --connect-timeout=5 -e "SELECT VERSION()..."` → `ERROR 1045 (28000): Access denied for user 'root'@'localhost' (using password: NO)` | **PENDING AUTH** |
| **Database Target** | `steel_company_analytics` | **PENDING AUTH** |

---

## 2. Static Schema & MySQL 8.0+ Compatibility Audit (`sql/01_schema_mysql.sql`)

| Schema Dimension | Verified Count / Configuration | Status |
| :--- | :--- | :---: |
| **Tables Defined (`CREATE TABLE`)** | `18` normalized 3NF tables | **VERIFIED IN DDL** |
| **Storage Engine** | `ENGINE=InnoDB` on all `18 / 18` tables | **VERIFIED IN DDL** |
| **Character Encoding & Collation** | `utf8mb4` (`39` explicit charset declarations across DB/table/column definitions) | **VERIFIED IN DDL** |
| **Primary Keys** | `18 / 18` tables have explicit `PRIMARY KEY` constraints | **VERIFIED IN DDL** |
| **Foreign Keys** | **`27` Foreign Keys** across `16` child tables (`0` orphan violations in SQLite `PRAGMA foreign_key_check`) | **VERIFIED IN DDL** |
| **Unique Constraints** | `3` explicit `UNIQUE` constraints | **VERIFIED IN DDL** |
| **Secondary Indexes (`idx_*`)** | `27` indexes on join, date, and filter columns | **VERIFIED IN DDL** |
| **Monetary & Date Precision** | `70` `DECIMAL(...)` columns (`DECIMAL(14,2)` / `DECIMAL(12,3)`) + `37` native `DATE` columns | **VERIFIED IN DDL** |
| **Seed File (`sql/02_seed_cleaned_data_mysql.sql`)** | `18` multi-row `INSERT INTO` statements containing **`1,595`** exact value tuples (Option A anonymized) | **VERIFIED IN SQL** |

> [!NOTE]
> **Foreign-Key Documentation Correction Identified:** Earlier prose summaries referred to `"27 Foreign Keys"`, whereas direct inspection of both `sql/01_schema_mysql.sql` and SQLite `PRAGMA foreign_key_list` confirms **exactly `27` Foreign Keys** across `16` child tables (`dim_counterparties` and `voided_sales_invoices` have `0` outbound FKs; `payables_2025` has `3`; `10` line/sub-ledger tables have `2` each; `5` header/expense tables have `1` each). Documentation references will be aligned to `27` FKs in Phase 6.

---

## 3. Resolution of the Row-Count Discrepancy (`1,500` vs. `1,595` Records)

Earlier documentation showed `1,500` in two files (`docs/11_sql_query_explanations_beginner_guide.md` and `phase3_native_mysql_execution_report.md`) versus `1,595` in `README.md`. Direct inspection across `data/processed/sql_tables/*.csv`, `sql/02_seed_cleaned_data_mysql.sql`, and `data/processed/steel_analytics.db` proves that **`1,595` is the exact verified total across all 18 normalized tables**, and `"1,500"` was an inaccurate rounded approximation (now corrected in `docs/11`, `phase3_native_mysql_execution_report.md`, and `scripts/05c_verify_native_mysql.py`).

### Exact Table-by-Table Row-Count Lineage (`1,595` Total Rows)

| Layer Category | Table Name | `sql_tables/*.csv` | `02_seed_mysql.sql` | SQLite Mirror | Foreign Keys |
| :--- | :--- | ---: | ---: | ---: | :---: |
| **1. Master Dimension (`1` table)** | `dim_counterparties` | 97 | 97 | 97 | 0 |
| **2. Derived 3NF Headers (`5` tables)** | `domestic_sales_documents` | 143 | 143 | 143 | 1 |
| | `export_invoices` | 63 | 63 | 63 | 1 |
| | `purchase_invoices` | 102 | 102 | 102 | 1 |
| | `import_contracts` | 12 | 12 | 12 | 1 |
| | `service_invoices` | 145 | 145 | 145 | 1 |
| *Subtotal — Derived 3NF Headers* | *5 Header Tables* | ***465*** | ***465*** | ***465*** | *5* |
| **3. Atomic Fact / Line / Sub-Ledgers (`12` tables)** | `domestic_sales_lines` | 174 | 174 | 174 | 2 |
| | `voided_sales_invoices` | 15 | 15 | 15 | 0 |
| | `sales_credit_notes` | 6 | 6 | 6 | 2 |
| | `export_lines` | 271 | 271 | 271 | 2 |
| | `purchase_lines` | 138 | 138 | 138 | 2 |
| | `purchase_credit_notes` | 5 | 5 | 5 | 2 |
| | `import_shipments` | 17 | 17 | 17 | 2 |
| | `import_payments` | 36 | 36 | 36 | 2 |
| | `service_lines` | 171 | 171 | 171 | 2 |
| | `operating_expenses` | 63 | 63 | 63 | 1 |
| | `receivables_2025` | 41 | 41 | 41 | 2 |
| | `payables_2025` | 96 | 96 | 96 | 3 |
| *Subtotal — Atomic Fact/Line Rows* | *12 Fact/Line Tables* | ***1,033*** | ***1,033*** | ***1,033*** | *22* |
| **GRAND TOTAL (18 Tables)** | **All 18 Normalized Tables** | **1,595** | **1,595** | **1,595** | **27** |

- **Why Flat Cleaned CSVs Show `1,130` (or `1,153`) Rows:** The `13` flat cleaned data CSVs in `data/processed/` equal `97` (`dim_counterparties`) + `1,033` (atomic line/sub-ledger rows) = **`1,130` rows** (or **`1,153` rows** including the `23`-row `cleaning_audit_log.csv`), because the `465` 3NF document/contract header rows are derived during Phase 4 normalization to eliminate many-to-many join fan-out.

---

## 4. Complete 22-Query Inventory — SQLite Mirror vs. Native MySQL Status

| Query ID | Source Script | Analytical / Validation Purpose | SQLite 3.53 Mirror Result | Native MySQL Status |
| :---: | :--- | :--- | :--- | :---: |
| **`[Q01]`** | `sql/03` | Executive KPI Scorecard (`12` metrics) | **PASS** (`Net Sales = AED 19,767,273.19`) | **PENDING AUTH** |
| **`[Q02]`** | `sql/03` | Monthly & Yearly Sales + MoM `LAG()` & YTD Running Total | **PASS** (`17` months) | **PENDING AUTH** |
| **`[Q03]`** | `sql/03` | Yearly Sales by Revenue Stream (`2025` vs `2026 YTD`) | **PASS** (`2025: 8.30M`, `2026 YTD: 14.96M`) | **PENDING AUTH** |
| **`[Q04]`** | `sql/03` | Monthly Procurement Trends (UAE Stockists vs. Mill Imports) | **PASS** (`AED 24,812,447.55`) | **PENDING AUTH** |
| **`[Q05]`** | `sql/03` | Customer Revenue Concentration (`80/20` Pareto & Dual-Role) | **PASS** (`Top 5 = 53.88%`, `Top 12 = 79.21%`) | **PENDING AUTH** |
| **`[Q06]`** | `sql/03` | Sales by Product Category & Realized Price (`AED/MT`) | **PASS** (`11` categories) | **PENDING AUTH** |
| **`[Q07]`** | `sql/03` | Supplier Purchase Performance (UAE + Overseas Mills) | **PASS** (`Top 5 = 75.84%`) | **PENDING AUTH** |
| **`[Q08]`** | `sql/03` | Monthly Operating Expenses & Non-OpEx Reclassification | **PASS** (`AED 761,262.78` verified OpEx) | **PENDING AUTH** |
| **`[Q09]`** | `sql/03` | Cross-Border Trade (Monthly Imports vs. KSA Exports) | **PASS** (`Imports $3.58M`, `Exports AED 5.79M`) | **PENDING AUTH** |
| **`[Q09B]`** | `sql/03` | Import Cargo Origin & Stock Disposition Breakdown | **PASS** (`IN STOCK JAN-26: AED 5.81M`, `OPEN_ORDER: AED 4.05M`) | **PENDING AUTH** |
| **`[Q10]`** | `sql/03` | Payments Received & Made by Ledger and Method | **PASS** (`Inflows 1.36M`, `Outflows 16.19M`) | **PENDING AUTH** |
| **`[Q11]`** | `sql/03` | Outstanding 2025 Customer Receivables (`PARTY_014` Netted) | **PASS** (`AED 1,588,438.11`) | **PENDING AUTH** |
| **`[Q12A]`** | `sql/03` | Outstanding 2025 Domestic Supplier Payables | **PASS** (`AED 970,102.84`) | **PENDING AUTH** |
| **`[Q12B]`** | `sql/03` | Overseas Mill Contract Reconciliation (Open USD Payables) | **PASS** (`USD 582,820.75` open / `685,671.15` net) | **PENDING AUTH** |
| **`[V01]`** | `sql/04` | Live Record Counts Across All `18` Tables (Zero Hardcoding) | **PASS** (`18/18` tables = `1,595` rows) | **PENDING AUTH** |
| **`[V02]`** | `sql/04` | Duplicate & Suspected Reused Document Identifier Audit | **PASS** (`SAL_DN_034` flagged cleanly) | **PENDING AUTH** |
| **`[V03]`** | `sql/04` | Cross-Table Orphan Foreign Key Audit | **PASS** (`0` orphan rows across all `27` FKs) | **PENDING AUTH** |
| **`[V04]`** | `sql/04` | Header-vs-Line Financial Conservation Proof | **PASS** (`AED 0.00 / USD 0.00` drift across `5` domains) | **PENDING AUTH** |
| **`[Q13]`** | `sql/04` | Imported Stock Snapshot (`IN STOCK JAN-26`) vs. `OPEN_ORDER` | **PASS** (`9` stock lots / `2` open orders) | **PENDING AUTH** |
| **`[Q14]`** | `sql/04` | Invoice-Level 2025 AR & AP Due-Date Aging (`0–30 / 31–60 / 61–90 / >90`) | **PASS** (`AR = 1,588,438.11`, `AP = 970,102.84`) | **PENDING AUTH** |
| **`[Q15]`** | `sql/04` | Customer YoY Cohort (Declining & Dormant Buyers) | **PASS** (`49` customer cohorts) | **PENDING AUTH** |
| **`[Q16]`** | `sql/04` | Matched-Window YoY Growth (`May–Aug` & `Apr–Aug`) | **PASS** (`Sales +670.83%`, `Proc +307.05%`, `OpEx +717.02%`) | **PENDING AUTH** |

---

## 5. How You Can Complete Live Native MySQL Verification Locally (Zero Passwords in Chat)

Whenever you are ready on your Mac Terminal, run **one** of these sanctioned local commands (your password is never shared in chat or saved to Git):

### Recommended Option A — Encrypted MySQL Login-Path (One-Time Setup)
```bash
/usr/local/mysql/bin/mysql_config_editor set --login-path=steel_local --host=localhost --user=root --password
.venv/bin/python scripts/05c_verify_native_mysql.py --login-path steel_local
```

### Option B — Interactive Hidden Prompt
```bash
.venv/bin/python scripts/05c_verify_native_mysql.py --user root
```

When executed locally, `scripts/05c_verify_native_mysql.py` automatically:
1. Connects to your live local MySQL Server (`Ver 26.10.0`), creates `steel_company_analytics`, loads all `18` tables (`1,595` rows),
2. Executes all **`22` queries** (`[Q01]`–`[Q12B]` + `[V01]`–`[V04]` + `[Q13]`–`[Q16]`) natively in MySQL,
3. Compares every result table against the SQLite mirror CSVs in `reports/sql_results/`, and
4. Updates this report (`docs/15_native_mysql_execution_and_validation_report.md`) with verified live MySQL execution evidence!
