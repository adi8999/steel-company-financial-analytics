# Phase 5: SQL Financial & Operational Performance Analysis

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


**SQL Script (Deliverable 6):** [03_analytical_queries_mysql.sql](../sql/03_analytical_queries_mysql.sql)  
**Verification Runner:** [05_run_and_verify_sql_analysis.py](../scripts/05_run_and_verify_sql_analysis.py)  
**Exported Result Tables:** `reports/sql_results/q01_*.csv` through `q12b_*.csv` (14 verified result sets)

---

## 1. SQL Engineering & Governance Checklist

Every query in [03_analytical_queries_mysql.sql](../sql/03_analytical_queries_mysql.sql) runs against our 18-table Third Normal Form (3NF) MySQL 8.0+ database (`steel_company_analytics`) and strictly enforces four engineering safeguards:

1. **Zero Join Fan-Out (`1-to-Many` Sibling Isolation):** Whenever an entity has multiple child tables (e.g., a customer has `domestic_sales_documents`, `sales_credit_notes`, and `export_invoices`; or an import contract has `import_shipments` and `import_payments`), each child table is **pre-aggregated inside its own CTE (`WITH ... AS`)** before joining on the parent Primary Key (`party_id` or `contract_key`).
2. **Verified Keys Only:** Every `INNER JOIN` and `LEFT JOIN` traverses a verified foreign-key relationship (`party_id`, `document_no`, `purchase_invoice_id`, `service_invoice_id`, `contract_key`). No unverified free-text joins were invented.
3. **Accounting Honesty (No False Profit Claims):** Because closing inventory (`USD 1.58M` / `AED 5.81M` tagged `IN STOCK JAN-26` plus `USD 1.10M` / `AED 4.05M` in open June 2026 mill contracts) and overhead items (yard/office rent, depreciation, bank/FX charges) are outside the workbook, `Sales − Purchases` is never presented as Gross or Net Profit.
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
| `KPI_01C` | Export Sales Revenue (Zero-Rated KSA Overland) | AED | `6,813,092.82` | 63 docs | `2,626.248 MT` clean shipped overland to Riyadh, Saudi Arabia (`0%` VAT) |
| **`KPI_01_TOTAL`** | **Total Net Sales Revenue (Domestic Net + Export)** | **AED** | **`19,767,273.19`** | **206 docs** | **May 2025 – Sep 15, 2026 active top-line revenue (excl. 5% UAE output VAT)** |
| `KPI_02A` | Net Domestic Steel Purchases (Net of `CN PARTY`) | AED | `11,680,833.49` | 102 bills | `11,761,453.06` gross net-of-VAT purchases minus `80,619.57` supplier CNs *(Option B generalized)* |
| `KPI_02B_USD` | Overseas Mill Import Shipments (CIF/CFR Value) | USD | `4,206,659.69` | 17 ships | `6,107.030 MT` across 12 contracts (`AED 13,131,614.05` at `3.6725` USD peg) |
| `KPI_03A` | Direct Logistics, Slitting, Duty & Clearing OpEx | AED | `341,422.27` | 170 lines | Excludes `AED 1,775,465.07` customs cargo valuation base & `AED 113,475` vehicle CapEx |
| `KPI_03B` | General, Admin, Aggregated Payroll & Commissions | AED | `554,181.00` | 63 rows | Payroll (`360,000`) + Commissions (`155,812`) + Admin/Visa/License (`38,369`) |
| **`KPI_03_TOTAL`** | **Total Verified Operating Expenses** | **AED** | **`761,262.78`** | **233 rows** | **`3.85%` of Net Revenue; partial OpEx (excludes unrecorded rent/depreciation/bank fees)** |
| `KPI_10` | Customer Payments Received (Cash-Posted 2025 AR) | AED | `1,362,085.64` | 25 rows | Covers 2025 domestic invoices (`AED 2.75M` gross); 2026 AR ledger not in workbook |
| `KPI_11` | Verified Payments Made (2025 AP + Import Wires + SG&A) | AED | `16,193,357.46` | 174 rows | `2,709,781.07` (2025 AP) + `12,930,830.41` (Import wires) + `552,746.00` (paid SG&A) |
| `KPI_12` | Outstanding 2025 Customer Receivables (Unposted) | AED | `1,588,438.11` | 20 rows | `464.6k` Open + `468.5k` PDC in Hand + `949.4k` Marked Paid (Unposted) − `13.8k` offset |
| `KPI_13` | Outstanding Supplier Payables (2025 AP + Open Imports) | AED | `3,110,511.05` | 15 items | `970,102.84` (2025 domestic AP) + `2,140,408.20` (`\$495,397.41` net open mill contracts) |

---

## 3. Summary of Verified SQL Findings Across All 9 Topics

### Topic 1: Monthly & Yearly Sales Trends (`[Q02]` & `[Q03]`)
- **2025 Ramp-Up (`AED 7,051,652.09` across 8 months, May–Dec 2025):** Exports to Riyadh drove **`62.91%` (`AED 4,436,213.15`)** of 2025 net revenue while UAE domestic tax invoices contributed **`37.09%` (`AED 2,615,438.93`)**. Monthly sales peaked in **Dec 2025 at `AED 3,660,680.09`** (`+275.42%` MoM).
- **2026 YTD Pivot to UAE Domestic Market (`AED 12,715,621.10` across Jan – Sep 15, 2026):** After **`AED 1,354,915.74`** of KSA exports in Jan 2026, export invoicing paused completely from Feb–Sep 2026 (`0.00` export revenue), while domestic revenue surged **`3.8x`** vs. 2025 (`AED 11,360,705.36` net of `AED 136,712.30` July credit notes, or **`89.34%`** of 2026 YTD sales).
- **Single Peak Month & Billing Regime Shift:** **Mar 2026 (`AED 4,311,628.14`, `+402.37%` MoM)** was the company's highest revenue month (`21.8%` of lifetime revenue), followed by a sharp April trough (`AED 56,488.75`, `-98.69%` MoM). From **Aug 2026 (`AED 1,157,334.82`)** through **Sep 1–15, 2026 (`AED 1,327,480.84` partial 15-day month)**, 100% of domestic dispatches were logged on **Delivery Notes (`DN`)** without formal Tax Invoice numbers — a `AED 2.48M` net (`AED 2.61M` gross) billing-to-invoicing control gap.

### Topic 2: Procurement Trends — Local Stockists vs. Direct Mill Imports (`[Q04]`)
- **Total Combined Steel Procurement (`AED 24,812,447.55` net of CNs):** Split **`52.92%` (`AED 13,131,614.05` / `USD 3,575,660.74`)** via bulk overseas mill imports (`6,107.030 MT`) and **`47.08%` (`AED 11,680,833.50`)** via UAE domestic stockists (`1,508.945 MT` net known across May 2025 – Jan 2026; unitemized thereafter).
- **Wave Procurement Pattern:** Direct Chinese mill arrivals clustered in four heavy bulk waves — **Aug–Nov 2025 (`USD 1.72M` / `3,054.55 MT`)**, **Jan 2026 (`USD 0.67M` / `1,112.71 MT`)**, and **Jun 2026 (`USD 1.10M` / `1,790.15 MT`)** — whereas domestic UAE stockist buying accelerated continuously in **Mar 2026 (`AED 2.96M`)** and **Jul–Sep 2026 (`AED 4.37M` across 2.5 months)** to fulfill domestic UAE demand.

### Topic 3: Customer Revenue Concentration & Pareto Analysis (`[Q05]`)
- **High Top-Heavy Concentration (`49` active net-positive customers; `1` customer `PARTY_037` had both of its Apr-2026 invoices reversed 100% in Jul-2026 to `0.00` — leaving `49` revenue-generating accounts out of `50` billed):**
  - **Top 2 customers** (`PARTY_006` in Dubai at `AED 3,295,563.58` [`16.67%`] and `PARTY_064` in Riyadh at `AED 2,709,882.08` [`13.71%`]) generate **`30.38%` (`AED 6.01M`)** of total company revenue.
  - **Top 5 customers** generate **`53.88%` (`AED 10.65M`)** of revenue.
  - **Top 12 customers** (`24.5%` of active buyers) generate **`79.21%` (`AED 15.66M`)** of total net revenue — a textbook **80/20 Pareto distribution**, while the bottom `27` Tier-C accounts combined contribute just `5.09%`.
- **Dual-Role Counterparty Discovery:** `7` of the Top `23` customers (`PARTY_006`, `PARTY_005`, `PARTY_008`, `PARTY_009`, `PARTY_001`, `PARTY_002`, `PARTY_014`, `PARTY_003` — 8 accounts overall in `Q05`) are **dual-role steel traders** (`is_dual_role_trader = 1`) who both buy from and sell to the company, accounting for **`AED 7,835,602.82` (`39.64%`)** of total net sales!

### Topic 4: Sales by Product Category & Realized `AED/MT` Pricing (`[Q06]`)
- **KSA Export Product Mix (`100%` itemized across `2,626.248 MT`):** Dominated by **Hot-Rolled (HR) Sheet** (`2,266.399 MT`, `AED 4,917,569.36`, **`84.92%`** of export revenue at **`AED 1,757.52 / MT`**), followed by **Mild Steel (MS) Sheet** (`147.012 MT` @ `AED 1,937.95 / MT`), **Seamless & Line Pipe** (`80.118 MT` @ `AED 2,089.79 / MT`), **HR Chequered Sheet** (`85.031 MT` @ `AED 1,945.46 / MT`), and **HR Heavy Plate** (`47.689 MT` @ `AED 1,883.62 / MT`).
- **UAE Domestic Product Mix (`1,315.969 MT` itemized + `AED 10.93M` summary-only):** On itemized May 2025 – Jan 2026 lines (`AED 3.18M`), **HR Sheet** realized **`AED 1,752.13 / MT`** (`494.035 MT`) — virtually identical to export HR Sheet pricing (`AED 1,757.52 / MT`) — while higher-value **Galvanized (GI) Coil & Slit** realized **`AED 2,169.90 / MT`**, **Tubes & Hollow Sections** **`AED 2,233.96 / MT`**, and **Structural Beams & Angles** **`AED 2,432.98 / MT`**. Separating the `101` Feb–Sep 2026 `'Unspecified (Invoice Summary)'` lines (`AED 10,934,386.43`, `77.48%` of gross domestic revenue) via `CASE` prevented dividing summary revenue by zero weight.

### Topic 5: Supplier Purchase Performance (`[Q07]`)
- **16 Major Suppliers (`>= AED 100k` net spend) represent `99.0%` of total steel procurement:**
  - **#1 Overall (`PARTY_067`, China Mill):** `8` shipments, `2,673.095 MT`, **`AED 5,385,926.32`** (`21.92%` of total steel spend).
  - **#2 Overall (`PARTY_070`, China Mill):** `2` large Jun-2026 HR Coil shipments, `1,790.149 MT`, **`AED 4,045,786.67`** (`16.47%`).
  - **#3 Overall & #1 Domestic (`PARTY_006`, Dubai Dual-Role Trader):** `8` invoices totaling **`AED 3,718,750.50`** (`15.14%`) — the same entity that is also our **#1 Customer (`AED 3.30M` sales)**!
  - **#5 Overall & #2 Domestic (`PARTY_001`, Dubai Dual-Role Trader):** `33` invoices, `1,162.272 MT` net, **`AED 2,680,140.98`** (`0.71%` return rate, `25.1` avg PDC credit days).
  - **Highest Return Rate (`PARTY_003`, Dubai):** `AED 61,505.49` of credit notes against `AED 757,910.57` gross purchases (**`8.12%` return rate**), compensated by longer **`56.0`-day** PDC credit terms.

### Topic 6: Monthly Operating Expenses & Cost Reclassification (`[Q08]`)
- Isolating **`AED 1,775,465.07`** of pass-through import cargo customs valuation principal (Nov 2025 – Feb 2026) and **`AED 113,475.00`** of Feb 2026 6-ton pickup truck CapEx reduced apparent `Services` + `Expenses` spend from `AED 2,650,202.85` down to **`AED 761,262.78` of True Operating Expenses (`3.85%` of Net Revenue)**:
  - **Aggregated Payroll & Salaries (`PAYROLL_POOL`):** `AED 306,000.00` (`40.20%` of verified OpEx), stepping up from `AED 2,550/mo` (May–Aug 2025) to `AED 28,050/mo` (Sep 2025 – Jan 2026), peaking at `AED 53,550` in Feb 2026 (two salary runs booked in Feb while Apr 2026 had zero), and stabilizing at `AED 25,500/mo` thereafter.
  - **Direct Logistics, Slitting, Duty & Clearing Commission:** `AED 290,208.93` (`38.12%`), peaking during heavy cross-border dispatch/arrival months (`AED 47,499.69` in Oct 2025 and `AED 53,585.21` in May 2026).
  - **Sales Commissions:** `AED 132,440.20` (`17.40%`), concentrated in Apr 2026 (`AED 97,537.50` following the Mar 2026 `AED 4.31M` sales spike) and Aug 2026 (`AED 22,407.70`).
  - **Admin, Visa, Trade License & PRO Typing:** `AED 32,613.65` (`4.28%`), peaking in Mar 2026 (`AED 18,479.85` annual license renewal & visa costs).

### Topic 7: Import vs. Export Cross-Border Dynamics & Inventory Proof (`[Q09]` & `[Q09B]`)
- **Import Unit Cost vs. Export Realization (`[Q09]`):** Across `6,107.030 MT` imported, average landed CIF mill invoice value ranged from **`AED 1,537.45 – 2,380.15 / MT`** (`USD 418 – 648 / MT` depending on HR Sheet vs. GI Coil / Seamless Pipe mix), while overland exports to Riyadh (`2,626.248 MT`) realized **`AED 1,729.07 – 2,414.25 / MT`** (weighted average **`AED 1,786.13 / MT`**).
- **Stock Disposition Breakdown (`[Q09B]`):** Out of `USD 3,575,660.74` (`AED 13.13M`) imported:
  - Only **`24.87%` (`1,713.227 MT`, `USD 889,201.51` / `AED 3.26M`)** was explicitly tagged `SOLD`.
  - **`44.29%` (`2,603.654 MT`, `USD 1,583,553.23` / `AED 5.81M`)** was tagged `IN STOCK JAN-26`.
  - **`30.81%` (`1,790.149 MT`, `USD 1,101,643.75` / `AED 4.05M`)** sits in two `OPEN_ORDER` Jun-2026 Chinese HR Coil contracts.

### Topic 8 & 9: Cash Settlement Methods & Outstanding Balances (`[Q10]`, `[Q11]`, `[Q12A]`, `[Q12B]`)
- **Customer Receivables Reconciliation (`[Q11]`):** Grouping `receivables_2025` by `customer_party_id` proved that **`PARTY_014`** has an exact **`AED 0.00` net balance** across `SAL_INV_004`, `SAL_INV_005`, and `SAL_INV_006` (`AED 124,035.19` billed vs. `AED 124,035.19` collected across lump-sum payments, automatically netting out the `-AED 14,927.02` overpayment on `SAL_INV_004` against `+3,795.70` and `+13,765.50` on `SAL_INV_005–006`!). The entire **`AED 1,588,438.11`** unposted 2025 AR balance sits across **6 customers**:
  - **Bookkeeping Posting Backlog (`AED 806,982.14`, `50.8%` of unposted AR):** `PARTY_028` (`AED 421,077.85`), `PARTY_031` (`AED 285,412.80`), and `PARTY_024` (`AED 100,491.49`) are already flagged `STATUS = 1` with cheque references / `RECEIVED` remarks, meaning cash/cheques were collected but never typed into the `RECEIVED AMOUNT` column.
  - **PDC Cheques in Hand (`AED 398,250.92`, `25.1%`):** `PARTY_005` (`3` cheques in hand awaiting clearance).
  - **True Open Unpaid 2025 AR (`AED 383,205.05` net customer exposure, `24.1%`):** `PARTY_008` (`AED 355,505.42` across 4 Dec-2025 invoices on ~86-day terms) and `PARTY_029` (`AED 27,699.63`).
- **Domestic Supplier Payables (`[Q12A]`):** Out of `AED 3,273,416.75` tracked 2025 AP, **`AED 2,303,313.91` (`70.4%`)** is reconciled paid, leaving **`AED 970,102.84`** across just **4 vendors** — led by **`PARTY_001` (`AED 944,338.06` = `1,069,437.45` open Dec-2025 steel bills + `41,548.50` unposted issued cheque)** and **`PARTY_003` (`AED 20,640.85` unposted issued cheque)**.
- **Overseas Mill Contract Balances (`[Q12B]`):** All 10 contracts from 2025 – Apr 2026 (`USD 2,474,016.99`) are **100% settled** (within `-$0.27` cumulative bank wire rounding: `+$0.34` on `IMP_CNT_09` and `-$0.61` on `IMP_CNT_02`). The entire **`USD 582,820.75` (`AED 2,140,409.20`)** open mill liability belongs to the two **March/June 2026 contracts with `PARTY_070`** (`IMP_CNT_11` owing `USD 294,537.51` after a `USD 26,673` advance, and `IMP_CNT_12` owing `USD 288,283.24` after `USD 492,150` in advances).
