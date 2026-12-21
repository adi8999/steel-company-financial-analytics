# Deliverable 1: Workbook Inspection Report

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


> **Source Workbook:** `data/raw/2-ALL REPORT.xlsx` (read-only copy; SHA-256 `27c3e0e441263d1435f9f1f88eeadd0c975d2943db8e3ddbb5aae6f33e1d0ca0`)  
> **Confidentiality Policy:** All customer names, supplier names, employee names, tax registration numbers (TRNs), cheque numbers, and bank wire references are **redacted/anonymized** in this public portfolio document (`CUSTOMER_xxx`, `SUPPLIER_xxx`, `EMPLOYEE_x`, `AGENT_xx`, `TRN_REDACTED`, `CHQ_REDACTED`).

---

## 1. Executive Summary of the Workbook

The workbook tracks the commercial, logistics, and cash-settlement operations of a **UAE-based steel trading and processing company** (invoice prefix `CORP_PREFIX`, operating across Dubai, Abu Dhabi, Sharjah, Umm Al Quwain, Ajman, Fujairah, and Ras Al Khaimah, importing bulk steel primarily from China and India in **USD**, processing coils/sheets via third-party service centers in Jebel Ali, and selling both domestically across the UAE in **AED** with 5% VAT and via zero-rated exports to Riyadh, Saudi Arabia in **AED**).

The active transaction timeline spans **March 2025 through September 2026** (predominantly **May 2025 – September 2026**).

### Workbook-Wide Structural Inventory (`1,452` Total Excel Rows)

Because the workbook was maintained manually as an accounting ledger rather than a clean database table, **only 68.8% (`999` rows) of the `1,452` rows across its 10 worksheets are primary transaction records**. The remaining `453` rows consist of embedded subtotals, side-by-side payment instalments, blank spacing rows, zero-valued formula placeholders, a repeated header, and an accidental copy-paste block:

| # | Exact Sheet Name | Business Domain | Excel Used Range | Header Cols (+ Unnamed Data Cols) | Total Excel Rows | Primary Transaction Rows | Follow-Up / Instalment Rows | Embedded Subtotal Rows | Formula Placeholder Rows | Blank / Other Rows | Formula Cells | Merged Ranges |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `PURCHASE` | Local steel purchases (UAE, AED) | `A1:Q178` | 15 (+1: `Q`) | 178 | **138** | 0 | 6 | 0 | 33 blank + 1 hdr | 386 | 5 |
| 2 | `CN PRIME` | Sales credit notes issued to customers | `A1:P42` | 16 (0) | 42 | **6** | 0 | 1 | 9 | 25 blank + 1 hdr | 40 | 0 |
| 3 | `SALSE` *(sic)* | Local steel sales & delivery notes (UAE, AED) | `A1:O212` | 13 (+2: `N,O`) | 212 | **190** *(175 active + 15 cancelled)* | 0 | 6 | 6 | 9 blank + 1 hdr | 490 | 0 |
| 4 | `CN PARTY` | Purchase credit notes received from suppliers | `A1:P42` | 16 (0) | 42 | **5** | 0 | 4 | 7 | 25 blank + 1 hdr | 44 | 0 |
| 5 | `Services` | Slitting, transport, customs, freight & commissions | `A1:N240` | 13 (+1: `N`) | 240 | **171** | 0 | 4 | 4 | 60 blank + 1 hdr | 321 | 0 |
| 6 | `Expenses` | General & administrative expenses (salaries, visas, commissions, accounting, license) | `A1:H79` | 8 (0) | 79 | **64** | 0 | 0 | 0 | 14 blank + 1 hdr | 0 | 0 |
| 7 | `Export` | Export steel sales (Riyadh, KSA, AED, 0% VAT) | `A1:L346` | 12 (0) | 346 | **271** | 0 | 5 | 0 | 69 blank + 1 hdr | 15 | 0 |
| 8 | `Import` | Overseas steel imports & USD supplier payments | `A1:P67` | 16 (0) | 67 | **17** *(across 12 contracts)* | **19** *(36 USD payment lines total)* | 14 | 0 | 16 blank + 1 hdr | 24 | 0 |
| 9 | `PAYMENT RECEIVABLE` | Accounts Receivable ledger (2025 local sales) | `A1:L120` | 12 (0) | 120 | **41** *(covering 35 invoices)* | 2 *(stray status flags)* | 2 | 13 | 59 blank + 1 hdr + 1 repeat hdr + 1 dup row | 100 | 0 (`Table1`) |
| 10 | `PAYMENT PAYBLE` *(sic)* | Accounts Payable & Post-Dated Cheque (PDC) register (2025 purchases & services) | `A1:M106` | 12 (+1: `M`) | 106 | **96** *(covering 88 invoices)* | 3 *(stray status flags)* | 1 | 0 | 5 blank + 1 hdr | 175 | 8 |

---

## 2. Worksheet-by-Worksheet Business Purpose & Inspection Findings

### 2.1 `PURCHASE` — Domestic Steel Procurement Ledger
- **Business Purpose:** Records local purchases of steel coils, sheets, plates, beams, tubes, pipes, and scaffolding from UAE-based trading and manufacturing suppliers in **AED**.
- **Granularity Shift (Critical Finding):**
  - **Rows 2–84 (May 2025 – Jan 2026, `82` transaction rows):** Recorded at **invoice line-item granularity** with `ITEM NAM`, `GARDE`, `QTY PCS`, `QTY MT`, and `PRICE`.
  - **Rows 86–153 (Feb 2026 – Sep 2026, `56` transaction rows):** Recorded predominantly at **invoice header summary granularity** — `QTY PCS`, `QTY MT`, `PRICE`, and `GARDE` are completely blank (`100%` missing from Feb 2026 onward), and `ITEM NAM` is blank on `48` of those `56` rows, with only `NET AMOUNT` typed directly.
- **Merged Cells (`K10:K12` through `O10:O12`):** On a single multi-line supplier invoice (rows 7–12, `6` line items), rows 10, 11, and 12 (`8mm`, `10mm`, and `12mm` MS Sheets) have their weight (`=7.54+8.482+7.905 = 19.381 MT`), price (`2,100`), net (`50,246.70`), VAT (`2,512.34`), and total (`52,759.04`) **merged across rows 10–12**. Reading rows 11–12 naively produces `NaN` amounts, even though the individual weights (`7.54`, `8.482`, `7.905` MT) are recoverable directly from the formula in `K10`!
- **Unnamed Scratch Column (`Q78:Q86`):** Column `Q` has no header in row 1, yet cells `Q78:Q86` hold an ad-hoc return calculation (`22.242 - 14.77 = 6.049 MT × 2,425 = 18,109.90 + 5% VAT = 19,015.40`) corresponding to the `6.049 MT` coil return later booked in `CN PARTY` row 8 (`@ 2,450`). Must be excluded from purchase table imports.
- **Zero-VAT Purchases (`3` rows):** Rows `51` (`145,017.00`), `95` (`683,262.00`), and `96` (`196,244.10`) explicitly calculate `VAT = M * 0/100 = 0` (e.g., Free Zone / designated-zone transfers).

### 2.2 `CN PRIME` — Customer Tax Credit Notes (Sales Returns / Cancellations)
- **Business Purpose:** Records Tax Credit Notes (`SAL_CN_001` to `003`) issued by the company ("Prime") to local customers in July 2026 to reverse previously billed local sales invoices (`INV/045`, `INV/055`, `INV/082`), totaling **AED `160,838.00` net** (`AED 143,547.91` gross).
- **Findings:**
  - All `3` credit notes represent **100% full reversals** of their referenced `SALSE` invoices (`INV/082 = 98,500.00`, `INV/045 = 37,415.00`, `INV/055 = 24,923.00` across 4 scaffolding items).
  - Header typos: `BUTYERS NAME`, `ITEM NAM`, `GARDE`, `TOAL AMOUNT`.
  - Key formatting mismatch: Row 2 `INV REF.` omits slashes (`SAL_INV_106 (missing-slash raw ref)` instead of `SAL_INV_106`).
  - Subtotal formula bug: Cell `K18` has `=SUM(K4:K17)`, omitting `K2:K3` (harmless only because `QTY MT` is blank on all 6 rows).

### 2.3 `SALSE` *(sic)* — Domestic Sales & Delivery Note Ledger
- **Business Purpose:** Records domestic UAE steel sales and transport recharges in **AED** across **May 2025 – September 2026**.
- **Three Distinct Record Types Mixed in One Sheet:**
  1. **Tax Invoices (`SAL_INV_001`–`035` and `SAL_INV_036`–`086`):** `138` active line/invoice rows.
  2. **Cancelled Invoices (`CUSTOMER NAME = 'INV-CANCELLED'`):** `15` rows (`SAL_INV_007`, `SAL_INV_016`–`023`, `INV/033`–`038` in Feb–Mar 2026) with `0` amounts and blank `STATE`/`INV.DATE`.
  3. **Delivery Notes (`SAL_DN_001`–`0123`):** `37` rows in Aug–Sep 2026 (highlighted green in Excel) where the document numbering continues sequentially from `INV/086` to `DN/087`, indicating uninvoiced/provisional dispatches billed with 5% VAT.
- **Granularity Shift & Non-Steel Recharges:**
  - Like `PURCHASE`, rows `2–73` (May 2025 – Jan 2026) contain line-item product detail, while rows `75–198` (Feb – Sep 2026) omit `ITEM NAME`, `QTY PCS`, `QTY MT`, and `PRICE` on almost every row (except 3 `GI COIL` rows in Mar 2026).
  - Row `20` (`INV/014`, `11,549.86`) is a **transport & handling recharge** rather than steel tonnage, and rows `115–123` & `125` (`INV/046`–`054`, `056` on `Apr-2026` for tiny amounts `AED 70.17`–`1,131.35`) exact-match service-center charges from `Services` (pass-through service recharges to a trading partner).
- **Critical Formula Omission (Row `80`):** On `SAL_INV_045` (`NET = 56,469.00`, `VAT = 2,823.45`), cell `M80` (`TOTAL AMOUNT`) contains a **single space `' '`** instead of `=L80+K80` (`59,292.45`), causing the block subtotal `M128` (`6,396,809.96`) to **understate gross revenue by AED `59,292.45`** (`6,148,668.96 + 307,433.45 = 6,456,102.41`)!
- **Unnamed Notes Columns (`N` and `O`):** Cell `N185` holds an ad-hoc supplier/item note (`'[SUPPLIER_04] 400X200XTUBE'`) and `11` rows in `O133:O154` hold an internal batch/lot tag (`'88 [SUPPLIER_07]'` — linking those May–Jul 2026 sales to Purchase Invoice `#88`).

### 2.4 `CN PARTY` — Supplier Credit Notes (Purchase Returns / Adjustments)
- **Business Purpose:** Records credit notes received from steel suppliers reducing purchase payables (`5` line items across `4` credit notes totaling **AED `94,846.55` net** / **`AED 84,650.55` gross**).
- **Critical Double-Counting Formula Bug (Row `22`):** Cell `M22` (`=SUM(M5:M18) = 181,312.00`) and `O22` (`=SUM(O5:O18) = 190,377.60`) **sum across intermediate subtotal rows `7` and `9` while omitting rows `2–3`**, inflating the displayed total by **+91.2%** (`181,312.00` vs true `94,846.55`) and leaving `N22` (VAT sum) completely blank!

### 2.5 `Services` — Logistics, Processing, Customs, Capex & Financing/Commission Ledger
- **Business Purpose:** Records third-party operational and logistics vendor bills (`171` transaction rows), including coil slitting, loading/storage, gate passes, domestic & cross-border trucking (UAE and Jebel Ali → Riyadh), port clearance, customs duty, **and two major non-service anomalies** hidden inside the sheet:
  1. **Pass-Through Trade Financing / Clearing Principal (`5` rows — Rows `43, 88, 95, 96, 108`):** Billed by a single entity (`VENDOR_BV`) with `NET AMOUNT` totaling **AED `2,125,187.87`** (`147,554.80`; `647,673.58`; `205,057.03`; `274,324.02`; `850,578.44`), while `REMARKS` notes `'COMMISSION PAID 2,537.76'`, `'11,139.35'`, `'3,526.78'`, `'4,618.10'`, and `'14,583.45'` (~1.72% of net). Cross-checking `PAYMENT PAYBLE` row `70` confirms the company actually paid `AED 8,428.21` (`7,377.74` VAT + `2,537.80` commission) rather than `154,932.54`! Treating these 5 rows as ordinary operating expenses would **overstate logistics/service expenses by >AED 1.77M**! (Also note row `106` has a copy-pasted remark `'COMMISSION PAID 14,583.45'` on an `AED 74.14` service center bill.)
  2. **Capital Expenditure (Row `117`):** `AED 113,475.00` + `6,675.00` VAT (`AED 119,148.75`) with remark `'NEW 6 TON PICKUP'` — a fixed-asset vehicle purchase (CapEx), not a period operating expense (OpEx)!
  3. **Import Customs Duty (Row `160`):** `AED 41,687.40` (`0%` VAT) with remark `'DUTY AMOUNT'`.
- **Subtotal Formula Bug (Row `105`):** `I105 = SUM(I40:I104)` and `J105 = SUM(J40:J104)`, but `K105 = SUM(K40:K103)` — **omits row `104` (`AED 1,833.53`)**, so `NET + VAT ≠ TOTAL` on the subtotal row.
- **Duplicate Header & Unnamed Flag Column:** Columns `L` and `M` are both named `REMARKS`. Column `N` has no header and stores `1` on `64` rows (Nov 2025 – Jan 2026 reconciliation tick-mark).

### 2.6 `Expenses` — General, Administrative & Payroll Ledger
- **Business Purpose:** Cash/cheque/WPS register of `64` overhead and administrative disbursements (**Apr 2025 – Aug 2026**, totaling **AED `555,181.00`**, no separate VAT column):
  - **Employee Salaries (`21` rows, AED `360,000.00`):** Two named employees paid via Cash (Apr–Jun 2025) and UAE **WPS** (Wage Protection System, Jul 2025 – Jun 2026).
  - **Sales Commissions (`5` rows, AED `155,812.00`):** Paid to two named individuals and one corporate entity via cash, cheque, and bank TT.
  - **Visa & Typing / PRO Fees (`32` rows, AED `21,479.00` = `15,787.00` across two employee visa outlays + `5,692.00` across `30` typing-center receipts):** Paid to typing centers / government services.
  - **Trade License Renewal (`1` row, AED `12,890.00`)** and **External Accounting Fees (`5` rows, AED `5,000.00`)**.
- **Duplicate Header:** Columns `G` and `H` are both titled `REMARKS` (`G` holds payment mode/status/cheque/TT ref; `H` holds `'COMMISION'` / `'COMMISION PAID '`).

### 2.7 `Export` — Cross-Border Export Sales Ledger (Riyadh, KSA)
- **Business Purpose:** Line-item register of `271` zero-rated export dispatches (`EXP_INV_001`–`053` and `EXP_INV_050`–`014`, **Jun 2025 – Jan 2026**) across `63` distinct export invoices to `5` commercial customers in **Riyadh, Saudi Arabia**, totaling **`2,631.67 MT`** and **AED `6,813,092.81`** (no VAT column because GCC exports are zero-rated; unit prices match AED/MT levels of ~AED 1,608–2,458/MT).
- **CRITICAL 100% Double-Counting Bug (Cell `K346`):**
  - The sheet contains section subtotals at rows `13` (`222,064.03`), `71` (`1,941,940.22`), `275` (`4,649,088.56`), and `339` (`0.00`).
  - The grand-total cell `K346` uses `=SUM(K2:K345)` = **`13,626,185.63`**, which sums every transaction **plus** every section subtotal (`2 × 6,813,092.81 = 13,626,185.62`)!
  - In addition, cells `H13` (`=SUM(H2:H10)`) and `H71` (`=SUM(H14:H70)`) attempt to `SUM` text column `H` (`ITEM NAME`), returning `0`.

### 2.8 `Import` — International Mill Contracts, Shipments & USD Settlement Ledger
- **Business Purpose:** Tracks `12` overseas purchase contracts (`17` commercial invoices / shipments from **China** and `1` small saw-blade air shipment from **India**, **Mar 2025 – Jul 2026**) alongside `36` **USD** wire-transfer instalments (advances and balance settlements).
- **Two-Tables-in-One Layout (Denormalized Grid):**
  - Columns `A:J` and `N:P` describe **Contracts & Shipments** (`17` invoice rows totaling **`6,107.030 MT`** and **USD `4,206,659.69`**). Multi-shipment contracts (Contracts #6 and #8) leave `CUSTOMER NAME` (actually the *overseas supplier* — mislabelled header!) and `CONTRACT NO` blank on sub-rows `23–25` and `36–37`.
  - Columns `K:M` (`PAYMENT USD`, `DATE`, `REMARKS`) record **`36` USD payment instalments** totaling **USD `3,520,988.54`**, leaving **USD `685,671.47`** unpaid across two open June 2026 contracts (#10 and #11, net of `-$0.27` bank settlement rounding on closed contracts).
- **Currency Difference:** All monetary values in `Import` are in **USD** (whereas all other 9 sheets are in **AED**). Converting USD to AED requires the UAE Dirham peg (**`1 USD = 3.6725 AED`** official peg, or actual bank settlement rate ~`3.6725–3.685`).
- **Broken Summary Formulas (Rows `57` and `67`):**
  - Row `57` (`I57 = 4,316.88 MT`, `J57 = $3,254,450.22`): `I57` sums contract tonnages `I2..I45` **omitting `I48` (`1,266.01 MT`) and `I58` (`524.13 MT`)**, whereas `J57` includes `J56` (`$780,433.24`) but omits `J66` (`$321,210.51`)!
  - Row `67` (`I67 = 636.26 MT`, `J67 = $654,368.41`): Created by copy-pasting row `57` ten rows down without `$` anchors, shifting cell references onto arbitrary blank and payment rows (`=I12+I16+I20+I23+...`). Both rows `57` and `67` must be discarded.
- **Chronological / Numbering Anomalies:**
  - Row `19` (Contract #5): `CONTRACT DATE` is `Nov-2025` **after** `INV.DATE` (`Aug-2025`) and advance payment (`Jun-2025`); the contract code `...20250604` indicates the true contract date was **`Jun-2025`** (`6/4` vs `11/4` typo).
  - `SR. NO` sequence at the bottom runs `9, 11, 10, 11` (`11` duplicated on rows `45` and `58`).

### 2.9 `PAYMENT RECEIVABLE` — Accounts Receivable (AR) Sub-Ledger
- **Business Purpose:** Tracks customer payment terms, due dates, collections, and outstanding balances for **2025 local sales invoices only** (`SAL_INV_001` through `SAL_INV_035` — `35` invoices across `41` rows in `Table1` `A1:L55`). **No 2026 local sales (`CORP_PREFIX/2026/...`) or Export sales are tracked in this sheet.**
- **Critical Bugs & Anomalies:**
  1. **Installment Balance Formula Bug (`H18` & `H56`):** `SAL_INV_013` (`AED 156,260.24`) was paid in two equal instalments of `91,917.79` (rows `17` and `18`). Row `17` leaves `H17 = 91,917.79`, and row `18` repeats `H18 = F17 - G18 = 91,917.79`! Summing column `H` in `H56` (`AED 1,744,698.35`) **overstates unpaid 2025 receivables by AED `183,835.58`** compared to `F56 - G56` (`AED 1,588,438.11`).
  2. **Status / Receipt Contradictions:**
     - Rows `25, 28, 29, 30, 40, 42` have `STATUS = 1`, a cheque number or `'RECEIVED'` in `DATE`, yet **`RECEIVING AMOUNT` (`Col G`) is blank**, leaving `AED 806,982.14` counted as unpaid in `DEFERENCE`!
     - Conversely, row `20` (`INV/015`, `70,615.13`) has full `RECEIVING AMOUNT`, a payment date (`Feb-2026`), and a cheque number, yet `STATUS = 0`.
     - Row `24` (`INV/017`, `73,742.81`) and rows `21–23` (`SAL_INV_016`, `68,114.29`) have full `RECEIVING AMOUNT` populated even though `DATE` says `'PENDING'` (and on rows `21–23`, **dates `Jan-2026`, `Jan-2026`, `Jan-2026` were typed into the `CHEQ NO/TT` column `J`!**).
     - Rows `25, 28, 29, 30` show receipt date **`Jan-2025`** (`2025-01`) for invoices issued in **Nov–Dec 2025** — a classic New-Year typing error for **`Jan-2026`** (`2026-01`).
  3. **Duplicate Copy-Paste Block Below `Table1` (Rows `58–120`):** Row `58` repeats the header, row `59` duplicates `SAL_INV_001` (`AED 44,126.09`), rows `60–61` hold stray `1`s, and row `120` holds a second `SUM`.

### 2.10 `PAYMENT PAYBLE` *(sic)* — Accounts Payable (AP) & PDC Register
- **Business Purpose:** Tracks supplier credit days (`PDC`), due dates, cheque numbers, cheque dates, and settlement balances for **May–December 2025 `PURCHASE` (`40` invoices) and `Services` (`48` entries, including `1` unnumbered supplier row `84`)**. Like `PAYMENT RECEIVABLE`, **2026 purchases and services are not yet entered**.
- **Critical Findings:**
  2. **Merged Multi-Cheque Rows (`8` merged ranges):** Invoices paid via multiple cheques (`INV 239` in rows `11–13`, `INV 431` in rows `58–62`, and `[SUPPLIER_03]-7990-2025` in rows `81–82`) merge `INV.AMT` and `BALANCE` vertically across rows.
  2. **Cheque Amounts Embedded Inside Text (`CHEQUE NO`) Instead of `PAID AMT`:**
     - On `INV 431` (`299,593.44`, rows `58–62`), rows `61` and `62` leave `PAID AMT` blank while typing the cheque amounts inside the cheque number cell (`'...(AED-100000 )'` and `'...(AED-69724)'`), leaving `BALANCE` (`I58`) showing `169,724.00` even though `STATUS = 1` and all `5` instalments sum to `299,593.44`! (Cell `H59` also carries the workbook's only Excel cell comment: `'ADJUSTED IN SOA'`).
     - Similar unposted cheque rows with `STATUS = 1` appear on row `30` (`41,548.50`), row `80` (`24,283.35`), and row `84` (`5,530.00`).
  3. **Three-Way Credit Note Netting Verified:**
     - Row `11` (`INV 239`): `G11 = 103982.92 - 4400.08 = 99,582.84` (nets `CN PARTY` CN `#1`!).
     - Row `71` (`[SUPPLIER_03]-7779-2025`): `G71 = 65432.85 - 48295.17 = 17,137.68` (nets `CN PARTY` CN `#186`!).
     - Row `80` (`[SUPPLIER_03]-7940-2025`): `G80 = 51965.55 - 27682.2 = 24,283.35` (nets `CN PARTY` CN `#191`!).
  4. **Cross-Invoice Offset (`1,260.00`):** `SUPPLIER_02` was overpaid by `1,260.00` on row `10` (`INV 11217082`, `BALANCE = -1,260.00`) and underpaid by exactly `1,260.00` on row `24` (`INV 10224666`, `BALANCE = +1,260.00`), netting to `0.00`.
  5. **Invalid Date Strings in `CHEQUE DATE`:** Row `9` has `'12-DEP-25'` (typo for `Sep-2025` or deposit note) and row `85` has `'cash'`.

---

## 3. Summary of Data Quality Issues Discovered

### 3.1 Duplicate Records
1. **Exact Duplicate Transaction Rows (`9` pairs = `18` rows inside main tables, plus `1` duplicate block row):**
   - `SALSE` rows **`194` & `196`**: Identical Delivery Note `SAL_DN_035` (`Sep-2026`, `AED 47,689.45` net / `58,910.50` gross). Also note `SAL_DN_034` is reused on two *different* rows (`193` on `Sep-2026` for `183,656.92` and `195` on `Sep-2026` for `579,000.00`), while `SAL_DN_036` (row `197`) is also `Sep-2026` for `579,000.00` to the same buyer!
   - `Export` (`8` pairs = `16` exact duplicate rows): Rows `32 & 33` (`INV/2025/012`), `90 & 92` (`INV/2025/028`), `121 & 122` and `123 & 124` (`INV/2025/036`), `129 & 133` and `130 & 134` (`INV/2025/038`), `216 & 219` (`INV/2026/002`), and `255 & 257` (`INV/2026/011`). **Domain note:** In steel shipping, two identical rows on the same export packing list/invoice often represent **two physical bundles/coils/truckloads of identical weight**! In fact, cross-checking `Export` rows `121–124` (`2 × 20.371 MT` and `2 × 20.454 MT` on `Dec-2025`) against `PURCHASE` rows `57–58` (`=25.149+25.149 = 40.741 MT` and `=25.252+25.252 = 40.908 MT` on `Dec-2025`) **proves mathematically that `Export` rows `121–124` are genuine separate bundles, NOT accidental duplicates!** Conversely, `SALSE` rows `194 & 196` share the exact same unique Delivery Note ID `SAL_DN_035` and require deduplication investigation in Phase 3.
   - `PAYMENT RECEIVABLE` row **`59`**: Exact duplicate of row `2` (`SAL_INV_001`) in the stray block below `Table1`.
2. **Duplicate Business Keys Requiring Investigation:**
   - `Expenses` rows **`20` & `21`**: Same typing-center invoice number on `Sep-2025` and `Sep-2025` (`AED 266.05` each).
   - `Expenses` rows **`58` & `63`**: Same accounting invoice `IN26016` (`AED 850.00`) booked on `Apr-2026` (`PENDING`) and again on `May-2026` (`CASH DEPOSIT`) — likely the pending accrual and its subsequent cash settlement entered twice!
   - `PAYMENT PAYBLE` rows **`66` & `86`**: Transport invoice `40082` booked on `Oct-2025` (`7,945.00`) and again on `Nov-2025` (`5,330.00`); cross-checking `Services` rows `40` and `54` reveals row `66` was actually invoice **`40046`** (`7,945.00` on `Oct-2025`), mistyped as `40082` in `PAYMENT PAYBLE`!

### 3.2 Inconsistent Date, Currency, and Numerical Formats
- **`MONTHS` Column Parsing Trap (`71` rows across 5 sheets):** Early 2025 entries were typed as `"25-May"`, `"25-Jun"`, `"25-Jul"`, `"25-Aug"`, which Excel stored as `2025-05`..`2025-08` (`d-mmm`), whereas later rows were typed as `"Oct-25"` (`2025-10`, `mmm-yy`) or `"1-Sep"` / `"1-Nov"`. Four rows (`SALSE` row 4; `Services` rows 40, 169, 180) have a `MONTHS` bucket that disagrees with `INV DATE`. **Rule for Phase 3:** Always derive reporting month/year from `INV DATE`, never from `MONTHS`.
- **Mixed Date vs Text Types (`Export` Col `G`, `PAYMENT RECEIVABLE` Cols `I` & `J`, `PAYMENT PAYBLE` Col `K`):** `53` export dates in Oct 2025 have trailing tab characters (`'Oct-2025\t'`), forcing Excel to store them as **text strings** instead of dates; `PAYMENT RECEIVABLE` mixes dates with `'PENDING'`, `'CHEQUE IN HAND'`, `'RECEIVED'`, and `Jan-2025` year-typos; `PAYMENT PAYBLE` has `'12-DEP-25'` and `'cash'`.
- **Dual Currencies Without a Currency Column:** `Import` is denominated in **USD**, while the other 9 sheets are in **AED** (with zero currency labels on `PURCHASE`, `SALSE`, `Services`, `Expenses`, `Export`, `CN PRIME`, `CN PARTY`, `PAYMENT RECEIVABLE`, `PAYMENT PAYBLE`).
- **Ambiguous Price Unit (`AED/MT` vs `AED/PCS`):** In `PURCHASE`, `70` rows compute `NET = PRICE × QTY MT` while `9` rows compute `NET = PRICE × QTY PCS`. In `SALSE`, `31` rows compute `NET = PRICE × QTY MT` while `42` rows compute `NET = PRICE × QTY PCS`. Comparing raw `PRICE` values across rows without normalizing to `NET AMOUNT / QTY MT` mixes per-piece prices (`AED 16/pc`) with per-ton prices (`AED 2,210/MT`).
- **Text & Party-Name Hygiene (`680` cells with whitespace/quote defects, `18+` multi-spelling entities):** Trailing tabs (`\t`), embedded line breaks (`\n`), stray double quotes, missing spaces, and character typos in company legal suffixes/words (e.g., `"TRANSPOR"` vs `"TRANSPORT"`, `"TRADIN"` vs `"TRADING"`, `"TRASNPORT"` / `"TRANSORT"` vs `"TRANSPORT"`, `"TRCUKS"` vs `"TRUCKS"`, `"L.L.C"` vs `"LLC"`, singular vs plural `"METAL"` vs `"METALS"`, and dropped vowels in buyer names) split single counterparties into 2–4 distinct text strings.

---

## 4. Verified Relationships Between Worksheets

```mermaid
erDiagram
    PURCHASE ||--o{ CN_PARTY : "SUPPLIER + INV.NO = INV REF. (3/4 exact, 1 code variant)"
    PURCHASE ||--o{ PAYMENT_PAYBLE : "MODE=PURCHASE + INV.NO (40/40 2025 invs)"
    SERVICES ||--o{ PAYMENT_PAYBLE : "MODE=SERVICES + INV.NO (47/48 2025 invs)"
    SALSE ||--o{ CN_PRIME : "INV NO = INV REF. (3/3 invs after slash normalization)"
    SALSE ||--o{ PAYMENT_RECEIVABLE : "INV NO = LOCAL SALES INV NO (35/35 2025 invs)"
    PURCHASE o|--o{ SERVICES : "PO REF NO = REF NO (partial, 2025 POs)"
    SALSE o|--o{ SERVICES : "INV NO = REF NO (partial, 2025 deliveries)"
    EXPORT o|--o{ SERVICES : "INV NO = REF NO (partial, Riyadh freight)"
    IMPORT o|--o{ SERVICES : "INV NO / TONNAGE in REF NO & REMARKS (partial)"
```

| Parent Sheet | Child Sheet | Join Key(s) | Verification Result | Important Caveats |
|---|---|---|---|---|
| `SALSE` | `PAYMENT RECEIVABLE` | `SALSE.[INV NO]` = `AR.[LOCAL SALES  INV NO]` | **35 / 35 (`100%`)** of AR invoices match `SALSE` (`SAL_INV_001`–`035`) with exact gross totals | Only **2025** local invoices are in AR (`108` active 2026 `INV`/`DN` documents are absent from AR). One invoice (`SAL_INV_004`) has a `16,561.20` overpayment offset against `SAL_INV_005` (`3,795.70`) and `SAL_INV_006` (`13,765.50` — within `1,000` difference). |
| `SALSE` | `CN PRIME` | `SALSE.[INV NO]` = `CN PRIME.[INV REF.]` | **3 / 3 (`100%`)** match after stripping `/` and `\t` | `SAL_INV_106 (missing-slash raw ref)` in `CN PRIME` omits slashes vs `SAL_INV_106` in `SALSE`. |
| `PURCHASE` | `CN PARTY` | `SUPPLIER NAME` + `INV.NO` = `INV REF.` | **3 / 4** exact (`239`, `[SUPPLIER_03]-7779-2025`, `[SUPPLIER_03]-7940-2025`); **1 / 4** manual prefix (`[PREFIX]2026/005` → `PURCHASE` `INV.NO = 5`) | Supplier invoice numbers are **not globally unique** without `SUPPLIER NAME` (e.g., small integers `5`, `151`, `239`), so composite key `(supplier_id, inv_no)` is required. |
| `PURCHASE` | `PAYMENT PAYBLE` | `MODE='PURCHASE'` + `SUPPLIER NAME` + `INV.NO` | **40 / 40 (`100%`)** of 2025 purchase invoices in AP match `PURCHASE` | Covers **May–Dec 2025** only; 3 invoices in AP are stored net of `CN PARTY` credit notes. |
| `Services` | `PAYMENT PAYBLE` | `MODE='SERVICES'` + `SUPPLIER NAME` + `INV.NO` | **47 / 48 (`97.9%`)** match `Services` | Row `84` in AP (`5,530.00`, `Nov-2025`) has blank `INV NO` and a vendor not present in `Services`; row `66` in AP mistypes `Services` Inv `40046` as `40082`; row `70` records only VAT + commission (`9,915.54`) vs full clearing base (`154,932.54`). |
| `PURCHASE` / `SALSE` / `Export` / `Import` | `Services` | `Services.[ REF NO]` & `[REMARKS]` | **Partial (`28` non-null `REF NO` rows)** | Free-text column mixes single keys (`SAL_INV_001`), slash-concatenated multi-keys (`SAL_INV_xxx/SAL_INV_xxx`), PO numbers, Delivery Notes, and Import invoice IDs. Cannot be enforced as a strict SQL foreign key without a parsed bridge table. |
| **Dual-Role Counterparties** | Across `PURCHASE`, `SALSE`, `Expenses` | Canonical Party Name | **`9` companies** trade as **both Supplier and Customer** (or commission recipient) | Requires a unified `dim_counterparty` table (or separate `customer_id`/`supplier_id` linked to a master `party_id`) in MySQL. |

---

## 5. Confidential Information & Privacy Governance Audit

Per project governance rules, the following sensitive attributes exist in the raw workbook and **must be masked/anonymized before exporting cleaned datasets, SQL seed files, screenshots, or Power BI visuals**:

| Sensitivity Tier | Category | Exact Locations in Raw Workbook | Protection Action for Phases 3–9 |
|---|---|---|---|
| **Tier 1 — Critical PII / HR & Banking** | **Employee Names & Monthly Salaries** | `Expenses.[PAID TO]` (2 named employees with monthly salary amounts and visa records; 1 additional named employee visa in `Expenses.[REMARKS]`) | Replace personal names with `EMPLOYEE_01`, `EMPLOYEE_02`, `EMPLOYEE_03`; separate `expense_category = 'Salary'` / `'Visa & PRO'`; ask user confirmation before showing salary breakdown on Power BI Page 4. |
| **Tier 1 — Critical PII / HR & Banking** | **Individual Commission Recipients & Author Metadata** | `Expenses.[PAID TO]` (2 named individuals), Excel cell comment author on `PAYMENT PAYBLE!H59` | Map individuals to `COMMISSION_AGENT_01`, `COMMISSION_AGENT_02`; strip Excel metadata/comments. |
| **Tier 1 — Critical PII / HR & Banking** | **Bank Wire (TT) & Cheque Numbers** | `Expenses.[REMARKS]` (bank name + TT reference + cheque numbers), `PAYMENT RECEIVABLE.[CHEQ NO/TT]` (`13` cheque refs), `PAYMENT PAYBLE.[CHEQUE NO]` (`71` cheque refs formatted with leading comma) | Redact raw cheque/TT numbers to `PAYMENT_METHOD` (`Cheque`, `Bank_TT`, `WPS`, `Cash`) + synthetic token `CHQ_xxx` if needed for grouping multi-invoice cheques. |
| **Tier 2 — Restricted Tax & Legal IDs** | **Tax Registration Numbers (TRN / Saudi VAT / Commercial Reg.)** | `Export.[TRN]` (`74` rows containing 15-digit `VAT-...` and 10-digit `N.NO-...` identifiers) | Drop raw TRN values; retain only boolean `has_tax_id` or masked token `TAX_ID_01`..`04`. |
| **Tier 2 — Restricted Commercial Identity** | **Company Legal Name & License Renewal** | `Expenses.[PAID TO]` row 55 (reveals company name), invoice prefixes `SAL_INV_xxx`, `Import` contract codes | Refer to focal business generically as **"UAE Steel Trading Co."** and anonymize document prefix if desired. |
| **Tier 3 — Commercial Counterparty PII** | **Customer, Supplier & Service Vendor Names** | `SUPPLIER NAME`, `CUSTOMER NAME`, `BUTYERS NAME`, `BUYER NAME`, `PAID TO`, plus shorthand tags in `SALSE` Cols `N, O` and `PAYMENT RECEIVABLE.[Column1]` / `PAYMENT PAYBLE` Col `M` | Canonicalize spelling variants first, then map deterministically to `PARTY_001`..`PARTY_085` (keeping role labels like `Customer`, `Supplier`, `Logistics Vendor`, `Overseas Mill` and UAE Emirate / Country intact for geographic analysis). |
