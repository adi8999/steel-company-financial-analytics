# Phase 8: Executive Business Insights & Strategic Recommendations (Deliverable 9)

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


**Verification & Simulation Script:** [08_verify_business_insights_metrics.py](../scripts/08_verify_business_insights_metrics.py)  
**Supporting Analytical Tables:** [eda_06_bilateral_dual_role_netting_simulation.csv](../reports/eda_tables/eda_06_bilateral_dual_role_netting_simulation.csv) & [eda_07_matched_spread_by_product_category.csv](../reports/eda_tables/eda_07_matched_spread_by_product_category.csv)

---

## Executive Governance & Analytical Integrity Note

Every insight in this report is derived exclusively from the verified transactions in the company's operational records (`Mar 2025 – Sep 15, 2026`). In strict accordance with financial analytics standards:
- **Zero Unsupported Causal Claims:** Where the data proves *what* changed (e.g., export invoicing halting after January 2026) without recording external management intent, we separate the **verified factual finding** from **commercial hypotheses to validate with management**.
- **No Unadjusted Profit Claims:** Because **`75.10%` (`AED 9.86M`)** of imported Chinese mill steel remained tagged in warehouse stock (`IN STOCK JAN-26`) or open orders (`OPEN_ORDER`), and because facility rent, depreciation, and bank/FX charges are outside the workbook, `Total Sales − Total Purchases` is never treated as Gross or Net Profit. Physical margin analysis is restricted strictly to **exact-tonnage matched back-to-back lots**.
- **Strict Confidentiality:** All corporate entities, payroll totals, tax IDs, and cheque references use anonymized identifiers (`PARTY_001`..`PARTY_097`, `PAYROLL_POOL`).

---

## Summary Roadmap of 8 Verified Business Insights

| # | Insight Domain | Core Quantified Finding | Primary Financial / Operational Impact | Priority |
| :-: | :--- | :--- | :--- | :---: |
| **1** | **Billing & VAT Control** | `AED 2.48M` net (`37` Aug–Sep 2026 DNs) uninvoiced + reused key `SAL_DN_034` (`AED 648.3k`) | `AED 124.3k` unbilled 5% Output VAT cutoff risk & weakened AR legal enforceability | **Immediate (P0)** |
| **2** | **Working Capital & AR** | `50.80%` (`AED 807.0k`) of apparent unpaid 2025 AR is an unposted `STATUS=1` backlog; `2026` AR untracked | False `4.15×` overstatement of 2025 open AR risk (`AED 1.59M` vs. `AED 383.2k` true open) | **Immediate (P0)** |
| **3** | **Bilateral Counterparties** | `8` dual-role UAE traders drive `39.64%` of sales (`AED 7.84M`) & `76.43%` of net local steel buys (`AED 8.92M`) | **`AED 9.11M` (`54.36%`)** of gross two-way cheque float can be eliminated via contra-netting | **High (P1)** |
| **4** | **Physical Unit Margins** | Slitted HR Coil earns **`+13.79%` (`+AED 289/MT`)** vs. **`1.42%–3.67%`** on commodity sheet/GI turns & `0%` on `SAL_INV_005` | `51.0%` of matched gross trading spread came from `27.0%` of tonnage (processed HR Coil/Slit) | **High (P1)** |
| **5** | **Inventory & Mill Payables** | `75.10%` (`AED 9.86M` / `4,393.8 MT`) of imports tagged unsold/open; `\$582.8k` (`AED 2.14M`) mill wires due | High USD wire outflow concentration on `PARTY_070` paired with static post-Jan stock tags | **High (P1)** |
| **6** | **Market & Channel Pivot** | KSA Exports fell from `62.91%` of 2025 sales (`AED 4.44M`) to `AED 0` in Feb–Sep 2026; UAE domestic surged `4.34×` | Shift from `0%` VAT standardized 2-trailer export lots to `5%` VAT credit-heavy local sales | **Strategic (P2)** |
| **7** | **Concentration & Returns** | Top 12 buyers = `79.21%` sales; `PARTY_003` has **`8.12%`** purchase return rate; `PARTY_037` CNs delayed 84–105d | High revenue/supply concentration + cross-quarter VAT distortion (`Q2 -> Q3`) on delayed CNs | **Operational (P2)** |
| **8** | **Data & Accounting Hygiene** | `77.48%` of domestic sales lack `MT` post-Jan 2026; raw `Services` overstated OpEx **`3.48×`** (`AED 2.65M` vs `AED 761.3k`) | Loss of per-ton COGS/shrinkage tracking in 2026 + severe spreadsheet `=SUM()` distortion risk | **Foundational (P1)** |

---

## Detailed Insights, Supporting Calculations & Actionable Recommendations

---

### Insight 1: Uninvoiced Delivery Note Accumulation (`AED 2.48M` Net) & Document Sequence Collision

- **What Happened:**
  Formal UAE Tax Invoice issuance (`SAL_INV_xxx`) stopped after **`2026-07`**. Across August 2026 and September 1–15, 2026, **100% of domestic dispatches (`37` unique Delivery Notes across `38` active rows)** were recorded only on Delivery Notes (`SAL_DN_xxx`). In addition, manual sequence numbering allowed **`SAL_DN_034`** to be assigned to two completely separate dispatches to `PARTY_055` eight days apart (`AED 156,108.38` on `2026-09` and `AED 492,150.00` on `2026-09`), and produced an exact duplicate entry on `SAL_DN_035` (`AED 47,689.45`, removed during cleaning).
- **Supporting Calculation:**
  $$\text{Uninvoiced DN Net Revenue} = \text{AED } 1,157,334.83 \text{ (Aug, 26 DNs)} + \text{AED } 1,327,480.83 \text{ (Sep 1–15, 11 DNs)} = \text{AED } 2,484,815.66$$
  - **Associated 5% UAE Output VAT:** `AED 124,240.79` (**Gross Receivable Exposure = `AED 2,609,056.44`**).
  - **Share of Domestic Business:** `2,923,312.54 / 16,442,522.70 = 17.78%` of lifetime net domestic revenue, and **`21.87%`** of 2026 YTD net domestic revenue (`AED 11,360,705.36`).
- **Why It Matters:**
  1. **UAE VAT Compliance Risk:** Under UAE Federal Tax Authority (FTA) rules, a valid Tax Invoice must be issued within statutory timelines (typically 14 days of date of supply). Carrying 6+ weeks of dispatches (`AED 124.3k` VAT) on provisional Delivery Notes creates VAT audit exposure.
  2. **AR Collection & Dispute Risk:** Institutional B2B steel buyers frequently delay cheque issuance until a formal Tax Invoice is stamped and logged; meanwhile, reused document IDs (`SAL_DN_034` = `AED 648,258.38` combined) risk one of the two shipments being omitted from customer statements.
- **Practical Business Recommendation:**
  1. **Immediate Backlog Conversion:** Issue formal UAE Tax Invoices for all `37` Aug–Sep 2026 Delivery Notes (`AED 2.61M` gross), splitting `SAL_DN_034` into two distinct invoice numbers.
  2. **7-Day DN-to-Invoice SLA & Sequence Lock:** Enforce an operational rule that no Delivery Note remains uninvoiced past **7 calendar days** (and always before month-end cutoff), backed by an automated `UNIQUE` database key constraint on `document_no`.

---

### Insight 2: Working Capital Sub-Ledger Blind Spot — `50.80%` of Apparent Unpaid 2025 AR is a Bookkeeping Posting Backlog

- **What Happened:**
  At face value, the 2025 Accounts Receivable sheet (`PAYMENT RECEIVABLE`, `AED 2,746,210.91` gross billed across all `35` 2025 local invoices) shows only `AED 1,157,772.79` (`42.16%`) in `RECEIVED AMOUNT`, implying `AED 1,588,438.11` (`57.84%`) is uncollected. Forensic reconciliation proved that over half of that balance was already collected or offset, while **no AR or AP sub-ledger exists in the workbook for 2026 invoices (`AED 12.72M` net revenue) or KSA exports (`AED 5.79M`)**.
- **Supporting Calculation:**
  Decomposition of the **`AED 1,588,438.11`** unposted 2025 AR balance across customers (`[Q11]`):
  - **Marked `STATUS = 1` Collected Without Cash Amount Typed (`50.80%`):**
    `PARTY_028` (`AED 421,077.85`, 4 cheque refs) + `PARTY_031` (`AED 285,412.80`, 1 cheque ref) + `PARTY_024` (`AED 100,491.49`, marked `RECEIVED`) = **`AED 806,982.14`**.
  - **Post-Dated Cheques (`PDC`) Physically in Hand (`25.07%`):**
    `PARTY_005` (`3` cheques on `STATUS = 0`) = **`AED 398,250.92`**.
  - **Cross-Invoice Lump-Sum Netting (`PARTY_014` = `AED 0.00`):**
    `SAL_INV_004` (`-AED 14,927.02` overpayment) + `SAL_INV_005` (`+AED 3,226.34`) + `SAL_INV_006` (`+AED 11,700.67` `OPEN_UNPAID`) = **`AED 0.00`** (`AED 124,035.19` billed vs. `AED 124,035.19` collected).
  - **Genuinely Open Unpaid 2025 AR (`24.12%` of unposted / `13.95%` of total 2025 gross billed):**
    `PARTY_008` (`AED 355,505.42` across 4 Dec-2025 invoices on ~86-day terms) + `PARTY_029` (`AED 27,699.63`) = **`AED 383,205.05`**.
- **Why It Matters:**
  Unreconciled sub-ledgers distort executive credit decisions in both directions: management sees a falsely alarming `AED 1.59M` unpaid 2025 figure (`4.15×` the true `AED 383.2k` open balance), wastes relationship capital chasing customers like `PARTY_014` (`AED 0` net balance) or `PARTY_028` (already marked paid), and lacks structured aging visibility on the much larger **2026 domestic & export receivables pool**.
- **Practical Business Recommendation:**
  1. **48-Hour Bank Verification Sprint:** Reconcile bank statements against the `6` `STATUS = 1` rows (`AED 806,982.14`) and `3` `PAYMENT PAYBLE` unposted cheque rows (`AED 60,657.57`) to post exact cleared dirham amounts.
  2. **Targeted Collection Focus:** Direct 2025 credit follow-up strictly to **`PARTY_008` (`AED 355,505.42` open)**, **`PARTY_029` (`AED 27,699.63` open)**, and **`PARTY_005` (`AED 398,250.92` PDC clearance)**.
  3. **Extend AR/AP Tracking to 2026 & Exports:** Adopt the relational `receivables` and `payables` schema across all 2026 Tax Invoices, Delivery Notes, and KSA Export invoices with customer-level lump-sum payment allocation.

---

### Insight 3: Bilateral Inter-Stockist Trading — `AED 9.11M` (`54.36%`) Gross Cheque Float Reduction via Contra-Netting

- **What Happened:**
  Entity resolution across all 10 worksheets revealed that **8 active UAE steel stockists** act simultaneously as **both Customer and Supplier** (`is_dual_role_trader = 1`). These 8 counterparties account for **`39.64%` (`AED 7,835,602.82`)** of total company net revenue AND **`76.43%` (`AED 8,927,259.59`)** of net domestic steel purchases (`AED 11,680,833.50`).
- **Supporting Calculation:**
  From [eda_06_bilateral_dual_role_netting_simulation.csv](../reports/eda_tables/eda_06_bilateral_dual_role_netting_simulation.csv), total two-way trade across the 8 dual-role counterparties is:
  $$\text{Gross Two-Way Settlement Flow} = \text{AED } 9,218,356.26 + \text{AED } 10,502,658.34 = \text{AED } 19,721,014.60$$
  $$\text{Offsettable Contra Volume} = \sum_{i=1}^{8} 2 \times \min(\text{Sales}_i, \text{Purchases}_i) = \text{AED } 10,721,187.34 \text{ (}54.36\% \text{ reduction)}$$
  - **#1 Bilateral Partner (`PARTY_006`, Dubai):** `AED 3,295,563.58` net sales (#1 Customer) vs. `AED 3,718,750.50` net purchases (#1 Domestic Supplier) -> **`AED 6,591,127.15` (`93.97%`)** of `AED 7.01M` two-way cash flow offsets to a net payable residual of just **`AED 423,186.92`**.
  - **#2 Bilateral Partner (`PARTY_001`, Dubai):** `AED 612,561.30` net sales vs. `AED 2,680,140.98` net purchases (and currently holds **`97.3%` / `AED 944,338.06`** of our unpaid 2025 domestic AP) -> **`AED 1,225,122.59`** offsettable.
- **Why It Matters:**
  Exchanging gross incoming and outgoing post-dated cheques with the exact same trading partners creates asymmetric liquidity risk: if a counterparty's cheque clears late while our outgoing PDC hits the bank on time, working capital is squeezed unnecessarily.
- **Practical Business Recommendation:**
  Execute formal **Monthly Bilateral Contra-Settlement Addendums** (compliant with UAE VAT full tax-invoice exchange rules — full VAT invoices are still issued by both sides, while settlement is netted via signed monthly contra statements) starting with **`PARTY_006`**, **`PARTY_001`**, **`PARTY_014`**, **`PARTY_005`**, and **`PARTY_008`**.

---

### Insight 4: Value-Added Coil Slitting Generates `3.8×–9.7×` Higher Physical Unit Margins (`13.79%`) Than Commodity Sheet Turns (`1.42%–3.67%`)

- **What Happened:**
  Pairing all **`32` exact-tonnage back-to-back physical steel lots** (`461.036 MT` where itemized purchase weight, category, and date window matched domestic resales) revealed an overall weighted gross trading spread of **`+7.40%` (`+AED 152.85/MT`, `+AED 86,995.24`)**, but exposed wide profitability divergence between **processed/slitted steel** and **unprocessed wholesale resales**.
- **Supporting Calculation:**
  From [eda_07_matched_spread_by_product_category.csv](../reports/eda_tables/eda_07_matched_spread_by_product_category.csv):
  - **Hot-Rolled (HR) Coil & Slit (`4` lots, `124.489 MT`):** Buy `AED 1,803.65/MT` -> Sell `AED 2,092.28/MT` = **`+AED 288.63/MT` (`+13.79%` gross margin; `AED 44,359.50` = `50.99%` of total matched gross spread on just `27.0%` of tonnage)**. Spreading all third-party slitting bills (`AED 17,343.55`) across the `350.18 MT` of HR Coil & Slit sold gives roughly `AED 40/MT`, so the spread after slitting is still about **`+AED 248/MT` (`~11.9%`)**.
  - **HR Chequered Sheet (`80.733 MT`) & Structural Beams (`40.555 MT`):** **`+8.78%` (`+AED 175.25/MT`)** and **`+7.80%` (`+AED 189.76/MT`)**.
  - **Unprocessed GI Coil Wholesale Turns (`8` lots, `138.710 MT`):** Buy `AED 2,082.50/MT` -> Sell `AED 2,161.87/MT` = **`+AED 79.37/MT` (`+3.67%`)**.
  - **Unprocessed HR Sheet Turns (`7` lots, `70.314 MT`):** Buy `AED 1,655.40/MT` -> Sell `AED 1,679.31/MT` = **`+AED 23.91/MT` (`+1.42%`)** (including 1 bundle line at `-0.51%`).
  - **Tubes & Hollow Sections (`SAL_INV_040`, `3` lines, `5.797 MT`):** Bought and sold at `AED 16,519.75` = **`0.00%` markup (`AED 0.00` spread)**.
- **Why It Matters:**
  A `1.4%–3.7%` gross spread leaves little room for local delivery, commissions, and overhead. It also carries the same 30–90 day credit risk per dirham of revenue as a `13.8%` slitted coil order.
- **Practical Business Recommendation:**
  1. **Shift Product Mix Toward Service-Center Slitting:** Prioritize importing master HR and GI coils for custom-width slitting at Jebel Ali service centers rather than reselling full unprocessed local stockist sheets at `<3.5%` gross spreads.
  2. **Minimum Margin Floor Governance:** Institute a **`5.0%` minimum gross-spread threshold** (after freight/processing) on standard credit sales, requiring executive sign-off for zero-margin accommodation trades (`SAL_INV_005`).

---

### Insight 5: Overseas Mill Inventory Lock-Up (`AED 9.86M` Tagged Unsold/Open) & `\$582,820` Near-Term USD Wire Exposure

- **What Happened:**
  Direct Chinese (16 shipments) and Indian (1 shipment) imports totaled **`6,107.030 MT`** valued at **`USD 3,575,660.74` (`AED 13,131,614.05` @ `3.6725` peg)** — representing **`52.92%`** of all steel procurement. However, `75.10%` of imported value sits in non-closed stock tags, and **`USD 582,820.75` (`AED 2,140,409.20`)** remains payable on two June 2026 Chinese HR Coil contracts.
- **Supporting Calculation:**
  - `SOLD` (`5` shipments): `1,713.227 MT` = `USD 889,201.51` (`AED 3,265,592.53`, **`24.87%`**).
  - `IN STOCK JAN-26` (`9` shipments): `2,603.654 MT` = `USD 1,583,553.23` (`AED 5,815,599.24`, **`44.29%`**).
  - `OPEN_ORDER` (`2` Jun-2026 `PARTY_070` HR Coil contracts): `1,790.149 MT` = `USD 1,101,643.75` (`AED 4,045,786.67`, **`30.81%`**) minus `USD 518,823.00` wired advances = **`USD 582,820.75` (`AED 2,140,409.20`) open balance**.
  - *(Data Limitation Note: Because domestic sales stopped recording item/MT weights in Feb 2026, part of the `2,603.654 MT` tagged `IN STOCK JAN-26` was likely sold inside the `AED 10.93M` Feb–Sep 2026 unitemized domestic sales without updating the `Import` tab's static January status text.)*
- **Why It Matters:**
  Mill CIF values ranged from `AED 1,499` to `AED 2,065/MT`, against a local stockist purchase median of `AED 1,764/MT`. A true landed-cost comparison still needs duty, clearing, and port freight allocated per lot, so no cost-advantage percentage is claimed here. Imports also require **USD advance and balance wires** (`USD 2.99M` / `AED 10.99M` already wired), while UAE customers pay in AED on 30–90 day credit or post-dated cheques.
- **Practical Business Recommendation:**
  1. **Physical Lot-to-Dispatch Stock Audit:** Reconcile physical Jebel Ali / warehouse coil tags against the `9` `IN STOCK JAN-26` shipments (`2,603.66 MT`) and `2` arriving `PARTY_070` lots (`1,790.15 MT`) to establish true September 2026 closing inventory and unlock accurate quarterly Gross Profit reporting.
  2. **Pre-Sell Allocation Against the `\$582.8k` Open Mill Balance:** Ring-fence incoming collections or pre-booked domestic customer orders against `IMP_CNT_11` (`\$294.5k` due) and `IMP_CNT_12` (`\$288.3k` due) prior to vessel arrival/customs VAT assessment.

---

### Insight 6: Complete Halt of KSA Overland Exports After Jan 2026 Alongside a `4.34×` UAE Domestic Expansion

- **What Happened:**
  Between June 2025 and January 2026, zero-rated overland exports to 6 buyers in Riyadh, Saudi Arabia generated **`AED 5,791,128.90`** (`63` invoices, `2,626.248 MT`), driving **`62.91%`** of 2025 revenue (`AED 4.44M`) and **`77.28%`** of January 2026 revenue (`AED 1.35M`). After **`2026-01`**, export billing dropped to **`AED 0.00`** for 7.5 consecutive months (`Feb – Sep 15, 2026`), while UAE domestic net revenue scaled **`4.34×`** from `AED 2,615,438.93` in 2025 (`AED 326.9k/month` over 8 months) to **`AED 11,360,705.36`** in 2026 YTD (`AED 1,336.5k/month` over 8.5 months).
- **Supporting Calculation:**
  - **HR Sheet Price Comparison (`[Q06]`):** Itemized KSA Export HR Sheet realized **`AED 1,757.52/MT`** (`2,266.399 MT`) vs. itemized UAE Domestic HR Sheet at **`AED 1,752.13/MT`** (`494.035 MT`) — virtually identical gross top-line pricing, before accounting for **`AED 55,786.52`** in tracked Riyadh cross-border export freight bills (`Services`).
- **Why It Matters:**
  KSA exports offered two structural advantages: (1) highly predictable `~48–40.5 MT` two-trailer order sizes (`Median = AED 86.5k`), and (2) `0%` zero-rated export VAT treatment (helping absorb `5%` input VAT paid on local purchases and customs clearing). Conversely, if Riyadh freight was borne by the company at identical `~AED 1,755/MT` pricing, domestic UAE sales yield better netback per ton. *(Because the workbook does not state why KSA billing ceased after `2026-01`, management confirmation is required.)*
- **Practical Business Recommendation:**
  Review netback economics (`Riyadh price minus cross-border freight & border clearance`) with commercial leadership. If the netback beats domestic sales after freight, re-engage dormant anchor accounts **`PARTY_064` (`AED 2.71M` historical)** and **`PARTY_061` (`AED 1.50M`)** to diversify domestic UAE market risk.

---

### Insight 7: Counterparty Concentration (`Top 12 Buyers = 79.21%`), `PARTY_003` Return Outlier (`8.12%`) & Cross-Quarter Credit Note Delays

- **What Happened:**
  Revenue and supply are heavily concentrated, and return anomalies cluster in specific accounts:
  1. **Top 12 of 49 active customers (`24.5%`)** generate **`79.21%` (`AED 15,656,998.65`, `Gini = 0.708`)** of net sales; **Top 5 of 28 steel suppliers** represent **`75.84%` (`AED 18,816,695.24`, `Gini = 0.736`)** of steel procurement.
  2. **Supplier Return Outlier (`PARTY_003`):** Accounted for **`76.29%` (`AED 61,505.49` across `29.395 MT`)** of all purchase credit notes — an **`8.12%` return rate** on `AED 757,910.57` purchased (`11.4×` higher than `PARTY_001`'s `0.71%` and `0.00%` across the other 26 steel suppliers).
  3. **Cross-Quarter Sales Reversal Lag (`PARTY_037`):** While `SAL_CN_001` (`AED 83,725` on `INV/082`) was corrected on the **same day (`0` days)**, `CN/002` (`AED 31,803` on `INV/045`) and `CN/003` (`AED 21,185` on `INV/055`) were issued **105 days and 84 days after April billing** (`Q2 -> Q3`).
- **Supporting Calculation:**
  $$\text{PARTY\_003 Return Rate} = \frac{\text{AED } 72,359.40}{\text{AED } 891,659.50} = 8.12\% \quad \text{vs.} \quad \text{PARTY\_001} = \frac{\text{AED } 22,487.15}{\text{AED } 3,175,594.18} = 0.71\%$$
  All other steel suppliers have no credit notes on record.
- **Why It Matters:**
  Physical returns of 29.2 MT of heavy steel plates/sheets generate unrecovered crane, warehousing, and trucking losses, while 3-month delayed customer credit notes overstate Q2 revenue/output VAT and depress Q3 figures (`-17.9%` hit to July 2026 gross domestic invoicing).
- **Practical Business Recommendation:**
  1. **Pre-Delivery Spec Check on `PARTY_003`:** Require Mill Test Certificate (MTC) thickness/surface verification prior to yard offloading on `PARTY_003` lots before releasing post-dated cheques.
  2. **14-Day Claims Window:** Include a standard 14-day quality/quantity claim window on all sales Tax Invoices and Delivery Notes so credit adjustments close within the same VAT quarter.

---

### Insight 8: Post-January 2026 Data Granularity Collapse & Spreadsheet Formula Vulnerability (`AED 5.79M` Export Double-Count & `3.48×` OpEx Distortion)

- **What Happened:**
  Three systemic data-recording vulnerabilities emerged during our forensic audit:
  1. **Loss of Item & Weight Tracking (Feb–Sep 2026):** `101` of `174` domestic sales lines (**`AED 10,934,386.43` = `77.48%`** of gross domestic revenue) and `48` of `138` domestic purchase lines (**`AED 5,524,064.56` = `46.97%`** of gross domestic purchases) were entered as invoice-level totals without `ITEM`, `QTY PCS`, `QTY MT`, or `PRICE`.
  2. **Spreadsheet Formula Overstatements:** Raw `=SUM()` formulas over embedded section subtotals doubled `Export!K346` to **`AED 11,582,257.79`** (`+AED 5.79M` error) and inflated `CN PARTY!M22` to **`AED 154,115.20`** (`+91.2%` error over true `AED 80,619.57`).
  3. **Expense & Cash-Timing Mixing:** Recording `AED 1,775,465.07` of pass-through import cargo customs valuation principal and `AED 113,475.00` of pickup truck CapEx inside `Services` overstated apparent expenses **`3.48×`** (`AED 2,650,202.85` raw vs. **`AED 761,262.78` verified OpEx**), while cash-date entry booked two payroll runs in Feb 2026 (`AED 53.5k`) vs. `AED 0` in Apr 2026, and booked `AED 97.6k` of March sales commissions in April.
- **Why It Matters:**
  Relying on manual Excel tabs with mixed subtotals and missing weights prevents perpetual inventory control, hides potential yard shrinkage, and exposes executive reporting to multi-million-dirham formula errors.
- **Practical Business Recommendation:**
  Transition operational bookkeeping onto the normalized schema designed in Phase 4 ([01_schema_mysql.sql](../sql/01_schema_mysql.sql)) with three mandatory validation rules: (a) **`qty_mt > 0` and `product_category` required** on every steel purchase/sale line, (b) dedicated GL clearing accounts separating **`Import VAT Pass-Through Principal`** and **`Fixed-Asset CapEx`** from **`Operating Expenses`**, and (c) separate `accrual_month` vs. `payment_date` columns on payroll and commissions.
