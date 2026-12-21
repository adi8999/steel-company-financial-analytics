# Deliverable 2: Complete Workbook Data Dictionary

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


> **Scope:** Documents **every worksheet (`10`) and every populated column (`131` headered columns + `5` unnamed columns with data = `136` columns)** in `2-ALL REPORT.xlsx`.  
> **Convention:** Exact Excel header names (including original typos and leading/trailing spaces) are shown in backticks so Phase 3 Python cleaning scripts match the raw file verbatim.

---

## Sheet 1: `PURCHASE` (`138` Transaction Rows | Used Range `A1:Q178`)
*Domestic UAE steel purchases in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `MONTHS` | Accounting month label | `date` (mixed `d-mmm` day=25 & `mmm-yy` day=1) | `DATE` (derive from `INV DATE`) | `0` (`0.0%`) | `22` rows stored as `2025-MM-25` due to `"25-May"` entry format | Public |
| `B` | `MODE` | Transaction type constant (`'PURCHASE'`) | `text` | `VARCHAR(20)` | `0` (`0.0%`) | Single constant value | Public |
| `C` | `SUPPLIER NAME` | Legal name of domestic UAE steel supplier | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | `26` raw strings; multiple typos/tabs/newlines/quotes | **Confidential (Anonymize)** |
| `D` | `STATE` | UAE Emirate of supplier (`DUBAI`, `SHARJAH`, `UMM AL QUWAIN`, `ABU DHABI`, `AJMAN`, `RAS AL KHAIMAH`) | `text` | `VARCHAR(40)` | `0` (`0.0%`) | `8` raw casing/trailing-space variants for `6` Emirates | Public |
| `E` | `PO REF NO` | Internal Purchase Order reference (`PO_xxx`) | `text` | `VARCHAR(40)` | `119` (`86.2%`) | Populated only on `19` rows in May–Nov 2025 | Internal |
| `F` | `INV.NO` | Supplier's tax invoice number | `number` (111), `text` (27) | `VARCHAR(50)` | `0` (`0.0%`) | Composite key with `SUPPLIER NAME`; trailing spaces on 3 rows | Internal |
| `G` | `INV DATE` | Supplier invoice issue date (`2025-05` to `2026-09`) | `date` | `DATE` | `0` (`0.0%`) | Authoritative transaction date | Public |
| `H` | `ITEM NAM` *(typo)* | Steel product description & dimensions (e.g., `HR COIL`, `GI COIL`, `HR SHEET`, `MS TUBE`, `UB BEAM`, `SEAMLESS PIPE`, `SCAFFOLDING`) | `text` | `VARCHAR(150)` | `48` (`34.8%`) | Missing on most rows from Feb–Sep 2026 | Public |
| `I` | `GARDE` *(typo)* | Steel metallurgical / coating grade (`A36`, `S275JR`, `S355JR`, `S235`, `Q235`, `SPHT1`/`SPHT-1`, `Z100`, `100GSM`) | `text` | `VARCHAR(30)` | `58` (`42.0%`) | `SPHT1` vs `SPHT-1` variant; blank after Jan 2026 | Public |
| `J` | `QTY PCS` | Quantity in physical pieces / coils / sheets | `number` (`1`–`976`) | `INT` | `60` (`43.5%`) | `3` cells use addition formulas (e.g. `=55+55`) | Public |
| `K` | `QTY MT` | Weight in Metric Tons (`0.772`–`141.300` MT) | `number` | `DECIMAL(12,3)` | `59` (`42.8%`) | Merged `K10:K12` combines 3 items (`=7.54+8.482+7.905`) | Public |
| `L` | `PRICE` | Unit price in AED (**either AED/MT or AED/PCS**) | `number` (`19`–`2,638`) | `DECIMAL(12,2)` | `59` (`42.8%`) | `70` rows per MT, `9` rows per PCS; merged `L10:L12` | Public |
| `M` | `NET AMOUNT` | Line/invoice amount before VAT (AED) | `number` (formula or hardcoded) | `DECIMAL(14,2)` | `2` (`1.4%`) | `2` missing due to merged `M10:M12` | Public |
| `N` | `VAT 5%` | UAE Value Added Tax in AED (5% or 0%) | `number` (formula) | `DECIMAL(14,2)` | `2` (`1.4%`) | `0` on `3` zero-rated rows (`51, 95, 96`); merged `N10:N12` | Public |
| `O` | `TOAL AMOUNT` *(typo)* | Gross payable amount incl. VAT (`NET + VAT`, AED) | `number` (formula) | `DECIMAL(14,2)` | `2` (`1.4%`) | Merged `O10:O12` | Public |
| `P` | *(blank)* | Unused empty column | `empty` | *Drop* | `138` (`100%`) | Completely empty | — |
| `Q` | *(no header)* | Ad-hoc scratch return calculation (`Q78:Q86`) | `number` (`6` cells) | *Drop* | `132` (`95.7%`) | Scratchpad notes for Jan 2026 coil return; **exclude** | — |

---

## Sheet 2: `CN PRIME` (`6` Transaction Rows | Used Range `A1:P42`)
*Tax Credit Notes issued by the company to domestic customers in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `MONTHS` | Credit note month (`2026-07`) | `date` | `DATE` | `0` (`0.0%`) | All 6 rows in Jul 2026 | Public |
| `B` | `MODE` | Transaction mode (`'CN'`) | `text` | `VARCHAR(10)` | `0` (`0.0%`) | Constant `'CN'` | Public |
| `C` | `BUTYERS NAME` *(typo)* | Customer receiving the credit note | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | Trailing `\t`; singular/plural variant vs `SALSE` | **Confidential (Anonymize)** |
| `D` | `STATE` | Customer UAE Emirate (`DUBAI`) | `text` | `VARCHAR(40)` | `0` (`0.0%`) | Matches `SALSE` | Public |
| `E` | `INV REF.` | Original local sales invoice reversed | `text` | `VARCHAR(40)` (FK → `SALSE`) | `0` (`0.0%`) | `SAL_INV_106 (missing-slash raw ref)` missing `/` separators; trailing `\t` | Internal |
| `F` | `TAX CREDIT NOTE NO` | Official Credit Note ID (`SAL_CN_001`–`003`) | `text` | `VARCHAR(40)` | `0` (`0.0%`) | Composite PK with line number; trailing `\t` | Internal |
| `G` | `INV DATE` | Credit note issue date (`2026-07`) | `date` | `DATE` | `0` (`0.0%`) | Date of reversal (not original invoice date) | Public |
| `H` | `ITEM NAM` *(typo)* | Returned item description | `text` | `VARCHAR(150)` | `0` (`0.0%`) | Recovers item details missing on Apr/Jul 2026 `SALSE` rows! | Public |
| `I` | `GARDE` *(typo)* | Steel grade (`A36`) | `text` | `VARCHAR(30)` | `5` (`83.3%`) | Blank on painted scaffolding items | Public |
| `J` | `QTY PCS` | Returned piece count (`100`–`700`) | `number` | `INT` | `0` (`0.0%`) | All 6 rows priced per piece (`M = L * J`) | Public |
| `K` | `QTY MT` | Returned weight in Metric Tons | `empty` | `DECIMAL(12,3)` | `6` (`100%`) | Blank on all 6 transaction rows | Public |
| `L` | `PRICE` | Unit credit price per piece (AED) | `number` | `DECIMAL(12,2)` | `0` (`0.0%`) |AED `31.63`–`985.00` per piece | Public |
| `M` | `NET AMOUNT` | Net credit amount excl. VAT (AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | Sums to `AED 136,712.30` | Public |
| `N` | `VAT 5%` | Reversed 5% output VAT (AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | Sums to `AED 6,835.61` | Public |
| `O` | `TOAL AMOUNT` *(typo)* | Gross credit note value incl. VAT (AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | Sums to `AED 143,547.91` | Public |
| `P` | `REMARKS` | Free-text remarks | `empty` | `VARCHAR(255)` | `6` (`100%`) | Empty on all rows | — |

---

## Sheet 3: `SALSE` *(typo for SALES)* (`190` Rows: `175` Active + `15` Cancelled | Used Range `A1:O212`)
*Domestic UAE sales invoices and delivery notes in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `MONTHS` | Reporting month label | `date` | `DATE` | `0` (`0.0%`) | Row 4 says May (`2025-05`) for a `Jun-2025` invoice; row 14 stored as `2025-09` (`1-Sep`) | Public |
| `B` | `MODE` | Transaction mode (`'SALES'`) | `text` | `VARCHAR(20)` | `0` (`0.0%`) | Constant `'SALES'` (even on `DN` rows) | Public |
| `C` | `CUSTOMER NAME` | Domestic buyer name (or `'INV-CANCELLED'`) | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | `15` rows are `'INV-CANCELLED'`; heavy `\t`/`\n`/spelling variants | **Confidential (Anonymize)** |
| `D` | `STATE` | Buyer's UAE Emirate | `text` | `VARCHAR(40)` | `15` (`7.9%`) | Missing only on the `15` cancelled invoices; `12` text variants across `6` Emirates | Public |
| `E` | `INV NO` | Tax Invoice (`SAL_INV_NNN`) or Delivery Note (`SAL_DN_NNN`) number | `text` | `VARCHAR(40)` | `0` (`0.0%`) | Multi-line invoices share `INV NO`; `SAL_DN_034` & `SAL_DN_035` duplicated in Sep 2026 | Internal |
| `F` | `INV.DATE` | Invoice / Delivery Note date (`2025-05` to `2026-09-15`) | `date` | `DATE` | `15` (`7.9%`) | Missing only on the `15` cancelled invoices | Public |
| `G` | `ITEM NAME` | Sold steel item description (or transport recharge on row 20) | `text` | `VARCHAR(150)` | `117` (`61.6%`) | Missing on `102` active Feb–Sep 2026 rows + `15` cancelled rows | Public |
| `H` | `QTY PCS` | Sold piece count (`1`–`976`) | `number` | `INT` | `124` (`65.3%`) | Formula `=30+58` on row 68 | Public |
| `I` | `QTY MT` | Sold weight in Metric Tons (`0.772`–`147.030` MT) | `number` | `DECIMAL(12,3)` | `119` (`62.6%`) | Row 32 anomaly: `72.932 MT` for `8` sheets of 12mm (`~7.32 MT` decimal typo!) | Public |
| `J` | `PRICE` | Selling unit price in AED (**per MT or per PCS**) | `number` (`19`–`5,298.75`) | `DECIMAL(12,2)` | `119` (`62.6%`) | `31` rows priced per MT; `42` rows priced per PCS | Public |
| `K` | `NET AMOUNT` | Net sales revenue excl. VAT (AED) | `number` | `DECIMAL(14,2)` | `0` (`0.0%`) | `0` on `15` cancelled rows | Public |
| `L` | `VAT 5%` | 5% UAE Output VAT (AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | `5%` on all active rows | Public |
| `M` | `TOTAL AMOUNT` | Gross invoice value incl. VAT (AED) | `number` (189), `blank-text` (1) | `DECIMAL(14,2)` | `0` (`1` `' '` space!) | **Row 80 bug:** cell `M80` is `' '` instead of `59,292.45`! | Public |
| `N` | *(no header)* | Ad-hoc product/supplier note (`N185`) | `text` (`1` cell) | `VARCHAR(100)` (merge into notes) | `189` (`99.5%`) | Contains supplier/item reference | **Confidential (Anonymize)** |
| `O` | *(no header)* | Internal lot/supplier tag (`O133:O154`) | `text` (`11` cells) | `VARCHAR(50)` (anonymize tag) | `179` (`94.2%`) | Links 11 May–Jul 2026 sales to Purchase Inv `#88` lot | **Confidential (Anonymize)** |

---

## Sheet 4: `CN PARTY` (`5` Transaction Rows | Used Range `A1:P42`)
*Purchase Credit Notes received from domestic steel suppliers in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `MONTHS` | Credit note month | `date` | `DATE` | `0` (`0.0%`) | Stored as `2025-06`, `2025-11`, `2026-07` | Public |
| `B` | `MODE` | Transaction mode (`'PURCHASE'`) | `text` | `VARCHAR(20)` | `0` (`0.0%`) | Constant `'PURCHASE'` | Public |
| `C` | `SUPPLIER NAME` | Supplier issuing the credit note | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | `2` suppliers | **Confidential (Anonymize)** |
| `D` | `STATE` | Supplier Emirate (`DUBAI`) | `text` | `VARCHAR(40)` | `0` (`0.0%`) | Constant `'DUBAI'` | Public |
| `E` | `INV REF.` | Referenced supplier purchase invoice | `number` (2), `text` (3) | `VARCHAR(50)` (FK → `PURCHASE`) | `0` (`0.0%`) | Row 8 uses an abbreviated prefix + `2026/005` corresponding to `PURCHASE` Inv `5` (`Jan-2026`) | Internal |
| `F` | `CREDIT NOTE NO` | Supplier's credit note number (`1`, `186`, `191`, `3`) | `number` | `VARCHAR(40)` | `0` (`0.0%`) | Composite key with `SUPPLIER NAME` | Internal |
| `G` | `INV DATE` | Credit note date (`2025-06` to `2026-07`) | `date` | `DATE` | `0` (`0.0%`) | Valid dates | Public |
| `H` | `ITEM NAM` *(typo)* | Returned/adjusted steel product | `text` | `VARCHAR(150)` | `0` (`0.0%`) | Row 8 says `HR COIL` with grade `Z100` (was `GI COIL` on Purchase Inv `5`) | Public |
| `I` | `GARDE` *(typo)* | Steel grade (`S275JR`, `A36`, `S235`, `Z100`) | `text` | `VARCHAR(30)` | `0` (`0.0%`) | Complete | Public |
| `J` | `QTY PCS` | Returned piece/coil count | `number` | `INT` | `3` (`60.0%`) | Populated on 2 of 5 rows | Public |
| `K` | `QTY MT` | Returned weight in Metric Tons (`0.182`–`22.770` MT) | `number` | `DECIMAL(12,3)` | `0` (`0.0%`) | True sum = `37.055 MT` (Row 22 bug shows `70.888 MT`) | Public |
| `L` | `PRICE` | Credit price per Metric Ton (AED/MT) | `number` (`1,950`–`2,450`) | `DECIMAL(12,2)` | `0` (`0.0%`) | All 5 rows priced per MT (`M = L * K`) | Public |
| `M` | `NET AMOUNT` | Net credit excl. VAT (AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | True sum = `AED 80,619.57` (Row 22 bug double-counts to `181,312.00`) | Public |
| `N` | `VAT 5%` | Reversed 5% input VAT (AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | True sum = `AED 4,030.98` | Public |
| `O` | `TOAL AMOUNT` *(typo)* | Gross credit incl. VAT (AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | True sum = `AED 84,650.55` (Row 22 bug shows `190,377.60`) | Public |
| `P` | `REMARKS` | Remarks | `empty` | `VARCHAR(255)` | `5` (`100%`) | Empty | — |

---

## Sheet 5: `Services` (`171` Transaction Rows | Used Range `A1:N240`)
*Processing (slitting), domestic & export freight, port/customs clearance, plus 5 large trade-clearing/commission bills and 1 vehicle CapEx purchase in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `MONTHS` | Service accounting month | `date` | `DATE` | `0` (`0.0%`) | `3` rows mismatch `INV DATE` month (rows `40, 169, 180`) | Public |
| `B` | `MODE` | Service category (`'SERVICES'` = 162, `'TRANSPORT'` = 9) | `text` | `VARCHAR(20)` | `0` (`0.0%`) | Transport vendors are inconsistently tagged `'SERVICES'` after Nov 2025 | Public |
| `C` | `SUPPLIER NAME` | Logistics / service center / clearing vendor name | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | `27` raw strings with typos (`TRASNPORT`, `TRANSORT`, `TRCUKS`) | **Confidential (Anonymize)** |
| `D` | `STATE` | Vendor Emirate (`DUBAI`, `ABU DHABI`, `SHARJAH`) | `text` | `VARCHAR(40)` | `1` (`0.6%`) | Blank on row `21` | Public |
| `E` | `INV.NO` | Service vendor's invoice number | `number` (147), `text` (24) | `VARCHAR(50)` | `0` (`0.0%`) | Same `INV.NO` often splits across 2 rows: taxable fee (5% VAT) + non-taxable gate pass/toll (0% VAT) | Internal |
| `F` | `INV DATE` | Service invoice date (`2025-05` to `2026-07`) | `date` | `DATE` | `0` (`0.0%`) | Complete | Public |
| `G` | ` REF NO` *(leading space)* | Linked PO, Sales Inv, Delivery Note, Export Inv, or Import Inv | `text` | `VARCHAR(100)` | `143` (`83.6%`) | Populated on `28` rows (May–Nov 2025); multi-ID strings separated by `/` | Internal |
| `H` | `WEIGHT MT` | Processed/cleared steel weight (MT) | `number` | `DECIMAL(12,3)` | `170` (`99.4%`) | Populated only on row `43` (`57.299 MT`) | Public |
| `I` | `NET AMOUNT` | Pre-VAT amount in AED | `number` | `DECIMAL(14,2)` | `0` (`0.0%`) | Includes `AED 1,806,409.69` clearing principal across 5 rows & `AED 113,475` pickup truck CapEx! | Public |
| `J` | `VAT 5%` | UAE Input VAT in AED | `number` | `DECIMAL(14,2)` | `1` (`0.6%`) | Blank on row `48` (`0` intended); `0` on `52` zero-rated rows (Riyadh freight, gate passes, customs duty); `11` mixed-supply rows have partial VAT (`0.84%`–`4.88%`) | Public |
| `K` | `TOAL AMOUNT` *(typo)* | Gross bill amount (`NET + VAT`, AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | Subtotal `K105` omits row `104` | Public |
| `L` | `REMARKS` | Route, service type, customs B/E ref, or commission paid note | `text` | `VARCHAR(255)` | `107` (`62.6%`) | Essential for classifying Slitting vs Freight vs Duty vs CapEx vs Clearing Commission; row 106 has copy-pasted remark | Internal (scrub party names) |
| `M` | `REMARKS` *(duplicate header)* | Secondary remark (slitting/gate pass/tonnage/person tag) | `text` | `VARCHAR(255)` | `153` (`89.5%`) | Row 51 mentions an individual contact + destination city | **Confidential (Scrub names)** |
| `N` | *(no header)* | Reconciliation flag (`1` on rows `40–105`) | `number` | `TINYINT` / *Drop* | `107` (`62.6%`) | Internal accounting check-mark | — |

---

## Sheet 6: `Expenses` (`64` Transaction Rows | Used Range `A1:H79`)
*General & administrative overhead, payroll, visa/PRO, licensing, accounting, and sales commissions in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `SR NO` | Sequential expense voucher number (`1`–`64`) | `number` | `INT` (PK) | `0` (`0.0%`) | Unique `1..64` | Public |
| `B` | `PAID TO` | Payee name (and salary month embedded in text, e.g. `NAME (SALARY AUG-25)`) | `text` | `VARCHAR(120)` + derived `expense_category` | `0` (`0.0%`) | Contains employee names, commission recipient names, and company license name | **Tier 1 Confidential (Anonymize)** |
| `C` | `INV.NO` | Receipt/voucher number or payment channel (`CASH`, ` WPS `) | `number` (39), `text` (25) | `VARCHAR(50)` | `0` (`0.0%`) | Overloaded column: holds `'CASH'`/`' WPS '` on salary rows; duplicate `1901202202019` (rows 20–21) and `IN26016` (rows 58 & 63) | Internal |
| `D` | `INV DATE` | Expense / voucher date (`2025-04` to `2026-08`) | `date` | `DATE` | `0` (`0.0%`) | Row `59` has `INV DATE = Apr-2026` for `MAR-26` salary while `PAYMENT DATE = Mar-2026` (month typo) | Public |
| `E` | `AMOUNT` | Gross expense amount in AED (`41.00`–`112,750.00`) | `number` | `DECIMAL(14,2)` | `0` (`0.0%`) | Includes individual salary figures; no VAT breakdown column | **Tier 1 Sensitive on Salary rows** |
| `F` | `PAYMENT DATE` | Settlement date | `date` | `DATE` | `5` (`7.8%`) | Blank on rows `58, 63, 66, 67, 68` (even though rows `63, 66, 67, 68` state `CASH DEPOSIT` or `BANK TT` in `REMARKS`) | Public |
| `G` | `REMARKS` | Payment method, status (`PENDING`, `WPS`, `CASH PAID`), cheque no, bank TT ref, or employee visa note | `text` | `VARCHAR(100)` → `payment_method`, `payment_status` | `0` (`0.0%`) | Contains raw cheque numbers, a bank wire TT reference, and an employee name on row 56 | **Tier 1 Confidential (Redact refs & names)** |
| `H` | `REMARKS` *(duplicate header)* | Expense sub-type tag (`'COMMISION'`, `'COMMISION PAID '`) | `text` | `VARCHAR(50)` | `59` (`92.2%`) | Populated on `5` commission rows | Public |

---

## Sheet 7: `Export` (`271` Transaction Rows | Used Range `A1:L346`)
*Zero-rated cross-border steel exports to Riyadh, Saudi Arabia in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `MONTHS` | Export month (`Jun 2025` – `Jan 2026`; no Aug 2025 exports) | `date` | `DATE` | `0` (`0.0%`) | `15` rows stored with day=25 (`2025-06`, `2025-07`, `2025-09`) | Public |
| `B` | `MODE` | Transaction mode (`'EXPORT'`) | `text` | `VARCHAR(20)` | `0` (`0.0%`) | Constant `'EXPORT'` | Public |
| `C` | `CUSTOMER NAME` | Saudi Arabian buyer legal name | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | `5` distinct buyers (`6` raw strings due to trailing `\t`) | **Confidential (Anonymize)** |
| `D` | `ADDRESS` | Destination city (`'RIYADH'`) | `text` | `VARCHAR(60)` | `0` (`0.0%`) | Single value `'RIYADH'` | Public |
| `E` | `TRN` | Buyer's Saudi VAT / National Registration Number | `text` | *Redact / Drop* (`has_trn` flag) | `197` (`72.7%`) | Note: rows `61–63` accidentally paste another buyer's `VAT-...` onto a different Riyadh customer! | **Tier 2 Confidential (Redact)** |
| `F` | `INV NO` | Export Commercial Invoice ID (`CORP_PREFIX/INV/YYYY/NNN`) | `text` | `VARCHAR(40)` | `0` (`0.0%`) | `63` distinct invoices; note prefix `CORP_PREFIX/INV/YYYY/...` differs from local `CORP_PREFIX/YYYY/INV/...` | Internal |
| `G` | `INV.DATE` | Export invoice date (`2025-06` to `2026-01`) | `date` (218), `text` (53) | `DATE` | `0` (`0.0%`) | Rows `18–70` (`53` rows) stored as text due to trailing `\t` (`'Oct-2025\t'`) | Public |
| `H` | `ITEM NAME` | Exported steel sheet/plate/API-5L pipe specification | `text` | `VARCHAR(150)` | `0` (`0.0%`) | Complete across all `271` rows! | Public |
| `I` | `QTY NOS` | Exported piece / bundle count (`1`–`635`) | `number` | `INT` | `0` (`0.0%`) | Complete (`10,538` pieces total) | Public |
| `J` | `QTY MT` | Exported weight in Metric Tons (`1.131`–`46.180` MT) | `number` | `DECIMAL(12,3)` | `0` (`0.0%`) | Complete (`2,631.666 MT` total); rows `142, 158, 172, 201` have slight weight copy-paste anomalies vs piece count | Public |
| `K` | `NET AMOUNT` | Export invoice line value in AED (`0%` VAT) | `number` | `DECIMAL(14,2)` | `0` (`0.0%`) | True total = **`AED 5,791,128.89`** (**Cell `K346` double-counts subtotals to `13,626,185.63`!**) | Public |
| `L` | `REMARKS` | Remarks | `empty` | `VARCHAR(255)` | `271` (`100%`) | Empty on all rows | — |

---

## Sheet 8: `Import` (`17` Shipment Rows + `19` Payment-Only Rows = `36` Data Rows | Used Range `A1:P67`)
*International mill purchase contracts, shipments, and **USD** wire payments.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%` of 17 inv rows) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `SR. NO` | Contract sequence number (`1`–`11`) | `number` | `INT` | `5` (`29.4%` — blank on multi-inv sub-rows) | Out of order (`9, 11, 10, 11`) with `11` used twice (rows `45` and `58`) | Public |
| `B` | `CUSTOMER NAME` *(mislabelled!)* | **Overseas Mill / Exporter Name** (NOT a customer!) | `text` | `VARCHAR(120)` → `party_id` | `5` (`29.4%` — fill down from contract row) | `6` overseas suppliers | **Confidential (Anonymize)** |
| `C` | `ADDRESS` | Country of origin (`'CHINA'`, `'INDIA'`) | `text` | `VARCHAR(60)` | `5` (`29.4%` — fill down) | `16` shipments China, `1` India | Public |
| `D` | `ITEM` | Imported product family (`HR SHEET`, `HR COIL`, `GI COIL 100GSM`, `GI COIL 275GSM`, `SEAMLESS PIPE`, `CHEQ SHEET`, `SAW BLADE`) | `text` | `VARCHAR(100)` | `5` (`29.4%` — fill down) | Fill down within contract block | Public |
| `E` | `CONTRACT NO` | Mill sales contract identifier | `text` | `VARCHAR(50)` | `6` (`5` sub-rows + row `45` spot tool order) | Links multiple shipments & payment tranches | Internal |
| `F` | `CONTRACT DATE` | Contract signing date | `date` | `DATE` | `6` (`35.3%`) | Row `19` has `Nov-2025` typo for `Jun-2025` (`20250604`) | Public |
| `G` | `INV NO` | Overseas commercial invoice number | `text` | `VARCHAR(50)` (Shipment PK) | `0` (`0.0%`) | `17` unique invoices (`100%` populated on shipment rows) | Internal |
| `H` | `INV.DATE` | Mill commercial invoice date (`2025-05` to `2026-06`) | `date` | `DATE` | `0` (`0.0%`) | Complete across all `17` shipments | Public |
| `I` | `QTY MT` | Imported weight in Metric Tons (`104.150`–`1,266.014` MT) | `number` | `DECIMAL(12,3)` | `1` (`5.9%` — saw blade row `45`) | Formula `=631.919+49.89` on row `13`; true total = **`6,107.030 MT`** | Public |
| `J` | `INV VALUE USD` | Commercial invoice value in **US Dollars (USD)** | `number` | `DECIMAL(14,2)` | `0` (`0.0%`) | **USD currency!** True total = **`USD 3,575,660.74`** | Public |
| `K` | `PAYMENT USD` | Individual wire transfer amount in **USD** (spans `36` rows: `17` shared + `19` payment-only rows) | `number` | `DECIMAL(14,2)` (normalize to `import_payments` table) | `0` across `36` payment lines | True total paid = **`USD 2,992,840.26`** (`USD 582,820.75` open balance on Contracts #10–11; `-$0.61` & `+$0.34` bank rounding on #2 & #4) | Public |
| `L` | `DATE` | USD payment wire date (`2025-03` to `2026-07`) | `date` | `DATE` | `0` across `36` payment lines | Complete on all `36` payment instalments | Public |
| `M` | `REMARKS` | Payment tranche type (`'ADVANCE'` or blank for balance payment) | `text` | `VARCHAR(40)` | `14` of `36` payment lines | Leading/trailing spaces (`' ADVANCE '`) | Public |
| `N` | `CARGO STATUS` | Arrival status (`'RECEIVED'` or blank) | `text` | `VARCHAR(30)` | `5` (`3` sub-rows `23–25` + `2` open Jun-26 contracts `48, 58`) | Rows `23–25` have `RECEIVED DATE` populated even though `N` is blank | Public |
| `O` | `RECEIVED DATE` | Port arrival / warehouse receipt date (`2025-09` to `2026-03`) | `date` | `DATE` | `3` (`17.6%` — rows `45, 48, 58`) | `9` cells highlighted red in Excel to flag stock arrival | Public |
| `P` | `REMARKS` *(duplicate header)* | Inventory disposition as of Jan 2026 (`'SOLD'`, `'IN STOCK JAN-26'`) | `text` | `VARCHAR(40)` | `3` (`17.6%`) | Valuable inventory audit clue (`4` shipments marked `SOLD`, `10` marked `IN STOCK JAN-26`) | Public |

---

## Sheet 9: `PAYMENT RECEIVABLE` (`41` Main Rows in `Table1` | Used Range `A1:L120`)
*Accounts Receivable collection tracker for **2025 local sales (`SAL_INV_001`–`035`)** in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%` of 41 rows) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `BUYER NAME` | Domestic customer name | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | `14` raw names (all match 2025 `SALSE` buyers after cleaning) | **Confidential (Anonymize)** |
| `B` | `LOCAL SALES  INV NO` *(double space)* | Referenced 2025 local sales invoice (`SAL_INV_001`–`035`) | `text` | `VARCHAR(40)` (FK → `SALSE`) | `0` (`0.0%`) | `35` unique invoices across `41` rows (5 invoices split into 2–3 receipt rows) | Internal |
| `C` | `INV DATE` | Invoice date (`2025-05` to `2025-12-31`) | `date` | `DATE` | `0` (`0.0%`) | Row `12` (`INV/008`) has `Aug-2025` vs `Aug-2025` in `SALSE` (1-day difference) | Public |
| `D` | `PAYMENT TERMS` | Credit period granted in days (`0`, `30`, `45`, `90`) | `number` | `INT` | `2` (`4.9%` — instalment sub-rows `22–23`) | Fill down from row `21` (`45` days) | Public |
| `E` | `DUE DATE` | Calculated payment due date (`=INV DATE + PAYMENT TERMS`) | `date` (formula) | `DATE` | `2` (`4.9%` — rows `22–23`) | Derived formula | Public |
| `F` | ` INV.AMOUNT` *(leading space)* | Gross invoice amount incl. VAT (AED) | `number` | `DECIMAL(14,2)` | `4` (`9.8%` — blank on 2nd/3rd instalment rows `7, 18, 22, 23`) | Note: `SAL_INV_003` and `SAL_INV_007` split `INV.AMOUNT` across 2 rows, whereas `SAL_INV_004`, `SAL_INV_013`, `SAL_INV_016` put full `INV.AMOUNT` on row 1 and blank on follow-up rows! | Public |
| `G` | `RECEIVING AMOUNT` | Cash/cheque amount collected (AED) | `number` | `DECIMAL(14,2)` | `16` (`39.0%`) | Blank on `6` rows that nevertheless have `STATUS=1` and a cheque number or `'RECEIVED'`! | Public |
| `H` | `DEFERENCE` *(typo for DIFFERENCE)* | Row balance (`INV.AMOUNT - RECEIVING AMOUNT`, AED) | `number` (formula) | `DECIMAL(14,2)` | `0` (`0.0%`) | **Bug in `H18`:** repeats `+91,917.79` instead of `0`, inflating `H56` total by `183,835.58`! | Public |
| `I` | `DATE` | Collection date **or** text status (`'PENDING'`, `'CHEQUE IN HAND'`, `'RECEIVED'`) | `date` (27), `text` (14) | Split into `receipt_date` (`DATE`) + `collection_note` (`VARCHAR`) | `0` (`0.0%`) | Rows `25, 28–30` have year-typo `2025-01` instead of `2026-01` | Public |
| `J` | `CHEQ NO/TT` | Customer cheque number (prefixed with leading comma) — **or** misplaced dates on rows `21–23` | `text` (13), `date` (3) | Redact cheque no; rescue `3` dates (`8/11/Jan-2026`) | `25` (`61.0%`) | **Tier 1 payment reference** + 3 misplaced receipt dates | **Tier 1 Confidential (Redact)** |
| `K` | `STATUS` | Settlement flag (`1` = 32 rows, `0` = 9 rows) | `number` | `TINYINT` | `0` (`0.0%`) | Inconsistent with `RECEIVING AMOUNT` on 7 rows (needs rule-based reconciliation in Phase 3) | Public |
| `L` | `Column1` | Default Excel Table header holding internal supplier/source-stock code (`4` distinct codes across `22` rows) | `text` | `VARCHAR(30)` (anonymize code) | `19` (`46.3%`) | Tracks which supplier's back-to-back stock funded the sale | **Confidential (Anonymize)** |

*(Note: Rows `58–120` below `Table1` are an accidental duplicate header + single-row copy of `INV/001` and must be excluded.)*

---

## Sheet 10: `PAYMENT PAYBLE` *(typo for PAYABLE)* (`96` Transaction Rows | Used Range `A1:M106`)
*Accounts Payable & Post-Dated Cheque (PDC) register for **2025 `PURCHASE` & `Services` bills** in **AED**.*

| Col | Exact Excel Header | Business Meaning | Observed Raw Type(s) | Target Clean Type | Missing (`n` / `%`) | Key / Relationship & Quality Notes | Confidentiality |
|---|---|---|---|:---:|---:|---|---|
| `A` | `MODE` | Source ledger (`'PURCHASE'` = 48 rows, `'SERVICES'` = 48 rows) | `text` | `VARCHAR(20)` | `0` (`0.0%`) | Discriminator for composite FK to `PURCHASE` vs `Services` | Public |
| `B` | `SUPPLIER NAME` | Domestic steel supplier or service vendor | `text` | `VARCHAR(120)` → `party_id` | `0` (`0.0%`) | `15` suppliers; one transport vendor name is missing `'T'` (`TRANSPOR`) on all 9 rows | **Confidential (Anonymize)** |
| `C` | `INV NO` | Supplier / service vendor invoice number | `number` (84), `text` (11) | `VARCHAR(50)` | `1` (`1.0%` — row `84`) | Row `66` mistypes `40046` as `40082` | Internal |
| `D` | `INV DATE` | Invoice date (`2025-05` to `2025-12`) | `date` | `DATE` | `0` (`0.0%`) | Minor 1–3 day date discrepancies vs source sheets on 4 rows (`47, 78, 90, 93`) | Public |
| `E` | `PDC` | Credit terms / Post-Dated Cheque tenor in days (`0`–`90`) | `number` | `INT` | `1` (`1.0%` — merged `E81:E82`) | Unmerge & fill down `62` days on row `82` | Public |
| `F` | `DUE DATE` | Calculated payment due date (`=INV DATE + PDC`) | `date` (formula) | `DATE` | `1` (`1.0%` — merged `F81:F82`) | Unmerge & fill down on row `82` | Public |
| `G` | `INV.AMT` | Payable invoice gross amount (net of any `CN PARTY` credit note, AED) | `number` | `DECIMAL(14,2)` | `7` (`7.3%` — merged multi-cheque sub-rows `12–13, 59–62, 82`) | Do **not** fill-down `INV.AMT` on sub-rows without dividing/grouping, or invoice totals will double-count! | Public |
| `H` | `PAID AMT` | Amount paid per cheque/instalment (AED) | `number` | `DECIMAL(14,2)` | `14` (`14.6%`) | Blank on `5` rows (`30, 61, 62, 80, 84`) that have cheque numbers & `STATUS=1` (rows `61–62` embed AED amounts inside `CHEQUE NO` text!) | Public |
| `I` | `BALANCE` | Remaining unpaid invoice balance (AED) | `number` (formula) | `DECIMAL(14,2)` | `24` (`25.0%` — `7` merged cells + `17` blank cells on rows `31–32, 44, 65–67, 69, 73, 79, 90–97`) | Rows `90–97` (`AED 909,021.83` of unpaid Dec 2025 purchases, `STATUS=0`) have **blank** `BALANCE` formulas so they don't appear in column `I`! | Public |
| `J` | `CHEQUE NO` | Issued cheque number (prefixed with leading comma, sometimes with `(AED-...)` note) | `text` | Redact to `CHQ_xxx` token + extract embedded AED amounts | `25` (`26.0%`) | Multiple small `Services` bills share a single batch cheque (e.g., one batch cheque pays `13` invoices!) | **Tier 1 Confidential (Redact)** |
| `K` | `CHEQUE DATE` | Cheque clearing / post-dated date (`2025-06` to `2026-01`, plus `'12-DEP-25'` and `'cash'`) | `date` (70), `text` (2) | `DATE` + `payment_method` | `24` (`25.0%`) | Rows `2` and `5` use formulas (`=D2+100`, `=D5+35`); row `9` has typo `'12-DEP-25'` | Public |
| `L` | `STATUS` | Payment status flag (`1` = 87 rows, `0` = 9 rows) | `number` | `TINYINT` | `0` (`0.0%`) | `0` on rows `85` and `90–97` (`AED 909,445.27` unpaid) | Public |
| `M` | *(no header)* | Linked customer / project allocation tag (`11` rows: `68, 71, 72, 90–97`) | `text` | `VARCHAR(30)` (anonymize tag) | `85` (`88.5%`) | Back-to-back trade tag linking supplier payable to buyer deal | **Confidential (Anonymize)** |
