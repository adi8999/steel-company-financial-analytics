# Phase 3 — Final Four-Layer Data Reconciliation & QA Report

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


**Project:** End-to-End Steel Company Business & Financial Performance Analytics  
**Automated Audit Script:** [`10_cross_layer_kpi_reconciliation.py`](../scripts/10_cross_layer_kpi_reconciliation.py) (`28` automated checks — retained all `21` original checks + added `7` new checks covering Exports, Open Order MT, Combined AP, 17-Month Revenue Parity, Top-5 Concentration & Matched-Lot Margin)  
**Machine-Readable Audit Export:** [`phase10_four_layer_reconciliation.csv`](../reports/eda_tables/phase10_four_layer_reconciliation.csv)  
**Source Workbook Integrity:** `data/raw/2-ALL REPORT.xlsx` — **UNCHANGED** (`SHA-256: 27c3e0e441263d1435f9f1f88eeadd0c975d2943db8e3ddbb5aae6f33e1d0ca0`)

> [!NOTE]
> **Layer 3 Scope Note:** Layer 3 SQL verification executed against the verified SQLite 3.53 mirror (`data/processed/steel_analytics.db`, `18` tables, `27` FKs, `1,595` rows); live native MySQL execution remains **`PENDING`** pending local authentication (see [`15_native_mysql_execution_and_validation_report.md`](15_native_mysql_execution_and_validation_report.md)). All reconciliation below validates the **exact underlying cleaned datasets** prior to producing the Option B public-safe portfolio edition in Phases 6–8.

---

## 1. Executive Reconciliation Summary

| Validation Dimension | Result |
| :--- | :--- |
| **Automated Cross-Layer Checks Executed** | **28 / 28 PASSED (`100%`)** |
| **Checks with Literal `0.00` Drift Across Python, SQL & Dashboard** | **25 / 28** (incl. all `17` monthly revenue buckets) |
| **Checks with Documented Currency-Peg Rounding (`<= AED 0.04` / `USD 0.01`)** | **3 / 28** (`36` individual USD→AED `@ 3.6725` wire conversions) |
| **Business Logic Invariants Verified** | **8 / 8 PASSED** |
| **Dashboard 11-Page & Filter Stress Test** | **PASS** (`11/11` pages, `60` KPIs, `10` SVGs, `12` tables, `Year=2026`, Empty-Slice on all `11` pages, Reset, `3` Aging dates → `0` JS errors, `0` `undefined`/`NaN`) |

---

## 2. Complete 28-Check Four-Layer Reconciliation Matrix

| # | Check Name | Unit | Expected Source (L1 Raw / L2 Python) | Actual Result (L3 SQL / L4 Dashboard) | Max Clean Drift (L2–L4) | Status | Explanation |
|---:|---|---|---:|---:|---:|:---:|---|
| 1 | Active Domestic Sales Lines | rows | Raw `175` / Py `174` | SQL `174` / Dash `174` | `0` | **PASS** | Removed 1 exact duplicate (`SALSE` Row 196) |
| 2 | Export Invoice Lines | rows | Raw `271` / Py `271` | SQL `271` / Dash `271` | `0` | **PASS** | Exact 1:1 across all 4 layers (5 subtotal rows excluded) |
| 3 | Total Net Sales Revenue | AED | Raw `25,606,091.54` / Py `19,767,273.22` | SQL `19,767,273.22` / Dash `19,767,273.22` | `0.00` | **PASS** | Raw `Export!K346` doubled Exports (`+5.79M`) + Row 196 dup (`+47.7k`) *(Option B generalized)* |
| 4 | Net Domestic Steel Purchases | AED | Raw `11,607,337.87` / Py `11,680,833.49` | SQL `11,680,833.49` / Dash `11,680,833.49` | `0.00` | **PASS** | Raw `CN PARTY!M22` doubled CN subtotals (`-73.5k` raw understatement) |
| 5 | Overseas Mill Imports (CIF) | USD | Raw `3,575,660.74` / Py `3,575,660.73` | SQL `3,575,660.73` / Dash `3,575,660.73` | `0.00` | **PASS** | Exact 1:1 across Layers 2–4 (`17` shipments, `12` contracts) |
| 6 | Combined Steel Procurement | AED | Raw `24,738,951.92` / Py `24,812,447.51` | SQL `24,812,447.51` / Dash `24,812,447.51` | `0.00` | **PASS** | Exact UAE + Import `@ 3.6725` peg across Layers 2–4 |
| 7 | Total Verified Operating Expenses | AED | Raw `2,651,052.85` / Py `761,262.82` | SQL `761,262.82` / Dash `761,262.82` | `0.00` | **PASS** | Excluded `-1.78M` customs cargo base, `-113.5k` truck CapEx, `-0.85k` dup accrual |
| 8 | Customer Payments Received (2025 AR) | AED | Raw `1,157,772.79` / Py `1,157,772.80` | SQL `1,157,772.80` / Dash `1,157,772.80` | `0.00` | **PASS** | Exact 1:1 across Layers 2–4 (dup copy-paste block rows 58–120 dropped) |
| 9 | Unposted 2025 Customer Receivables | AED | Raw `1,588,438.11` / Py `1,588,438.12` | SQL `1,588,438.12` / Dash `1,588,438.12` | `0.00` | **PASS** | Exact 1:1 across Layers 2–4 (`807.0k` backlog + `398.3k` PDC + `383.2k` true open) |
| 10 | 2025 Domestic AP Reconciled Paid | AED | Raw `2,159,048.51` / Py `2,303,313.91` | SQL `2,303,313.91` / Dash `2,303,313.91` | `0.00` | **PASS** | Rescued `+AED 144,265.40` cheque amounts from `CHEQUE NO` text |
| 11 | 2025 Domestic AP Outstanding | AED | Raw blank / Py `970,102.84` | SQL `970,102.84` / Dash `970,102.84` | `0.00` | **PASS** | Computed dynamically across blank Dec-2025 balance cells |
| 12 | Overseas Mill USD Wires Made | USD | Raw `2,992,840.26` / Py `2,992,840.26` | SQL `2,992,840.26` / Dash `2,992,840.26` | `0.00` | **PASS** | Exact across Layers 1–4 (`36` USD wire tranches) |
| 13 | Open Overseas Mill Payables (Peg) | AED | Raw `2,140,408.20` / Py `2,140,408.17` | SQL `2,140,408.17` / Dash `2,140,408.18` | `0.01` | **PASS** | `AED 0.01` half-cent rounding across 36 individual wire conversions |
| 14 | Top Customer (`PARTY_006`) | AED | Raw split / Py `3,295,563.58` | SQL `3,295,563.58` / Dash `3,295,563.58` | `0.00` | **PASS** | Identical across Layers 2–4 after alias consolidation |
| 15 | Top Supplier (`PARTY_067`) | AED | Raw USD / Py `5,385,926.28` | SQL `5,385,926.28` / Dash `5,385,926.28` | `0.00` | **PASS** | Identical across Layers 2–4 |
| 16 | Physical Inventory Value (`IN STOCK JAN-26`) | AED | Raw text / Py `5,815,599.24` | SQL `5,815,599.24` / Dash `5,815,599.24` | `0.00` | **PASS** | Strictly separated from Open POs (`9` received lots; Jan-26 snapshot) |
| 17 | Physical Inventory Weight (`IN STOCK JAN-26`) | MT | Raw text / Py `2,603.654` | SQL `2,603.654` / Dash `2,603.654` | `0.000` | **PASS** | Identical across Layers 2–4 |
| 18 | Open Purchase Orders Value (`OPEN_ORDER`) | AED | Raw text / Py `4,045,786.67` | SQL `4,045,786.67` / Dash `4,045,786.67` | `0.00` | **PASS** | Strictly separated from Physical Stock (`2` Jun-26 HR Coil orders) |
| 19 | Invoice-Level AR Aging Total (2025 AR) | AED | Raw `1,588,438.11` / Py `1,588,438.12` | SQL `1,588,438.12` / Dash `1,588,438.12` | `0.00` | **PASS** | Customer-netted invoice rollup nets `PARTY_014` & 2-tranche `SAL_INV_013` to `0.00` |
| 20 | Invoice-Level AP Aging Total (2025 AP) | AED | Raw blank / Py `970,102.84` | SQL `970,102.84` / Dash `970,102.84` | `0.00` | **PASS** | Excludes `PAID_RECONCILED` cross-invoice offset (`+1,071.00`) |
| 21 | Net Recorded Cash Movement | AED | Multi-tab / Py `-12,606,581.06` | SQL `-12,606,581.06` / Dash `-12,606,581.06` | `0.00` | **PASS** | Partial sub-ledger inflows minus outflows only (not GAAP cash flow) |
| 22 | KSA Export Revenue (Zero-Rated) | AED | Raw `11,582,257.79` / Py `5,791,128.96` | SQL `5,791,128.96` / Dash `5,791,128.96` | `0.00` | **PASS** | Raw `K346` subtotal bug removed; exact match across Layers 2–4 |
| 23 | Open Purchase Orders Weight (`OPEN_ORDER`) | MT | Raw text / Py `1,790.149` | SQL `1,790.149` / Dash `1,790.149` | `0.000` | **PASS** | Exact `1,790.149 MT` across Layers 2–4 |
| 24 | Combined Outstanding Payables | AED | Multi-tab / Py `3,110,511.01` | SQL `3,110,511.01` / Dash `3,110,511.02` | `0.01` | **PASS** | `970,102.84` (2025 AP) + `2,140,408.17–.18` (Open Mill); `AED 0.01` wire rounding |
| 25 | Monthly Revenue 17-Month Parity (Max Drift) | AED | Py `17` months | SQL `max_drift=0.00` / Dash `max_drift=0.00` | `0.00` | **PASS** | Every single month from `2025-05` to `2026-09*` matches to `AED 0.00` |
| 26 | Top 5 Customer Concentration Share | % | Py `53.88%` | SQL `53.88%` / Dash `53.88%` | `0.00` | **PASS** | Exact match (`PARTY_006, 064, 055, 061, 005`) |
| 27 | Top 5 Supplier Concentration Share | % | Py `75.84%` | SQL `75.84%` / Dash `75.84%` | `0.00` | **PASS** | Exact match (`PARTY_067, 070, 006, 065, 001`) |
| 28 | Matched-Lot Blended Physical Margin | % | Py EDA `7.40%` (`32` lots) | Dash `7.40%` (`460.598 MT`) | `0.00` | **PASS** | Partial matched-lot trading spread only; never presented as net profit |

---

## 3. Business Logic Validation Checklist (`8 / 8 PASS`)

| # | Business Logic Rule | Verification Evidence | Status |
|---:|---|---| :---: |
| 1 | **No Double-Counting** | Removed `Export!K346` (`+AED 5.79M`), `CN PARTY!M22` (`+AED 73.5k`), and AR copy-paste block (rows `58–120`); SQL `[V04]` header-to-line drift = `AED 0.00 / USD 0.00`. | **PASS** |
| 2 | **No Duplicate Transactions** | Removed verified duplicate `SALSE` Row 196 (`AED 47,689.45`), merged duplicate `Expenses` accrual (`AED 850.00`), and explicitly flagged reused key `SAL_DN_034` (`[V02]`). | **PASS** |
| 3 | **Correct Currency Conversion** | All `17` USD import shipments and `36` USD wire tranches converted at official UAE peg `1 USD = 3.6725 AED`; Page 5 explicitly prohibits comparing raw USD vs. AED. | **PASS** |
| 4 | **Partial Period Handling** | `2026-09*` (15 days to `2026-09-15`) excluded from full-month MoM; YoY computed strictly on matched calendar windows (`May–Aug`, `Apr–Aug`, `Jun–Aug`). | **PASS** |
| 5 | **Invoice-Level Aging Conservation** | Customer-netted invoice rollup conserves 100% of AR (`AED 1,588,438.11`) and AP (`AED 970,102.84`) without phantom tranche balances. | **PASS** |
| 6 | **Physical Stock vs. Open PO Separation** | Physical Inventory (`AED 5.81M / 2,603.7 MT / 9 lots`, Jan-26 snapshot) and Open Purchase Orders (`AED 4.05M / 1,790.2 MT / 2 orders`) separated across Pages 1, 5, 7, and 11. | **PASS** |
| 7 | **Sales vs. Cash Receipts Distinction** | Net Sales (`AED 19.77M`) strictly separated from Recorded 2025 AR Cash Receipts (`AED 1.16M`), with prominent Page 10 cash-flow boundary caveat. | **PASS** |
| 8 | **Expenses vs. Pass-Through / CapEx** | `AED 1,775,465.07` customs cargo valuation base and `AED 113,475.00` pickup truck CapEx reclassified out of `Services`, isolating Verified OpEx at `AED 761,262.78`. | **PASS** |

---

## 4. Dashboard Runtime & UX QA Verification (`PASS`)

- **All 11 Pages Rendered (`1`–`11`):** `60` KPI cards, `10` interactive SVG charts, `12` data tables → **`0` JavaScript errors**, **`0` `undefined` or `NaN` values**.
- **Global Filter & Empty-Slice Stress Test:** Tested `Year=2026` across all `11` pages, **Empty-Slice (`KSA Export + 2026-06..2026-08`) across all `11` pages**, and **`Reset Filters`** (restored exact unfiltered totals `AED 19.77M` / `AED 5.81M` / `AED 4.05M`).
- **Page 8 Aging Toggle Verification:** Tested `2026-09-15`, `2026-03-31`, and `2025-12-31` → `0` errors, exact bucket conservation.
- **Responsive Layout Verification:** Visual Chrome Headless inspection confirmed balanced desktop (`1440px`) 4+3 / 3+2 executive grids and stacked 1-column mobile (`390px`) layout.
