# Deliverable 3: Data Quality & Cleaning Report

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


> **Pipeline Script:** [03_clean_and_prepare_data.py](../scripts/03_clean_and_prepare_data.py)  
> **Cleaned Outputs (Deliverable 4):** `data/processed/*.csv` (`14` files) + [cleaned_steel_analytics.xlsx](../data/processed/cleaned_steel_analytics.xlsx)  
> **Transformation Audit Log:** [cleaning_audit_log.csv](../data/processed/cleaning_audit_log.csv) (`22` documented rules)

---

## 1. Source Workbook Preservation Proof

Per non-destructive analytics governance:
- The uploaded workbook is preserved read-only (`chmod 444`) at `data/raw/2-ALL REPORT.xlsx`.
- [03_clean_and_prepare_data.py](../scripts/03_clean_and_prepare_data.py) asserts the cryptographic **SHA-256 hash** (`27c3e0e441263d1435f9f1f88eeadd0c975d2943db8e3ddbb5aae6f33e1d0ca0`) both **before** reading and **after** writing outputs.
- Whenever a numerical outlier or typo is corrected (such as a decimal slip in `QTY MT`), **both the raw column (`qty_mt_raw`) and the corrected column (`qty_mt_clean`) plus an explicit `anomaly_flag` / `cleaning_note` are retained**.

---

## 2. Before-vs.-After Dataset & Financial Reconciliation

| Source Sheet | Raw Excel Rows | Raw Sheet Displayed Total (With Formula Bugs) | Cleaned Output Table(s) | Clean Rows | Clean Verified Total | Exact Variance Explained |
|---|---:|---:|---|---:|---:|---|
| `PURCHASE` | 178 | `AED 11,761,453.07` net *(sum of 5 block subtotals)* | [clean_purchases.csv](../data/processed/clean_purchases.csv) | **138** | **`AED 11,761,453.07` net** (`14,477,627.64` gross) | `0.00` variance; unmerged `K10:O12` into `3` lines (`7.540 + 8.482 + 7.905 = 19.381 MT`) and dropped `6` subtotals + Col `Q` scratchpad. |
| `CN PARTY` | 42 | `AED 154,115.20` net *(Row 22 bug!)* | [clean_purchase_credit_notes.csv](../data/processed/clean_purchase_credit_notes.csv) | **5** | **`AED 80,619.57` net** (`99,588.88` gross) | Removed **`AED 73,495.63` fake double-count** caused by Row 22 summing intermediate subtotal rows `7` & `9` while omitting rows `2–3`. |
| `SALSE` | 212 | `AED 14,160,546.06` net / `17,433,146.79` gross *(subtotals)* | [clean_domestic_sales.csv](../data/processed/clean_domestic_sales.csv)<br>[clean_voided_sales_invoices.csv](../data/processed/clean_voided_sales_invoices.csv) | **174**<br>**15** | **`AED 14,112,856.59` net** (`17,433,528.72` gross) | `-AED 47,689.45` net (`-58,910.50` gross) from removing exact duplicate Row `196` (`SAL_DN_035`), `+AED 50,398.58` gross from reconstructing blank `M80`, and `-65.610 MT` from fixing Row `32` decimal typo (`90.040 → 7.322 MT`). |
| `CN PRIME` | 42 | `AED 136,712.30` net | [clean_sales_credit_notes.csv](../data/processed/clean_sales_credit_notes.csv) | **6** | **`AED 136,712.30` net** (`168,879.90` gross) | `0.00` variance; normalized `SAL_INV_106 (missing-slash raw ref) → SAL_INV_106`. |
| `Export` | 346 | `AED 11,582,257.79` net *(Cell `K346` bug!)* | [clean_exports.csv](../data/processed/clean_exports.csv) | **271** | **`AED 5,791,128.90` net** (`2,626.248 MT` clean) | Removed **`AED 5,791,128.89` (`100%`) double-count** in `K346`; fixed `53` tab-corrupted text dates and `4` copy-down weight errors (`3,248.968 → 2,626.248 MT`). |
| `Import` | 67 | `USD 3,254,450.22` (`J57`) + `769,845.19` (`J67` shifted bug) | [clean_import_shipments.csv](../data/processed/clean_import_shipments.csv)<br>[clean_import_payments.csv](../data/processed/clean_import_payments.csv) | **17**<br>**36** | **`USD 3,575,660.74` invoiced** (`6,107.030 MT`)<br>**`USD 2,992,840.26` paid** | Split side-by-side grid into two normalized tables; filled down multi-shipment headers; eliminated broken summary rows `57` & `67`. |
| `Services` | 240 | `AED 2,179,149.00` raw net | [clean_services.csv](../data/processed/clean_services.csv) | **171** | **`AED 290,208.93` OpEx net** + `133,500.00` CapEx + `2,088,782.43` pass-through | Separated `AED 1.78M` pass-through customs cargo valuation base and `AED 113.5k` pickup truck CapEx from `AED 290.2k` true direct service/logistics OpEx. |
| `Expenses` | 79 | `AED 471,903.85` *(no subtotal in raw)* | [clean_expenses.csv](../data/processed/clean_expenses.csv) | **63** | **`AED 471,053.85`** | `-AED 850.00` from merging duplicate `PENDING` accrual Row `58` into `CASH DEPOSIT` settlement Row `63` on accounting invoice `IN26016`. |
| `PAYMENT RECEIVABLE` | 120 | `AED 2,334,279.27` billed / `1,744,698.35` diff (`H56`) + `44,126.09` (`F120`) | [clean_receivables_2025.csv](../data/processed/clean_receivables_2025.csv) | **41** | **`AED 2,334,279.27` billed** / `1,157,772.79` posted / **`1,588,438.11` posted balance** | Dropped duplicate block rows `58–120` and fixed `H18` instalment bug (`-AED 132,821.20` fake balance on `SAL_INV_013`); flagged `AED 685,934.82` marked `STATUS=1` with blank cash receipt. |
| `PAYMENT PAYBLE` | 106 | `AED 2,782,404.24` billed / `2,159,048.51` paid | [clean_payables_2025.csv](../data/processed/clean_payables_2025.csv) | **96** | **`AED 2,782,404.24` billed** / **`2,303,313.91` reconciled paid** / **`970,102.84` balance** | Rescued **`+AED 122,625.59`** of paid cheques typed inside `CHEQUE NO` on `INV 431` (rows `61–62`) and computed **`AED 772,668.56`** of Dec-2025 unpaid balances left blank in Excel Col `I`. |
| *Master Entities* | *10 sheets* | *`115+` raw party/payee strings (`680` dirty text cells)* | [dim_counterparties.csv](../data/processed/dim_counterparties.csv) | **97** | **`97` unique corporate counterparties** | Consolidated `18` verified typo/suffix alias variants without merging distinct sister licenses (`Trading LLC` vs. `Industry LLC`). |

---

## 3. Detailed Summary of Cleaning Decisions

### 3.1 Missing Values — Context-Aware Handling (Never Blind Imputation!)
- **Merged Cells Unmerged Exactly (`PURCHASE` & `PAYMENT PAYBLE`):**
  - On `PURCHASE` Invoice `239`, merged range `K10:O12` left rows `11–12` (`10mm` and `12mm` MS Sheet) with `NaN` weights and amounts. Reading the formula inside `K10` (`=7.54+8.482+7.905`) and verifying steel plate density (`Length × Width × Thickness × 7.85`) recovered the exact line weights (`7.540`, `8.482`, `6.403 MT` at `AED 1,785/MT`), summing to `AED 42,709.69` net with zero error.
  - On `PAYMENT PAYBLE`, `8` merged ranges across multi-cheque invoices (`239`, `431`, and `[SUPPLIER_03]-7990-2025`) were unmerged by keeping `billed_net_of_cn_aed` on the primary row (`0.00` on sub-rows so invoice totals never double-count) while computing `invoice_balance_reconciled_aed` across the full cheque group.
- **Multi-Shipment Contract Headers Filled Down (`Import`):** Sub-shipment rows `23–25` and `36–37` inherited their parent contract's `supplier_party_id`, `origin_country`, `item_description`, `contract_key`, and `contract_date`.
- **Intentional Structural Blanks Preserved (`PURCHASE` & `SALSE` Feb–Sep 2026):** Because `QTY MT`, `QTY PCS`, `PRICE`, and `ITEM` were not recorded on invoice-summary rows from Feb 2026 onward, fabricating quantities or product names would violate data integrity. Instead, `product_category` is explicitly labeled `'Unspecified (Invoice Summary)'` and `is_line_item_detail = False`.
- **Formula / Blank Arithmetic Fixes:** Reconstructed `SALSE!M80` (`' '` → `AED 50,398.58`), filled blank zero-VAT on `Services!J48` (`0.00`), and populated missing `payment_date` on settled cash/TT `Expenses` rows (`63, 66–68`) from voucher date.

### 3.2 Duplicate Investigation — Domain Proof vs. Accidental Entry
- **Retained (`Export` — `8` identical line-item pairs):** Cross-checking invoice total weights (`37.6 MT`, `39.4 MT`, `39.5 MT`, `57.1 MT`, `62.2 MT`, `81.6 MT`) and matching `Export` rows `121–124` (`2 × 20.371 MT` + `2 × 20.454 MT`) to `PURCHASE` rows `57–58` (`=25.149+25.149` and `=25.252+25.252`) proved that GCC 24–20.2 MT trailer axle limits cause multi-truck shipments of identical bundles to appear as repeated lines on one Commercial Invoice.
- **Removed (`3` confirmed accidental duplicates):**
  1. `SALSE` Row `196`: Exact cell-for-cell duplicate of Row `194` (`SAL_DN_035`, `Sep-2026`, `AED 47,689.45` net).
  2. `PAYMENT RECEIVABLE` Rows `58–120`: Accidental copy-paste of the header and Row `2` (`SAL_INV_001`, `AED 44,126.09`) below Excel `Table1`.
  3. `Expenses` Row `58`: Unpaid `PENDING` accrual (`Apr-2026`) of monthly accounting invoice `IN26016` (`AED 850.00`), subsequently entered again as `CASH DEPOSIT` on `May-2026` (Row `63`). Merged into a single settled record (`expense_date = 2026-04`, `payment_date = 2026-05`).
- **Flagged for Management Audit (`is_suspected_duplicate_key = True`):**
  1. `SALSE` Row `195`: Reuses Delivery Note number `SAL_DN_034` on `Sep-2026` for `AED 492,150.00` (identical date, buyer, and amount to Row `197` `SAL_DN_036`, while only one `AED 492,150.00` purchase exists on `Sep-2026`). Preserved with flag until physical DN book confirmation.
  2. `Expenses` Rows `20 & 21`: Same typing receipt number on consecutive dates (`Sep-2025` and `Sep-2025`, `AED 266.05` each).

### 3.3 Date, Text, Unit & Weight Anomaly Standardization
- **All Dates Standardized to ISO-8601 (`YYYY-MM-DD`):** Derived `reporting_month` strictly from authoritative `inv_date` (eliminating `71` `"25-May" → 2025-05` errors and `4` month-bucket mismatches), parsed `53` tab-polluted `Export` date strings, fixed `4` New-Year `2025-01 → 2026-01` receipt dates in `PAYMENT RECEIVABLE`, rescued `3` Jan-2026 receipt dates mistyped into `CHEQ NO/TT` (rows `21–23`), fixed `Import` Row `19` `2025-11 → 2025-06`, fixed `Expenses` Row `59` `MAR-26` salary `2026-04 → 2026-03`, and parsed `PAYMENT PAYBLE` `'12-DEP-25' → 2025-09`.
- **Unit Price Basis & 5 Physical Weight Typos Fixed (With Raw Preserved):**
  - Tagged every purchase/sale row with `pricing_basis IN ('PER_MT', 'PER_PCS', 'INVOICE_LUMP_SUM')` and calculated standardized `effective_price_per_mt_aed = net_amount_aed / qty_mt_clean`.
  - Corrected `SALSE` Row `32` (`qty_mt_raw = 90.040 → qty_mt_clean = 7.322 MT` for `8` sheets of 12mm steel) and `4` copy-down weight errors in `Export` (rows `142, 158, 172, 201` where the weight cell above was copied without updating while `NET AMOUNT` was billed accurately).

### 3.4 Cross-Sheet Referential Integrity & PII Protection Verification
- **100% Foreign-Key Integrity Verified:** Automated `assert` checks in [03_clean_and_prepare_data.py](../scripts/03_clean_and_prepare_data.py) confirm `100%` parent-key match across:
  - `clean_sales_credit_notes.linked_sales_inv_no` → `clean_domestic_sales.document_no` (`6/6` lines, `3/3` invoices)
  - `clean_receivables_2025.sales_inv_no` → `clean_domestic_sales.document_no` (`41/41` lines, `35/35` invoices)
  - `clean_purchase_credit_notes.(supplier_party_id, linked_supplier_inv_no)` → `clean_purchases` (`5/5` lines, `4/4` invoices)
  - `clean_payables_2025` (`PURCHASE`) → `clean_purchases` (`48/48` lines, `40/40` invoices)
  - `clean_payables_2025` (`SERVICES`, numbered) → `clean_services` (`47/47` lines after fixing Row `66` `40082 → 40046`; `1` unnumbered `AED 4,700` bill explicitly tagged `UNNUMBERED_AP_ROW_84`)
- **Zero-PII Automated Scan Passed (`14/14` CSVs = `0` alerts):** All counterparties are mapped to `PARTY_001`..`PARTY_097`, salaries to `PAYROLL_POOL`, individual agents to `COMMISSION_AGENT_01`..`02`, cheques to `CHQ_001`..`CHQ_054`, tax IDs to `TAX_ID_01`..`04`, and deal tags to `DEAL_TAG_01`..`09`. The private lookup table resides exclusively in gitignored `data/internal/pii_anonymization_map.csv`.
