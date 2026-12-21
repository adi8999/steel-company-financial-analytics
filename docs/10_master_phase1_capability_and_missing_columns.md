# Master Enhancement — Phase 1: Workbook Capability Audit, Anonymized Dictionary Supplement & Missing Columns Report

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


**Source Workbook Verified:** `data/raw/2-ALL REPORT.xlsx` (read-only; SHA-256 `27c3e0e441263d1435f9f1f88eeadd0c975d2943db8e3ddbb5aae6f33e1d0ca0`)  
**Companion Phase 1 Reports:**
- Full Structural & Formula Inspection: [01_workbook_inspection_report.md](../docs/01_workbook_inspection_report.md)
- Full 136-Column Technical Data Dictionary: [02_data_dictionary.md](../docs/02_data_dictionary.md)
- Data Quality & 22 Cleaning Rules Report: [04_data_quality_and_cleaning_report.md](../docs/04_data_quality_and_cleaning_report.md)

---

## 1. Workbook Inventory & Structural Health Summary (`10` Worksheets)

| # | Exact Sheet Name | Business Purpose | Raw Grid (`R × C`) | Named Cols (+Unnamed) | Active Txn Rows | Key Data Quality Issues Verified |
| :-: | :--- | :--- | :---: | :---: | ---: | :--- |
| 1 | `PURCHASE` | Domestic UAE steel purchases (`AED`, 5% / 0% VAT) | `178 × 17` | `15 (+1)` | `138` | Merged cells `K10:O12`; Feb–Sep 2026 omits `ITEM/MT/PRICE` (`48` rows); unnamed scratch col `Q` |
| 2 | `CN PRIME` | Customer sales credit notes (`AED`, Jul 2026) | `42 × 16` | `16` | `6` | Header typos (`BUTYERS NAME`, `GARDE`); missing `/` in `SAL_INV_106 (missing-slash raw ref)`; blank `QTY MT` |
| 3 | `SALSE` *(sic)* | Domestic UAE sales Tax Invoices + Delivery Notes + Voided (`AED`) | `212 × 15` | `13 (+2)` | `190` *(174 clean + 15 void + 1 dup)* | `M80` space `' '` understates total by `AED 50.4k`; Row `32` `90.04->7.32 MT` typo; `SAL_DN_035` duplicate; `SAL_DN_034` reused across 2 dates; Feb–Sep 2026 omits `MT` (`101` rows) |
| 4 | `CN PARTY` | Supplier purchase credit notes (`AED`) | `42 × 16` | `16` | `5` | **`M22` double-counts subtotals (`181.3k` vs. true `94.8k`, `+91%` bug)**; blank `N22` |
| 5 | `Services` | Logistics, slitting, customs clearing, duty & fixed asset (`AED`) | `240 × 14` | `13 (+1)` | `171` | **5 clearing bills mix `AED 1.78M` pass-through cargo valuation with `AED 30.9k` fee**; Row `117` (`AED 113.5k`) is a 6-ton pickup truck **CapEx**; duplicate `REMARKS` header |
| 6 | `Expenses` | Payroll, commissions, visas, license, accounting, PRO (`AED`) | `79 × 8` | `8` | `64` *(63 clean)* | Duplicate accrual/settlement `IN26016` (`AED 850`); Mar-26 salary date typo; Feb-26 double payroll booking (`AED 53.5k` vs. `AED 0` Apr) |
| 7 | `Export` | Overland exports to Riyadh, KSA (`AED`, 0% VAT, Jun 25–Jan 26) | `346 × 12` | `12` | `271` | **`K346` (`=SUM(K2:K345)`) double-counts subtotals to `AED 11.59M` (`+100%` over true `AED 5.79M`)** |
| 8 | `Import` | Overseas mill contracts, shipments & USD wires (`China`/`India`) | `67 × 16` | `16` | `17` ships + `36` wires | Two tables combined side-by-side; Row `19` date inversion (`2025-11 -> 2025-06`); 14 subtotal/formula rows; static `IN STOCK JAN-26` tag |
| 9 | `PAYMENT RECEIVABLE` | 2025 domestic customer AR ledger (`AED`) | `120 × 12` | `12` | `41` *(35 inv)* | Accidental duplicate block rows `58–120`; `H18` double-counted balance (`AED 156.2k`); `AED 807.0k` `STATUS=1` unposted cash amounts; 4 New-Year date typos; **no 2026 or Export AR** |
| 10 | `PAYMENT PAYBLE` *(sic)* | 2025 domestic AP & PDC cheque register (`AED`) | `106 × 13` | `12 (+1)` | `96` *(88 bills)* | 8 merged multi-cheque blocks; `AED 144.2k` paid amount typed inside `CHEQUE NO` text; blank Dec-25 balances (`AED 0.91M`); mistyped Inv `40082->40046`; **no 2026 local AP** |

---

## 2. 11-Area Analytical Capability Matrix (What Can Genuinely Be Achieved)

| # | Analytical Area | Supporting Sheet(s) & Exact Raw Columns | Support Level | What Can Be Calculated Honestly | What Cannot Be Calculated (Hard Data Boundary) |
| :-: | :--- | :--- | :---: | :--- | :--- |
| 1 | **Inventory Analysis** | `Import` (`ITEM`, `QTY`, `UNIT PRICE`, `INVOICE VALUE`, `STATUS`, `RECIVED DATE`, `REMARKS`) | **Partial (Import Snapshot Only)** | Imported stock tagged `IN STOCK JAN-26` (`9` lots, `2,603.66 MT`, `AED 5.81M` / `\$1.58M`) by 4 steel categories + holding age since receipt | **Total physical company inventory** & **Sep-2026 closing stock** (no opening/closing domestic warehouse stock sheet; 2026 local sales omit `MT`) |
| 2 | **Stock Movement** | `PURCHASE` (`INV DATE`, `QTY MT`), `SALSE` (`INV.DATE`, `QTY MT`), `Export` (`INV DATE`, `QTY MT`), `Import` (`INV DATE`, `RECIVED DATE`, `QTY`) | **Partial (May 25–Jan 26 Weight Only)** | Monthly weight-in vs. weight-out for May 2025 – Jan 2026 (`1,508.9 MT` local buys + `6,107.0 MT` imports vs. `3,942.2 MT` itemized sales) + monthly `AED` buy-vs-sell waves | **Perpetual SKU stock ledger & true turnover ratio** (Feb–Sep 2026 local sales `77.5%` and purchases `47.0%` have blank `ITEM`/`QTY MT`) |
| 3 | **Purchase Orders** | `PURCHASE` (`PO REF NO`), `Import` (`CONTRACT NO`, `CONTRACT DATE`, `STATUS`, `QTY`, `INVOICE VALUE`) | **Partial (Import Contracts + 19 Local POs)** | `12` Import mill contracts (`10` completed/settled vs. `2` `OPEN_ORDER` totaling `1,790.15 MT` / `AED 4.05M`); `19` early local PO refs (`May–Nov 2025`) | **Complete local PO register & Ordered-vs-Received variance** (`PO REF NO` is `86.2%` blank in `PURCHASE`; no ordered-vs-delivered qty columns) |
| 4 | **Sales Analysis** | `SALSE` (`INV NO`, `INV.DATE`, `CUSTOMER NAME`, `STATE`, `ITEM NAME`, `QTY MT`, `NET AMOUNT`, `VAT 5%`), `CN PRIME`, `Export` | **Full (Revenue) / Partial (2026 Product Mix)** | Exact monthly/yearly net revenue (`AED 19.77M`), MoM & matched-window YoY growth, Tax Inv vs. Uninvoiced DN split, returns (`-AED 136.7k`), itemized `AED/MT` | Product-level breakdown on `AED 10.93M` (`77.5%`) of Feb–Sep 2026 domestic invoices entered as summary totals |
| 5 | **Accounts Receivable** | `PAYMENT RECEIVABLE` (`BUYER`, `INVOICE NO`, `DATE`, `PAYMENT TERMS`, `DUE DATE`, `INVOICE AMOUNT`, `RECEIVED AMOUNT`, `RECIVED DATE`, `CHEQ NO/TT`, `STATUS`) | **Full for 2025 Local / Missing 2026 & Export** | Complete 2025 local AR (`AED 2.75M` gross), due-date aging (`0–30/31–60/61–90/>90d`), `STATUS=1` backlog (`AED 807.0k`), PDCs (`AED 398.2k`), true open (`AED 383.2k`, `PARTY_014` netted to `0`) | **2026 Domestic AR (`AED 11.36M` net)** and **KSA Export AR (`AED 5.79M`)** — no receivable ledger exists for those streams |
| 6 | **Accounts Payable** | `PAYMENT PAYBLE` (`MODE`, `PARTY NAME`, `INV NO`, `INV DATE`, `PDC DAYS`, `DUE DATE`, `INV AMOUNT`, `PAID AMOUNT`, `CHEQ DATE`, `BALANCE`, `STATUS`), `Import` (`INVOICE VALUE`, `PAYMENT`, `PAYMENT DATE`) | **Full for 2025 Local + Import Contracts / Missing 2026 Local** | Complete 2025 local AP (`AED 3.27M` billed, `AED 2.30M` paid, `AED 0.97M` unpaid with exact due-date aging) + Open Import Mill balances (`\$582.8k` / `AED 2.14M`) | **2026 Domestic AP** (no local AP tab for 2026); **Contractual due dates on Open Import Contracts** (aged by mill invoice date only) |
| 7 | **Cash Flow Analysis** | `PAYMENT RECEIVABLE` (`RECEIVED AMOUNT`, `RECIVED DATE`), `PAYMENT PAYBLE` (`PAID AMOUNT`, `CHEQ DATE`), `Import` (`PAYMENT`, `PAYMENT DATE`), `Expenses` (`AMOUNT`, `PAYMENT DATE`, `REMARKS`) | **Partial (Recorded Payment Movements Only)** | Verified recorded inflows (`AED 1.16M`) vs. verified supplier & SG&A cash outflows (`AED 13.76M`), payment methods, and monthly settlement timing | **Complete GAAP/IFRS Cash Flow Statement** (missing 2026 customer cash inflows, 2026 local AP cash payments, opening bank cash, loans/equity, VAT filings) |
| 8 | **Customer Analysis** | `SALSE`, `CN PRIME`, `Export`, `PAYMENT RECEIVABLE` | **Full** | Top 10/12 Pareto concentration (`Gini = 0.71`, `Top 5 = 53.9%`), Emirate/Country mix, monthly trends, declining/dormant buyers, dual-role trader overlap (`39.6%` of sales) | Customer credit limits & 2026 customer payment behavior (DSO for 2026) |
| 9 | **Supplier Analysis** | `PURCHASE`, `CN PARTY`, `Import`, `Services`, `PAYMENT PAYBLE` | **Full** | Top 10 supplier spend (`Top 5 = 75.8%`, `Gini = 0.74`), local vs. overseas mix, return/CN rate (`PARTY_003 = 8.12%`), 2025 PDC credit terms, bilateral contra-netting (`AED 9.11M`) | Supplier delivery lead-time SLA (ordered vs. actual delivery dates on local buys) |
| 10 | **Expense Analysis** | `Expenses` (`PAID TO`, `INV DATE`, `AMOUNT`, `PAYMENT DATE`, `REMARKS`), `Services` (`SUPPLIER NAME`, `INV DATE`, `NET AMOUNT`, `VAT 5%`, `REMARKS`) | **Full (Tracked OpEx) / Partial (Total Overhead)** | Verified OpEx (`AED 761.3k` = `3.85%` of sales) cleanly separated from `AED 1.78M` pass-through cargo valuation & `AED 113.5k` vehicle CapEx; Option A aggregated Payroll (`AED 306.0k`) | Unrecorded overhead (office/warehouse rent, utilities, vehicle depreciation, bank LC/wire fees) |
| 11 | **Import & Export Analysis** | `Import` (China/India USD shipments & wires), `Export` (Riyadh KSA zero-rated sales), `Services` (Riyadh freight & customs duty) | **Full** | Monthly import (`\$3.58M` / `6,107.0 MT`) vs. export (`AED 5.79M` / `2,626.3 MT`) trends, origin/destination mix, stock disposition, unit CIF vs. export realization | Reason why KSA exports stopped after `2026-01`; lot-level customs duty/freight allocation per import shipment |

---

## 3. Master Data Dictionary Supplement (Anonymized Examples & Required-for-Analysis Flag)

*Supplements the full 136-column dictionary in [02_data_dictionary.md](../docs/02_data_dictionary.md) with anonymized portfolio example values and explicit `Required for Analysis` classification for every analytical field:*

| Sheet Name | Raw Column Name | Clean Type | Business Meaning | Anonymized Example Value | Required for Analysis? |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `PURCHASE` | `SUPPLIER NAME` | `VARCHAR` | Domestic UAE steel vendor | `PARTY_001` | **Yes (Anonymized)** |
| `PURCHASE` | `INV.NO` / `INV DATE` | `VARCHAR` / `DATE` | Supplier bill key & transaction date | `196` / `2025-05` | **Yes** |
| `PURCHASE` | `ITEM NAM` / `QTY MT` | `VARCHAR` / `DECIMAL` | Steel product & metric tons bought | `HR COIL 1219X1.65MM` / `20.180` | **Yes** *(missing Feb–Sep 26)* |
| `PURCHASE` | `NET AMOUNT` / `VAT 5%` | `DECIMAL(14,2)` | Excl.-VAT purchase value & input VAT (`AED`) | `43,891.50` / `2,194.58` | **Yes** |
| `PURCHASE` | `MONTHS` / Col `Q` | `DATE` / scratch | Redundant month label & ad-hoc scratchpad | `2025-05` / `18,109.90` | **No (Derive / Drop)** |
| `SALSE` | `CUSTOMER NAME` / `STATE` | `VARCHAR` | Domestic buyer & UAE Emirate | `PARTY_008` / `Abu Dhabi` | **Yes (Anonymized)** |
| `SALSE` | `INV NO` / `INV.DATE` | `VARCHAR` / `DATE` | Tax Invoice (`INV`) or Delivery Note (`DN`) ID & date | `SAL_INV_001` / `2025-05` | **Yes** |
| `SALSE` | `NET AMOUNT` / `VAT 5%` | `DECIMAL(14,2)` | Excl.-VAT domestic revenue & 5% output VAT (`AED`) | `49,441.00` / `2,472.05` | **Yes** |
| `SALSE` | Col `N` / Col `O` | `VARCHAR` | Ad-hoc supplier/lot tag notes | `DEAL_TAG_01` | **Optional (Anonymized)** |
| `CN PRIME` / `CN PARTY` | `INV REF.` / `NET AMOUNT` | `VARCHAR` / `DECIMAL` | Reversed invoice FK & contra-revenue / contra-purchase | `SAL_INV_106` / `98,500.00` | **Yes** |
| `Export` | `CUSTOMER NAME` / `TRN NO` | `VARCHAR` | Riyadh KSA buyer & Saudi tax ID | `PARTY_064` / `TAX_ID_04` | **Yes (Anonymized)** |
| `Export` | `QTY MT` / `NET AMOUNT` | `DECIMAL` | Zero-rated export weight (`MT`) & value (`AED`) | `24.850` / `51,382.00` | **Yes** |
| `Import` | `CONTRACT NO` / `SUPPLIER` | `VARCHAR` | Overseas mill contract PK & mill supplier | `IMP_CNT_06` / `PARTY_067` | **Yes (Anonymized)** |
| `Import` | `QTY` / `INVOICE VALUE` | `DECIMAL` | Mill shipment weight (`MT`) & CIF value (`USD`) | `345.005` / `172,502.50` | **Yes** |
| `Import` | `PAYMENT` / `PAYMENT DATE` | `DECIMAL` / `DATE` | Advance or balance USD bank wire & wire date | `154,502.50` / `2025-08` | **Yes** |
| `Import` | `STATUS` / `RECIVED DATE` / `REMARKS` | `VARCHAR` / `DATE` | Cargo receipt status, yard arrival date & stock tag | `RECEIVED` / `2026-01` / `IN STOCK JAN-26` | **Yes** |
| `Services` | `SUPPLIER NAME` / `NET AMOUNT` / `REMARKS` | `VARCHAR` / `DECIMAL` | Logistics/clearing vendor, net bill & commission/CapEx tag | `PARTY_071` / `1,715.30` / `SLITTING` | **Yes (Reclassify)** |
| `Expenses` | `PAID TO` / `AMOUNT` / `REMARKS` | `VARCHAR` / `DECIMAL` | Payee (`PAYROLL_POOL`, govt, agent), amount & mode | `PAYROLL_POOL` / `30,000.00` / `WPS Bank Payroll` | **Yes (Aggregate Payroll)** |
| `PAYMENT RECEIVABLE` | `INVOICE NO` / `DUE DATE` / `RECEIVED AMOUNT` / `STATUS` | `VARCHAR` / `DATE` / `DECIMAL` | 2025 AR invoice FK, due date, posted cash & status flag | `SAL_INV_001` / `2025-08` / `51,913.05` / `1` | **Yes** |
| `PAYMENT PAYBLE` | `MODE` / `INV NO` / `DUE DATE` / `PAID AMOUNT` / `CHEQ NO` | `VARCHAR` / `DATE` / `DECIMAL` | 2025 AP ledger (`PURCHASE`/`SERVICES`), due date, paid amt & cheque | `PURCHASE` / `196` / `2025-08` / `46,086.08` / `CHQ_010` | **Yes (Anonymize Cheque)** |

---

## 4. Exact List of Missing Columns Needed for Advanced Analysis

To unlock the **5 currently unavailable KPI families** without fabricating numbers, the company would need to record the following missing columns/tables going forward:

| Missing Table / Column | Target Worksheet / System | Advanced KPI Unlocked |
| :--- | :--- | :--- |
| `opening_stock_mt`, `opening_stock_value_aed`, `closing_stock_mt`, `closing_stock_value_aed` | New `Inventory_Stock_Ledger` tab | **Company-Wide Gross Profit**, **Total Physical Inventory Value**, **Inventory Turnover Ratio** |
| `stock_movement_type` (`GRN_IN`, `SLIT_OUT`, `SALE_OUT`, `RETURN_IN`, `SCRAP`), `lot_batch_id` | New `Stock_Movements` tab | **Perpetual Monthly Stock Movement**, **True Slow-Moving SKU Aging**, **Yard Shrinkage Audit** |
| Mandatory `product_category`, `item_description`, `qty_mt`, `unit_price_per_mt` on **Feb–Sep 2026 rows** | `SALSE` & `PURCHASE` | **2026 Product-Level Revenue, Cost & Tonnage Trends** (currently missing on `77.5%` of domestic sales & `47.0%` of domestic purchases) |
| `po_ordered_qty_mt`, `po_received_qty_mt`, `expected_delivery_date`, `actual_delivery_date` | `PURCHASE` / new `Purchase_Orders` tab | **PO Fulfillment Rate %**, **Received vs. Ordered Variance**, **On-Time Supplier Delivery SLA** |
| `2026_receivables` (Domestic & Export) and `2026_payables` (Domestic) with `due_date`, `receipt_date`, `payment_date` | `PAYMENT RECEIVABLE` & `PAYMENT PAYBLE` | **Live 2026 AR/AP Aging**, **Current DSO / DPO**, **Complete Operating Cash Flow** |
| `contract_payment_due_date` (`LC / CAD / TT maturity date`) | `Import` | **Contractual Overdue Aging on Open Overseas Mill Payables** |
| `opening_cash_balance_aed`, `bank_fees_aed`, `facility_rent_aed`, `depreciation_aed`, `financing_flows_aed` | New `Bank_Cash_Book` & `GL_Overheads` tabs | **Complete GAAP/IFRS Cash Flow Statement** and **Company-Wide Net Profit** |

---

## 5. Confidential Information Inventory & Privacy Decision Checkpoint

| Confidential Data Element Found in Raw Workbook | Current Protection Status in Public Repo | Action Needed? |
| :--- | :--- | :--- |
| `97` Real Customer, Supplier & Vendor Legal Names | **100% Anonymized** (`PARTY_001`–`PARTY_097`); 0 leaks verified | Complete |
| `2` Employee Names & Individual Salaries | **100% Aggregated** under `PAYROLL_POOL` (`Payroll & Salaries`) | Complete |
| `2` Individual Sales Commission Agents | **100% Anonymized** (`COMMISSION_AGENT_01`–`02`) | Complete |
| `4` Saudi VAT / Tax Registration Numbers (TRNs) | **100% Anonymized** (`TAX_ID_01`–`04`) | Complete |
| `46` Cheque Numbers, Bank Names & Wire Refs | **100% Anonymized** (`CHQ_001`–`054`) / stripped | Complete |
| **Raw Invoice / Contract Codes (`SAL_INV_001`, `IMP_CNT_11`)** | **Currently preserved as document keys** *(contain company prefix `CORP_PREFIX`)* | **Decision for Phase 2:** Ask user whether to keep clean sequence IDs (`SAL_INV_xxx`) or tokenize all invoice/contract IDs (`DOC_0001`, `CNT_01`) for extra confidentiality per Master Phase 12! |
