# Phase 5: SQL Financial & Operational Performance Analysis

**SQL Script (Deliverable 6):** [03_analytical_queries_mysql.sql](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/sql/03_analytical_queries_mysql.sql)  
**Verification Runner:** [05_run_and_verify_sql_analysis.py](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/scripts/05_run_and_verify_sql_analysis.py)  
**Exported Result Tables:** `reports/sql_results/q01_*.csv` through `q12b_*.csv` (14 verified result sets)

---

## 1. SQL Engineering & Governance Checklist

Every query in [03_analytical_queries_mysql.sql](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/sql/03_analytical_queries_mysql.sql) runs against our 18-table Third Normal Form (3NF) MySQL 8.0+ database (`steel_company_analytics`) and strictly enforces four engineering safeguards:

1. **Zero Join Fan-Out (`1-to-Many` Sibling Isolation):** Whenever an entity has multiple child tables (e.g., a customer has `domestic_sales_documents`, `sales_credit_notes`, and `export_invoices`; or an import contract has `import_shipments` and `import_payments`), each child table is **pre-aggregated inside its own CTE (`WITH ... AS`)** before joining on the parent Primary Key (`party_id` or `contract_key`).
2. **Verified Keys Only:** Every `INNER JOIN` and `LEFT JOIN` traverses a verified foreign-key relationship (`party_id`, `document_no`, `purchase_invoice_id`, `service_invoice_id`, `contract_key`). No unverified free-text joins were invented.
3. **Accounting Honesty (No False Profit Claims):** Because closing inventory (`USD 1.86M` / `AED 6.84M` tagged `IN STOCK JAN-26` plus `USD 1.30M` / `AED 4.76M` in open June 2026 mill contracts) and overhead items (yard/office rent, depreciation, bank/FX charges) are outside the workbook, `Sales − Purchases` is never presented as Gross or Net Profit.
4. **Full SQL Construct Coverage:**
   - `SELECT`, `WHERE`, `ORDER BY` (`Q01`–`Q12B`)
   - `GROUP BY` and `HAVING` (`Q05`, `Q07`, `Q11`, `Q12A`)
   - `INNER JOIN` and `LEFT JOIN` (`Q04`, `Q05`, `Q07`, `Q09`, `Q11`, `Q12A`, `Q12B`)
   - `CASE` expressions (`Q02`, `Q03`, `Q05`, `Q06`, `Q08`, `Q10`, `Q11`, `Q12A`, `Q12B`)
   - Scalar subqueries, derived tables, and multi-stage `CTE`s (`Q01`–`Q10`, `Q12B`)
   - Window functions: `LAG() OVER ()`, `SUM() OVER (PARTITION BY ...)`, `DENSE_RANK() OVER ()` (`Q02`, `Q03`, `Q04`, `Q05`, `Q06`, `Q07`, `Q08`, `Q09B`)
   - Aggregate functions: `SUM`, `COUNT`, `AVG`, `MIN`, `MAX`, `ROUND` (`Q01`–`Q12B`)

---

## 2. Executive KPI Scorecard (`[Q01]`)

| KPI Code | KPI Name | Currency | Verified Value | Records | Scope & Accounting Limitation |
| :--- | :--- | :---: | ---: | ---: | :--- |
| `KPI_01A` | Gross Domestic Revenue (Excl. VAT, Pre-Returns) | AED | `16,603,360.70` | 143 docs | 106 Tax Invoices (`13,680,048.16`) + 37 Aug–Sep 2026 Delivery Notes (`2,923,312.54`) |
| `KPI_01B` | Domestic Sales Returns (`CN PRIME` Excl. VAT) | AED | `-160,838.00` | 3 CNs | Reverses 100% of July 2026 invoices `INV/045`, `INV/055`, and `INV/082` |
| `KPI_01C` | Export Sales Revenue (Zero-Rated KSA Overland) | AED | `6,813,092.82` | 63 docs | `3,242.282 MT` clean shipped overland to Riyadh, Saudi Arabia (`0%` VAT) |
| **`KPI_01_TOTAL`** | **Total Net Sales Revenue (Domestic Net + Export)** | **AED** | **`23,255,615.52`** | **206 docs** | **May 2025 – Sep 15, 2026 active top-line revenue (excl. 5% UAE output VAT)** |
| `KPI_02A` | Net Domestic Steel Purchases (Net of `CN PARTY`) | AED | `13,742,157.06` | 102 bills | `13,837,003.61` gross net-of-VAT purchases minus `94,846.55` supplier CNs |
| `KPI_02B_USD` | Overseas Mill Import Shipments (CIF/CFR Value) | USD | `4,206,659.69` | 17 ships | `7,539.543 MT` across 12 contracts (`AED 15,448,957.71` at `3.6725` USD peg) |
| `KPI_03A` | Direct Logistics, Slitting, Duty & Clearing OpEx | AED | `341,422.27` | 170 lines | Excludes `AED 2,088,782.43` customs cargo valuation base & `AED 133,500` vehicle CapEx |
| `KPI_03B` | General, Admin, Aggregated Payroll & Commissions | AED | `554,181.00` | 63 rows | Payroll (`360,000`) + Commissions (`155,812`) + Admin/Visa/License (`38,369`) |
| **`KPI_03_TOTAL`** | **Total Verified Operating Expenses** | **AED** | **`895,603.27`** | **233 rows** | **`3.85%` of Net Revenue; partial OpEx (excludes unrecorded rent/depreciation/bank fees)** |
| `KPI_10` | Customer Payments Received (Cash-Posted 2025 AR) | AED | `1,362,085.64` | 25 rows | Covers 2025 domestic invoices (`AED 3.23M` gross); 2026 AR ledger not in workbook |
| `KPI_11` | Verified Payments Made (2025 AP + Import Wires + SG&A) | AED | `16,193,357.46` | 174 rows | `2,709,781.07` (2025 AP) + `12,930,830.41` (Import wires) + `552,746.00` (paid SG&A) |
| `KPI_12` | Outstanding 2025 Customer Receivables (Unposted) | AED | `1,868,750.72` | 20 rows | `464.6k` Open + `468.5k` PDC in Hand + `949.4k` Marked Paid (Unposted) − `13.8k` offset |
| `KPI_13` | Outstanding Supplier Payables (2025 AP + Open Imports) | AED | `3,659,424.77` | 15 items | `1,141,297.46` (2025 domestic AP) + `2,518,127.30` (`\$685,671.15` net open mill contracts) |

---

## 3. Summary of Verified SQL Findings Across All 9 Topics

### Topic 1: Monthly & Yearly Sales Trends (`[Q02]` & `[Q03]`)
- **2025 Ramp-Up (`AED 8,296,061.28` across 8 months, May–Dec 2025):** Exports to Riyadh drove **`62.91%` (`AED 5,219,074.30`)** of 2025 net revenue while UAE domestic tax invoices contributed **`37.09%` (`AED 3,076,986.98`)**. Monthly sales peaked in **Dec 2025 at `AED 4,306,682.46`** (`+275.42%` MoM).
- **2026 YTD Pivot to UAE Domestic Market (`AED 14,959,554.24` across Jan – Sep 15, 2026):** After **`AED 1,594,018.52`** of KSA exports in Jan 2026, export invoicing paused completely from Feb–Sep 2026 (`0.00` export revenue), while domestic revenue surged **`3.8x`** vs. 2025 (`AED 13,365,535.72` net of `AED 160,838.00` July credit notes, or **`89.34%`** of 2026 YTD sales).
- **Single Peak Month & Billing Regime Shift:** **Mar 2026 (`AED 5,072,503.69`, `+402.37%` MoM)** was the company's highest revenue month (`21.8%` of lifetime revenue), followed by a sharp April trough (`AED 66,457.35`, `-98.69%` MoM). From **Aug 2026 (`AED 1,361,570.38`)** through **Sep 1–15, 2026 (`AED 1,561,742.16` partial 15-day month)**, 100% of domestic dispatches were logged on **Delivery Notes (`DN`)** without formal Tax Invoice numbers — a `AED 2.92M` net (`AED 3.07M` gross) billing-to-invoicing control gap.

### Topic 2: Procurement Trends — Local Stockists vs. Direct Mill Imports (`[Q04]`)
- **Total Combined Steel Procurement (`AED 29,191,114.76` net of CNs):** Split **`52.92%` (`AED 15,448,957.71` / `USD 4,206,659.69`)** via bulk overseas mill imports (`7,539.543 MT`) and **`47.08%` (`AED 13,742,157.06`)** via UAE domestic stockists (`1,862.895 MT` net known across May 2025 – Jan 2026; unitemized thereafter).
- **Wave Procurement Pattern:** Direct Chinese mill arrivals clustered in four heavy bulk waves — **Aug–Nov 2025 (`USD 2.02M` / `3,771.05 MT`)**, **Jan 2026 (`USD 0.79M` / `1,373.71 MT`)**, and **Jun 2026 (`USD 1.30M` / `2,210.06 MT`)** — whereas domestic UAE stockist buying accelerated continuously in **Mar 2026 (`AED 3.48M`)** and **Jul–Sep 2026 (`AED 5.14M` across 2.5 months)** to fulfill domestic UAE demand.

### Topic 3: Customer Revenue Concentration & Pareto Analysis (`[Q05]`)
- **High Top-Heavy Concentration (`49` active net-positive customers; `1` customer `PARTY_037` had both of its Apr-2026 invoices reversed 100% in Jul-2026 to `0.00` — leaving `49` revenue-generating accounts out of `50` billed):**
  - **Top 2 customers** (`PARTY_006` in Dubai at `AED 3,877,133.62` [`16.67%`] and `PARTY_064` in Riyadh at `AED 3,188,096.57` [`13.71%`]) generate **`30.38%` (`AED 7.07M`)** of total company revenue.
  - **Top 5 customers** generate **`53.88%` (`AED 12.53M`)** of revenue.
  - **Top 12 customers** (`24.5%` of active buyers) generate **`79.21%` (`AED 18.42M`)** of total net revenue — a textbook **80/20 Pareto distribution**, while the bottom `27` Tier-C accounts combined contribute just `5.09%`.
- **Dual-Role Counterparty Discovery:** `7` of the Top `23` customers (`PARTY_006`, `PARTY_005`, `PARTY_008`, `PARTY_009`, `PARTY_001`, `PARTY_002`, `PARTY_014`, `PARTY_003` — 8 accounts overall in `Q05`) are **dual-role steel traders** (`is_dual_role_trader = 1`) who both buy from and sell to the company, accounting for **`AED 9,218,356.26` (`39.64%`)** of total net sales!

### Topic 4: Sales by Product Category & Realized `AED/MT` Pricing (`[Q06]`)
- **KSA Export Product Mix (`100%` itemized across `3,242.282 MT`):** Dominated by **Hot-Rolled (HR) Sheet** (`2,798.023 MT`, `AED 5,785,375.72`, **`84.92%`** of export revenue at **`AED 2,067.67 / MT`**), followed by **Mild Steel (MS) Sheet** (`181.496 MT` @ `AED 2,279.94 / MT`), **Seamless & Line Pipe** (`98.911 MT` @ `AED 2,458.58 / MT`), **HR Chequered Sheet** (`104.977 MT` @ `AED 2,288.78 / MT`), and **HR Heavy Plate** (`58.875 MT` @ `AED 2,216.02 / MT`).
- **UAE Domestic Product Mix (`1,624.653 MT` itemized + `AED 12.86M` summary-only):** On itemized May 2025 – Jan 2026 lines (`AED 3.74M`), **HR Sheet** realized **`AED 2,061.33 / MT`** (`609.920 MT`) — virtually identical to export HR Sheet pricing (`AED 2,067.67 / MT`) — while higher-value **Galvanized (GI) Coil & Slit** realized **`AED 2,552.82 / MT`**, **Tubes & Hollow Sections** **`AED 2,628.19 / MT`**, and **Structural Beams & Angles** **`AED 2,862.33 / MT`**. Separating the `101` Feb–Sep 2026 `'Unspecified (Invoice Summary)'` lines (`AED 12,863,984.04`, `77.48%` of gross domestic revenue) via `CASE` prevented dividing summary revenue by zero weight.

### Topic 5: Supplier Purchase Performance (`[Q07]`)
- **16 Major Suppliers (`>= AED 100k` net spend) represent `99.0%` of total steel procurement:**
  - **#1 Overall (`PARTY_067`, China Mill):** `8` shipments, `3,300.117 MT`, **`AED 6,336,383.90`** (`21.92%` of total steel spend).
  - **#2 Overall (`PARTY_070`, China Mill):** `2` large Jun-2026 HR Coil shipments, `2,210.060 MT`, **`AED 4,759,749.02`** (`16.47%`).
  - **#3 Overall & #1 Domestic (`PARTY_006`, Dubai Dual-Role Trader):** `8` invoices totaling **`AED 4,375,000.59`** (`15.14%`) — the same entity that is also our **#1 Customer (`AED 3.88M` sales)**!
  - **#5 Overall & #2 Domestic (`PARTY_001`, Dubai Dual-Role Trader):** `33` invoices, `1,434.904 MT` net, **`AED 3,153,107.03`** (`0.71%` return rate, `25.1` avg PDC credit days).
  - **Highest Return Rate (`PARTY_003`, Dubai):** `AED 72,359.40` of credit notes against `AED 891,659.50` gross purchases (**`8.12%` return rate**), compensated by longer **`56.0`-day** PDC credit terms.

### Topic 6: Monthly Operating Expenses & Cost Reclassification (`[Q08]`)
- Isolating **`AED 2,088,782.43`** of pass-through import cargo customs valuation principal (Nov 2025 – Feb 2026) and **`AED 133,500.00`** of Feb 2026 6-ton pickup truck CapEx reduced apparent `Services` + `Expenses` spend from `AED 3,117,885.70` down to **`AED 895,603.27` of True Operating Expenses (`3.85%` of Net Revenue)**:
  - **Aggregated Payroll & Salaries (`PAYROLL_POOL`):** `AED 360,000.00` (`40.20%` of verified OpEx), stepping up from `AED 3,000/mo` (May–Aug 2025) to `AED 33,000/mo` (Sep 2025 – Jan 2026), peaking at `AED 63,000` in Feb 2026 (two salary runs booked in Feb while Apr 2026 had zero), and stabilizing at `AED 30,000/mo` thereafter.
  - **Direct Logistics, Slitting, Duty & Clearing Commission:** `AED 341,422.27` (`38.12%`), peaking during heavy cross-border dispatch/arrival months (`AED 55,881.99` in Oct 2025 and `AED 63,041.42` in May 2026).
  - **Sales Commissions:** `AED 155,812.00` (`17.40%`), concentrated in Apr 2026 (`AED 114,750.00` following the Mar 2026 `AED 5.07M` sales spike) and Aug 2026 (`AED 26,362.00`).
  - **Admin, Visa, Trade License & PRO Typing:** `AED 38,369.00` (`4.28%`), peaking in Mar 2026 (`AED 21,741.00` annual license renewal & visa costs).

### Topic 7: Import vs. Export Cross-Border Dynamics & Inventory Proof (`[Q09]` & `[Q09B]`)
- **Import Unit Cost vs. Export Realization (`[Q09]`):** Across `7,539.543 MT` imported, average landed CIF mill invoice value ranged from **`AED 1,808.77 – 2,380.15 / MT`** (`USD 492 – 648 / MT` depending on HR Sheet vs. GI Coil / Seamless Pipe mix), while overland exports to Riyadh (`3,242.282 MT`) realized **`AED 2,034.20 – 2,414.25 / MT`** (weighted average **`AED 2,101.33 / MT`**).
- **Stock Disposition Breakdown (`[Q09B]`):** Out of `USD 4,206,659.69` (`AED 15.45M`) imported:
  - Only **`24.87%` (`2,115.095 MT`, `USD 1,046,119.42` / `AED 3.84M`)** was explicitly tagged `SOLD`.
  - **`44.29%` (`3,214.388 MT`, `USD 1,863,003.80` / `AED 6.84M`)** was tagged `IN STOCK JAN-26`.
  - **`30.81%` (`2,210.060 MT`, `USD 1,296,051.47` / `AED 4.76M`)** sits in two `OPEN_ORDER` Jun-2026 Chinese HR Coil contracts.

### Topic 8 & 9: Cash Settlement Methods & Outstanding Balances (`[Q10]`, `[Q11]`, `[Q12A]`, `[Q12B]`)
- **Customer Receivables Reconciliation (`[Q11]`):** Grouping `receivables_2025` by `customer_party_id` proved that **`PARTY_014`** has an exact **`AED 0.00` net balance** across `INV/004`, `INV/005`, and `INV/006` (`AED 145,923.75` billed vs. `AED 145,923.75` collected across lump-sum payments, automatically netting out the `-AED 17,561.20` overpayment on `INV/004` against `+3,795.70` and `+13,765.50` on `INV/005–006`!). The entire **`AED 1,868,750.72`** unposted 2025 AR balance sits across **6 customers**:
  - **Bookkeeping Posting Backlog (`AED 949,390.75`, `50.8%` of unposted AR):** `PARTY_028` (`AED 495,385.71`), `PARTY_031` (`AED 335,779.76`), and `PARTY_024` (`AED 118,225.28`) are already flagged `STATUS = 1` with cheque references / `RECEIVED` remarks, meaning cash/cheques were collected but never typed into the `RECEIVED AMOUNT` column.
  - **PDC Cheques in Hand (`AED 468,530.50`, `25.1%`):** `PARTY_005` (`3` cheques in hand awaiting clearance).
  - **True Open Unpaid 2025 AR (`AED 450,829.47` net customer exposure, `24.1%`):** `PARTY_008` (`AED 418,241.67` across 4 Dec-2025 invoices on ~86-day terms) and `PARTY_029` (`AED 32,587.80`).
- **Domestic Supplier Payables (`[Q12A]`):** Out of `AED 3,851,078.53` tracked 2025 AP, **`AED 2,709,781.07` (`70.4%`)** is reconciled paid, leaving **`AED 1,141,297.46`** across just **4 vendors** — led by **`PARTY_001` (`AED 1,110,985.95` = `1,069,437.45` open Dec-2025 steel bills + `41,548.50` unposted issued cheque)** and **`PARTY_003` (`AED 24,283.35` unposted issued cheque)**.
- **Overseas Mill Contract Balances (`[Q12B]`):** All 10 contracts from 2025 – Apr 2026 (`USD 2,910,608.22`) are **100% settled** (within `-$0.32` cumulative bank wire rounding: `+$0.40` on `CNPF20251104` and `-$0.72` on `CNPF20250812`). The entire **`USD 685,671.47` (`AED 2,518,128.47`)** open mill liability belongs to the two **March/June 2026 contracts with `PARTY_070`** (`FGQXE260307HK-PFGST-600` owing `USD 346,514.72` after a `USD 31,380` advance, and `FGQXE260307HK-PFGST-1500` owing `USD 339,156.75` after `USD 579,000` in advances).
