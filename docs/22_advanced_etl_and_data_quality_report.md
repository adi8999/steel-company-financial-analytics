# Phase 1 — Advanced Data Engineering, ETL Architecture & Data Quality Report

> **Option B Public-Safe Governance:** All public datasets validated by this pipeline apply Option B commercial confidentiality protection (direct identifiers removed, monetary/tonnage values uniformly scaled, and transaction dates generalized to `YYYY-MM`). The original raw Excel workbook remains strictly local, gitignored, and verified untouched via `SHA-256`.

## 1. Pipeline Execution Summary

- **Latest Run ID:** `etl_20261225T055025Z`
- **Execution Mode:** `IDEMPOTENT_VALIDATION` (`164.6 ms`)
- **Raw Source Workbook Integrity:** `PASS` (`27c3e0e441263d14...`)
- **Normalized 3NF Tables Validated:** `18` tables (`1,595` rows)
- **Total Automated ETL & Data Quality Checks:** **`121 / 121 PASS`** (`0` failed)
- **Artifacts Hashed in Manifest:** `39` CSV files (`reports/etl_logs/dataset_hash_manifest.csv`)
- **Transformation Audit Rules Logged:** `23` explicit rules (`0` silent record discards)

## 2. ETL Architecture & Data Flow

```mermaid
flowchart LR
    A["Raw Excel Workbook (10 Tabs, Local Gitignored)"] -->|"SHA-256 Guard"| B["Python Forensic Cleaning (03_clean_and_prepare_data.py)"]
    B -->|"23 Logged Rules"| C["Option B Anonymization & Scaling (11_build_public_safe_option_b.py)"]
    C --> D["18 Normalized 3NF Tables (1,595 Rows)"]
    D -->|"117+ Automated DQ Checks"| E["Phase 1 ETL Validator & Hash Manifest (13_advanced_etl_pipeline.py)"]
    E --> F["MySQL 8.0+ / 26.10.0 & SQLite Mirror"]
    F --> G["Forecasting, Anomaly Detection & 12-Page BI Dashboard"]
```

## 3. Data Quality Check Results by Category

| Validation Category | Total Checks | Passed | Status |
| :--- | ---: | ---: | :---: |
| **Chronological Order** | 2 | 2 | **PASS** |
| **Datatype Validation** | 18 | 18 | **PASS** |
| **Date Standardization** | 16 | 16 | **PASS** |
| **Duplicate & Sequence Forensics** | 1 | 1 | **PASS** |
| **Financial Conservation** | 6 | 6 | **PASS** |
| **Missing Value Control** | 18 | 18 | **PASS** |
| **Primary Key & Duplicates** | 18 | 18 | **PASS** |
| **Referential Integrity** | 1 | 1 | **PASS** |
| **Row Count Conservation** | 18 | 18 | **PASS** |
| **Schema & Columns** | 18 | 18 | **PASS** |
| **Source Integrity** | 1 | 1 | **PASS** |
| **Tax & Currency Arithmetic** | 3 | 3 | **PASS** |
| **Transformation Lineage** | 1 | 1 | **PASS** |

## 4. Transformation Lineage (Zero Silent Discards)

Every record excluded or adjusted from raw Excel sheets (embedded subtotal rows, exact duplicate entry on `SAL_DN_035`, duplicate AR copy-paste block rows 58–120, voided invoice sequence placeholders, and `Services` cost reclassifications) is explicitly logged in [`data/processed/cleaning_audit_log.csv`](../data/processed/cleaning_audit_log.csv):

| Source Sheet | Rule ID | Action | Rows Affected | Documented Reason |
| :--- | :--- | :--- | ---: | :--- |
| `PURCHASE` | `PUR-01` | `Dropped embedded subtotal rows & unnamed Col Q scratchpad` | 6 | Prevent double-counting section SUM rows and coil-return scratch notes in Q78:Q86 |
| `PURCHASE` | `PUR-02` | `Unmerged K10:O12 on multi-line supplier bill into 3 distinct line items` | 3 | Recovered exact weights (7.540, 8.482, 7.905 MT) from K10 formula '=7.54+8.482+7.905' @ AED 2,100/MT |
| `CN PARTY` | `CNP-01` | `Excluded 4 subtotal rows (incl. buggy row 22 double-count) & normalized abbreviated invoice ref` | 5 | Row 22 summed intermediate subtotals (181,312 vs true 94,846.55); aligned Row 8 ref to matching PARTY_001 bill |
| `SALSE` | `SAL-01` | `Separated 15 INV-CANCELLED rows into clean_voided_sales_invoices.csv` | 15 | Prevent zero-value voided invoices from distorting active order counts and AOV |
| `SALSE` | `SAL-02` | `Removed exact cell-for-cell duplicate Row 196 (AED 56,105.24 net)` | 1 | Identical across all columns to Row 194; preserved Row 195 (reused DN key) with explicit flag for audit |
| `SALSE` | `SAL-03` | `Reconstructed missing TOTAL AMOUNT in cell M80 (' ' -> AED 59,292.45)` | 1 | Cell M80 contained a space instead of =K80+L80 (56,469.00 + 2,823.45) |
| `SALSE` | `SAL-04` | `Corrected Row 32 decimal weight typo (qty_mt_raw=90.040 -> qty_mt_clean=9.040 MT)` | 1 | 8 pcs of 2000x6000x12mm sheet weigh 9.040 MT (1.130 MT/pc per Row 35), not 90.040 MT |
| `CN PRIME` | `CNPR-01` | `Normalized missing-slash sales invoice ref & dropped 10 subtotal/placeholder rows` | 1 | Restored 100% foreign-key referential integrity to clean_domestic_sales.document_no |
| `Export` | `EXP-01` | `Eliminated 5 subtotal rows incl. K346 100% double-count (AED 13.63M -> AED 6.81M)` | 5 | K346 summed intermediate subtotals (rows 13, 71, 275); retained 8 verified multi-truck bundle pairs |
| `Export` | `EXP-02` | `Parsed 53 tab-polluted October 2025 text dates to ISO YYYY-MM-DD` | 53 | Trailing '\t' characters caused Excel to store dates as strings |
| `Export` | `EXP-03` | `Corrected 4 copy-down QTY MT outliers in qty_mt_clean (raw preserved)` | 4 | Rows 142, 158, 172, 201 had copied weight from row above while billing accurate NET AMOUNT |
| `Import` | `IMP-01` | `Normalized two-tables-in-one layout into 17 shipments + 36 USD payment instalments` | 53 | Filled down multi-shipment contract headers (rows 23-25, 36-37) and dropped 14 subtotal/shifted-formula rows (incl. buggy rows 57 & 67) |
| `Import` | `IMP-02` | `Corrected Row 19 CONTRACT DATE month/day inversion (2025-11-04 -> 2025-06-04)` | 1 | Contract code ends in 20250604 and advance wire occurred 2025-06-16 prior to 2025-08-25 invoice |
| `Services` | `SRV-01` | `Split 5 clearing bills into AED 36,405.44 commission OpEx vs AED 2,088,782.43 pass-through cargo base` | 5 | Reconciled with PURCHASE Row 51 & PAYMENT PAYBLE Row 70 to prevent AED 2.09M OpEx overstatement |
| `Services` | `SRV-02` | `Reclassified Row 117 (AED 133,500 'NEW 6 TON PICKUP') as CAPEX_FIXED_ASSET` | 1 | Fixed-asset vehicle purchase must not inflate period operating expenses |
| `Expenses` | `EXPN-01` | `Deduplicated duplicate accounting accrual (merged Row 58 PENDING accrual into Row 63 settlement)` | 1 | Prevented AED 1,000 double-counting; flagged Rows 20-21 (same receipt no on 29-Sep & 30-Sep) for review |
| `Expenses` | `EXPN-02` | `Anonymized all employee names/salaries, agent names, cheque numbers & bank TT IDs` | 63 | Applied Option A payroll pool privacy & redacted banking references |
| `PAYMENT RECEIVABLE` | `AR-01` | `Excluded accidental copy-paste block below Table1 (rows 58-120) & fixed H18 instalment balance bug` | 63 | Eliminated duplicate INV/001 and AED 183,835.58 receivable overstatement on INV/013 |
| `PAYMENT RECEIVABLE` | `AR-02` | `Corrected 4 New-Year date typos (2025-01-15 -> 2026-01-15) and rescued 3 dates from CHEQ NO/TT column` | 7 | Receipt dates cannot precede Nov/Dec 2025 invoice dates; rows 21-23 had Jan-2026 dates in Col J |
| `PAYMENT PAYBLE` | `AP-01` | `Unmerged 8 multi-cheque blocks, rescued AED 169,724 from CHEQUE NO text & computed missing Dec-2025 balances` | 15 | Rows 61-62 embedded cheque amounts in Col J; rows 90-97 (AED 1,069,437.45 unpaid) had blank BALANCE cells |
| `PAYMENT PAYBLE` | `AP-02` | `Corrected Row 66 mistyped invoice 40082 -> 40046 and '12-DEP-25' date typo` | 2 | Restored 100% foreign-key match across all 47 numbered service payable rows |
| `ALL SHEETS` | `ENT-01` | `Canonicalized 18 multi-spelling alias rules into 97 unique anonymized counterparties` | 680 | Stripped tabs/newlines/quotes, unified legal suffixes & typos, and mapped all PII to deterministic tokens |
| `ALL SHEETS` | `DOC-01` | `Deterministically anonymized all invoice, bill, contract, PO, credit note, and voucher IDs (Option A)` | 650 | Removed raw company prefix and external vendor/mill contract codes while preserving 100% cross-sheet FK integrity |

## 5. Missing-Value Profile (0 Critical NULLs)

All `18` tables achieved **`0` NULLs across critical primary-key, foreign-key, date, and monetary columns**. The `51` optional columns containing `NULL` values represent genuine source-data boundaries (such as `qty_mt_clean` on post-Jan-2026 summary-only UAE domestic invoices, `receipt_date` on unpaid 2025 AR invoices, and `steel_grade` where mill certificates were not itemized). Full column-by-column profile: [`reports/eda_tables/phase1_missing_value_profile.csv`](../reports/eda_tables/phase1_missing_value_profile.csv).

## 6. Reproducible Execution & Logs

- **Run Pipeline:** `.venv/bin/python scripts/13_advanced_etl_pipeline.py`
- **Structured Log:** [`reports/etl_logs/etl_pipeline_execution.log`](../reports/etl_logs/etl_pipeline_execution.log)
- **Append-Only Run History:** [`reports/etl_logs/etl_run_history.jsonl`](../reports/etl_logs/etl_run_history.jsonl)
- **SHA-256 Dataset Manifest:** [`reports/etl_logs/dataset_hash_manifest.csv`](../reports/etl_logs/dataset_hash_manifest.csv)
- **Detailed Check Matrix:** [`reports/eda_tables/phase1_etl_data_quality_checks.csv`](../reports/eda_tables/phase1_etl_data_quality_checks.csv)
