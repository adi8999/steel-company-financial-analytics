# Phase 2: Business Understanding & KPI Framework

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


> **Companion Script & Output:** [02_business_model_audit.py](../scripts/02_business_model_audit.py) → [phase2_business_streams_summary.csv](../reports/phase2_business_streams_summary.csv)  
> **Privacy Note:** All counterparty, employee, tax, and banking identifiers remain anonymized per project governance rules.

---

## 1. How This Steel Company Operates (The Commercial Value Chain)

From our Phase 1–2 audit of the 10 worksheets, the focal business is a **UAE-based B2B steel stockholder, processor, and cross-border trader** operating across three linked commercial flows:

```mermaid
flowchart LR
    subgraph Supply["1. Steel Sourcing (Inbound)"]
        MILLS["Overseas Steel Mills\n(China & India — USD)\nImport: 17 Shipments\n7,437.0 MT | USD 3.58M"]
        LOCAL_SUP["UAE Steel Stockholders\n(Dubai / UAQ / Sharjah — AED)\nPURCHASE - CN PARTY\nNet AED 11.68M"]
    end

    subgraph Ops["2. Port, Clearing & Processing"]
        CLEAR["Port Clearance, Customs Duty\n& Mainland VAT Clearing\n(Services: Duty + ~1.72% Comm)"]
        SLIT["Jebel Ali Service Centers\nCoil Slitting, Cutting,\nStorage & Trucking\n(Services: AED 259.2k)"]
    end

    subgraph Demand["3. Sales Channels (Outbound)"]
        UAE_CUST["Domestic UAE Buyers\n(6 Emirates — AED + 5% VAT)\nSALSE (INV + DN) - CN PRIME\nNet AED 13.97M*"]
        KSA_CUST["Export Buyers (Riyadh, KSA)\n(Zero-Rated 0% VAT — AED)\nExport: 63 Invoices\n3,201.7 MT | AED 5.79M"]
    end

    MILLS --> CLEAR --> SLIT
    LOCAL_SUP --> SLIT
    SLIT --> UAE_CUST
    SLIT --> KSA_CUST
```
*\*Note: Domestic sales net figure shown before deduplicating 1 exact duplicate Delivery Note (`SAL_DN_035`, `AED 47,689.45` net) in Phase 3.*

### Three Concrete Operational Characteristics Verified in the Data
1. **Back-to-Back Lot Trading vs. Bulk Stockholding:**
   - Between May 2025 and January 2026, **`33` domestic purchase lines match domestic sales lines 1-to-1 to within `±0.002 MT` inside `10` days**, generating an average **gross trading spread of `7.45%`** before slitting and delivery charges (for example, buying `16.346 MT` of Hot-Rolled Coil at `AED 1,849/MT`, slitting it at a Jebel Ali service center, and selling `16.346 MT` of Slit Coil the same day at `AED 2,082/MT`).
   - Simultaneously, the company imports multi-hundred-ton mill lots from China (`84.2 MT` to `1,266.0 MT` per contract) paid via **USD** advance and balance wire transfers, holding stock across months before selling into Riyadh (`Export`) or the UAE (`SALSE`).
2. **Two-Way Trading Partners (Counterparty Overlap):**
   - In the UAE steel market, **`9` companies appear on both the buying and selling sides** (trading steel sheets, coils, and pipes with one another depending on stock availability), and `2` of the company's largest counterparties account for massive multi-million-dirham flows on both `PURCHASE` and `SALSE`.
3. **Working-Capital Asymmetry:**
   - Overseas mill imports require **upfront USD advances (`10%–30%`) and full balance wires prior to or upon arrival**, whereas domestic UAE buyers frequently receive **30- to 90-day credit terms** settled via Post-Dated Cheques (`PDC`). Managing the cash gap between USD mill wires, supplier PDCs (`PAYMENT PAYBLE`), and customer collections (`PAYMENT RECEIVABLE`) is a central executive challenge for this business.

---

## 2. Critical Accounting & Classification Rules for Analysis

To prevent financial distortion in SQL, Python, and Power BI, every phase from Phase 3 onward will enforce six accounting rules proven during inspection:

| # | Accounting Topic | Verified Finding in Workbook | Standard Rule We Will Apply |
|---:|---|---|---|
| 1 | **VAT Treatment (5% UAE VAT)** | Domestic `SALSE`, `PURCHASE`, `CN PRIME`, `CN PARTY`, and taxable `Services` include `5%` UAE VAT; `Export` (`0%`) and `Import` (settled via clearing bills) do not. | **Revenue, Purchase Value, and Expense KPIs must use `NET AMOUNT` (excluding VAT).** VAT belongs to the Federal Tax Authority, not company revenue. **Receivables, Payables, and Cash Payments use `TOTAL / GROSS AMOUNT` (including VAT)** because customers and the company settle the full VAT-inclusive invoice in cash. |
| 2 | **Contra-Revenue & Contra-Purchases** | `CN PRIME` reverses `AED 136,712.30` net (`3` local sales invoices); `CN PARTY` reverses `AED 80,619.57` net (`4` supplier purchase bills). | Report **Gross Domestic Sales**, **Sales Credit Notes (`CN PRIME`)**, and **Net Domestic Sales (`Gross − CN PRIME`)** explicitly; report **Net Domestic Purchases (`PURCHASE − CN PARTY`)**. |
| 3 | **Delivery Notes (`DN`) vs. Tax Invoices (`INV`)** | In Aug–Sep 2026, `SALSE` switches from `SAL_INV_106` to `SAL_DN_001`–`0123` (`AED 2.53M` net raw; `AED 2.48M` after removing duplicate `SAL_DN_035`). | Tag every `SALSE` row with `document_type IN ('TAX_INVOICE', 'DELIVERY_NOTE', 'CANCELLED')` so Power BI users can view total commercial dispatches (`INV + DN`) or filter strictly to final `TAX_INVOICE` revenue. Exclude `CANCELLED` (`15` rows) from invoice counts and Average Order Value. |
| 4 | **Forensic Separation of `Services` (`AED 2.18M` raw → `AED 290.2k` true direct cost)** | Raw `Services` net total (`AED 2,179,149.00`) hides **`AED 1,775,465.07` of pass-through customs/VAT cargo valuation base** across `5` clearing bills (proven via `PURCHASE` Row 51 `145,017.00 + 2,537.80 comm = 147,554.80` and `PAYMENT PAYBLE` Row 70 `= 9,915.54` paid!) plus **`AED 113,475.00` CapEx (`NEW 6 TON PICKUP`)**. | Classify `Services` into 4 clean buckets: **(a) Direct Operational Logistics, Slitting & Customs Duty (`AED 259,264.31`)**, **(b) Customs Clearing Commissions (`AED 30,944.62`)**, **(c) Capital Expenditure — Vehicle (`AED 113,475.00`, excluded from OpEx)**, and **(d) Pass-Through Cargo Clearing Base (`AED 1,775,465.07`, excluded from OpEx to prevent double-counting)**. |
| 5 | **Dual Currency (`AED` vs. `USD`)** | `Import` is recorded in **USD** (`USD 3,575,660.74` invoiced; `USD 2,992,840.26` paid), while all other 9 sheets are in **AED**. | Store both `amount_usd` and `amount_aed_peg` converted at the official UAE Central Bank peg (**`1 USD = 3.6725 AED`**), clearly noting that bank wire FX spreads (`~3.68–3.70`) add ~`0.2%–0.7%` in actual cash settlement. |
| 6 | **2025 Cutoff on AR / AP Ledgers** | `PAYMENT RECEIVABLE` (`35` invoices) and `PAYMENT PAYBLE` (`88` bills) only cover **May–December 2025** local transactions; `Import` tracks USD payments separately through July 2026. | Scope all AR/AP collection and aging KPIs explicitly to **"Tracked 2025 Domestic Ledger"** (plus separate **"Import USD Payable Balance"**), never falsely claiming 2026 domestic invoices are 100% unpaid or 100% paid. |

---

## 3. Why `Sales − Purchases ≠ Profit` (Crucial Accounting Boundary)

> [!IMPORTANT]
> Under accrual accounting (IFRS / GAAP), **Profit cannot be calculated by subtracting total Purchases and Imports from total Sales and Exports** in this workbook.

Here is the exact mathematical proof from the workbook data:

1. **Total Revenue (Net of Sales Credit Notes & `SAL_DN_035` duplicate):**
   $$\text{Total Net Revenue} = (\text{Domestic INV } 11,628,040.94 + \text{Domestic DN } 2,484,815.66 - \text{CN PRIME } 136,712.30) + \text{Export } 5,791,128.89 = \text{AED } 19,767,273.19$$
2. **Total Steel Procurement Recorded in the Workbook:**
   - Net Domestic `PURCHASE − CN PARTY` = `AED 11,680,833.50`
   - Overseas `Import` (`USD 3,575,660.74 × 3.6725`) = `AED 13,131,614.05`
   - Naive sum of both procurement sheets = `AED 24,812,447.55` (**exceeding revenue by AED `5.94M`!**)
3. **Why Naive Subtraction Is Wrong (Three Concrete Reasons in the Data):**
   - **Unsold & Unshipped Inventory (`USD 2.69M` / `AED 9.87M` in `Import` alone):** In `Import` column `P`, only `5` shipments (`1,713.23 MT`, `USD 889,201.51`) are marked `'SOLD'`. Nine shipments (`2,603.66 MT`, `USD 1,583,553.23` ≈ `AED 5.81M`) are marked `'IN STOCK JAN-26'`, and two June 2026 contracts (`1,790.15 MT`, `USD 1,101,643.75` ≈ `AED 4.05M`) have **not even been received yet**! Under accounting rules:
     $$\text{COGS} = \text{Opening Inventory} + \text{Net Purchases} + \text{Direct Inbound Costs} - \text{Closing Inventory}$$
     Without a physical **September 2026 Closing Inventory Valuation**, COGS cannot be closed.
   - **Potential Inter-Entity Transfer Overlap (`Mar–Jul 2026`):** Several large domestic `PURCHASE` entries in March 2026 (`GI COIL 100 GSM`, `GI COIL 275GSM`, `SEAMLESS PIPE` from a frequent two-way trading partner) match the exact product specifications and timing of arriving `Import` shipments, indicating possible onshore partner/related-entity invoicing that cannot be blindly added to `Import` without an inventory/inter-company elimination schedule.
   - **Missing P&L Components for Net Profit:** Warehouse/office rent, vehicle & equipment depreciation (for the `AED 113,475` pickup truck), bank LC/wire fees, FX realized losses, and UAE Corporate Tax (9%) are not recorded in the workbook.

---

## 4. Official Project KPI Specification & Limitations Matrix

We classify all 15 candidate KPIs from the project brief into **12 Fully Supported KPIs**, **1 Conditionally Supported Lot-Level KPI**, and **2 Excluded / Unsupported Accounting Profit KPIs**:

| # | KPI Name | Status | Exact Formula (Clean Data) | Source Sheet(s) & Currency | Documented Limitations & Analytical Scope |
|---:|---|:---:|---|---|---|
| 1 | **Total Net Sales Revenue** | **Supported** | $\sum \text{Net Domestic Sales (INV + DN)} - \sum \text{Net CN PRIME} + \sum \text{Net Export Sales}$ | `SALSE`, `CN PRIME`, `Export` (**AED**, excl. VAT) | Provide toggle to include/exclude provisional Aug–Sep 2026 Delivery Notes (`DN`). |
| 2 | **Domestic vs. Export Revenue Split** | **Supported** | **Domestic Net Revenue:** $\sum \text{SALSE}_{net} - \sum \text{CN PRIME}_{net}$<br>**Export Revenue:** $\sum \text{Export}_{net}$ | `SALSE`, `CN PRIME`, `Export` (**AED**) | `Export` spans Jun 2025 – Jan 2026 (`AED 5.79M`); either exports paused after Jan 2026 or Feb–Sep 2026 export rows were not yet logged. |
| 3 | **Monthly Revenue Growth (MoM %)** | **Supported** | $\frac{\text{Net Revenue}_{t} - \text{Net Revenue}_{t-1}}{\text{Net Revenue}_{t-1}} \times 100$ | `SALSE`, `CN PRIME`, `Export` (by `INV DATE` month) | Must use `INV DATE` (never `MONTHS`); September 2026 is a **partial month** (data ends `Sep-2026`), which must be annotated on trend charts. |
| 4 | **Total Domestic Purchase Value (Net)** | **Supported** | $\sum \text{PURCHASE}_{net} - \sum \text{CN PARTY}_{net}$ | `PURCHASE`, `CN PARTY` (**AED**, excl. VAT) | Represents domestic AED procurement only; keep separate from `Import` USD mill contracts to avoid potential onshore transfer double-counting. |
| 5 | **Import Value & Volume** | **Supported** | $\sum \text{Import.INV VALUE USD}$ (and $\times 3.6725$ AED peg equiv.) & $\sum \text{Import.QTY MT}$ | `Import` (**USD** & **MT**) | Includes `2` open June 2026 mill contracts (`USD 1.10M`, `1,790.1 MT`) not yet marked `RECEIVED`; report `Received Cargo` vs. `Open/In-Transit` separately. |
| 6 | **Export Value & Volume** | **Supported** | $\sum \text{Export.NET AMOUNT}$ & $\sum \text{Export.QTY MT}$ | `Export` (**AED** & **MT**) | 100% of recorded exports are destined for **Riyadh, KSA** (`5` customers, `2,631.67 MT`, `AED 5,791,128.89`). |
| 7 | **Total Operating & Direct Logistics Expenses** | **Supported** | **SG&A Overhead:** $\sum \text{Expenses.AMOUNT}$ (`AED 471.9k` raw)<br>**Direct Logistics/Processing:** $\sum \text{Services}_{ops\_net} + \sum \text{Clearing Commissions}$ (`AED 290.2k`) | `Expenses`, `Services` (**AED**, excl. recoverable VAT) | Excludes `AED 1,775,465.07` pass-through cargo clearing principal and `AED 113,475.00` pickup truck CapEx. Salary breakdown anonymized (`Payroll` category total only). |
| 8 | **Top Customers & Customer Concentration** | **Supported** | Rank canonical `party_id` by Net Revenue; compute Top-1 / Top-5 share $\%$ & HHI | `SALSE`, `CN PRIME`, `Export` (**AED**) | Requires canonicalizing `18+` multi-spelling names first so split spellings don't understate top customer share. |
| 9 | **Top Suppliers & Supplier Concentration** | **Supported** | Rank canonical `party_id` by Net Domestic Purchases (**AED**) and Overseas Mill Imports (**USD**) | `PURCHASE`, `CN PARTY`, `Import` | Keep Domestic AED Stockholders and Overseas USD Mills in clearly labeled tiers/views. |
| 10 | **Sales & Realized Price by Product** | **Supported (May 25 – Jan 26)** | $\sum \text{Net Revenue}$ & $\text{Realized AED/MT} = \frac{\sum \text{Net Revenue}}{\sum \text{QTY MT}}$ by normalized product family (`HR Sheet`, `HR Coil`, `GI Coil`, `MS Sheet/Plate`, `Pipe/Tube`, `Beam/Angle`, `Scaffolding`) | `SALSE` (May 25 – Jan 26 + 3 Mar-26 rows), `Export` (Jun 25 – Jan 26) | ** Coverage Limitation:** `61.6%` of `SALSE` rows (almost all Feb–Sep 2026 domestic invoices, representing ~`78%` of domestic AED value) lack product/tonnage detail and must be labeled `'Unspecified (Invoice-Summary Only)'` rather than guessed. |
| 11 | **Total Payments Received & Outstanding Receivables (AR)** | **Supported (2025 Domestic Ledger)** | **Tracked 2025 Billed (Gross):** $\sum \text{AR.INV.AMOUNT}$<br>**Verified Collected:** $\sum \text{Reconciled Receipts}$<br>**Outstanding 2025 AR:** $\text{Billed} - \text{Collected}$ | `PAYMENT RECEIVABLE` (**AED**, incl. VAT) | Covers **2025 local sales only** (`SAL_INV_001`–`035`, `AED 2,746,210.91` gross). Must report both **Cash-Posted Collected (`AED 1,157,772.79`)** and **Status=1 / Cheque-Ref Reconciled Discrepancy (`AED 806,982.14`)** vs. **Unpaid / Cheque-in-Hand (`STATUS=0`)** transparently. |
| 12 | **Total Payments Made & Outstanding Payables (AP + Import)** | **Supported (2025 Domestic AP + Import USD)** | **Domestic 2025 AP Paid / Balance:** Reconciled `PAID AMT` (+ embedded cheque amounts) vs. `INV.AMT`<br>**Import USD Paid / Open:** $\sum \text{PAYMENT USD}$ (`USD 2.99M`) vs. $\sum \text{INV VALUE USD}$ (`USD 3.58M` → `USD 582.8k` open) | `PAYMENT PAYBLE` (**AED**), `Import` (**USD**), `Expenses` (**AED**) | Domestic `PAYMENT PAYBLE` covers **May–Dec 2025** `PURCHASE` and `Services` bills only (`AED 909,445.27` unpaid `STATUS=0` rows `85, 90–97`, plus `AED 60,657.57` unposted `STATUS=1` cheques after rescuing `AED 144,265` embedded in `INV 431` cheque text). |
| 13 | **Matched Back-to-Back Gross Trading Spread** | **Conditionally Supported (Matched Lots Only)** | $\text{Spread \%} = \frac{\sum (\text{Sale Net}_{lot} - \text{Purchase Net}_{lot})}{\sum \text{Sale Net}_{lot}} \times 100$ | Matched `PURCHASE` ↔ `SALSE` / `Export` lots (May 25 – Jan 26) | Valid **only** on explicitly matched 1-to-1 back-to-back lots (where exact weight, spec, and date link a purchase to a sale); represents **unit trading spread before slitting/freight**, NOT company-wide Gross Profit. |
| 14 | **Company-Wide Gross Profit** | **Not Supported — Excluded** | Requires $\text{Net Revenue} - (\text{Opening Stock} + \text{Net Purchases} + \text{Direct Inbound Costs} - \text{Closing Stock})$ | *Missing Closing Inventory Schedule* | **Excluded** because >`4,374.0 MT` (`USD 2.69M`) of imported steel is either unsold as of Jan 2026 or unshipped as of Jun 2026, and no Sep 2026 physical stock valuation exists. |
| 15 | **Company-Wide Net Profit** | **Not Supported — Excluded** | Requires $\text{Gross Profit} - \text{Full Accrual OpEx} - \text{Depreciation} - \text{Rent} - \text{Finance/FX} - \text{Tax}$ | *Missing General Ledger & Trial Balance* | **Excluded** because closing inventory, rent, fixed-asset depreciation, bank/FX charges, and tax provisions are absent. |
