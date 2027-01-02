# 11-Page Executive Power BI Dashboard Blueprint

> **Design System:** Steel Navy (`#0F172A`), Steel Blue (`#0284C7` Tax Inv / Primary), Amber (`#D97706` Uninvoiced DN / Open PO / Partial Month\*), Emerald (`#059669` Export / Physical Stock / Positive), Violet (`#7C3AED` 5% VAT), Crimson (`#DC2626` Overdue 90+ / Risk Alerts).  
> **Global Header Strip (All 11 Pages):** `[Data Quality Status Strip]` (M49) + Date/Year Slicer + Market Type Slicer + Reset Bookmarks.

| Page # | Page Title | Core Visuals & Key Measures | Data Boundary / Caveat |
| :-: | :--- | :--- | :--- |
| **1** | **Executive Summary** | 6 KPI cards (`Net Sales`, `Output VAT`, `Total Procurement`, `Verified OpEx`, `Physical Stock`, `Open POs` kept separate!), Monthly Stream Trend, 3 Management Highlights | `Sales − Purchases ≠ Net Profit`; `2026-09*` partial |
| **2** | **Revenue & Profitability** | Tax-Exclusive vs. Tax-Inclusive switcher, `MoM %` & `YoY %` (excl. partial), `Gross Spread Indicator (AED/MT)` partial view | **No GAAP net profit** — COGS/rent/depreciation incomplete |
| **3** | **Product & Steel Grade Mix** | Revenue & MT by `product_category` / `steel_grade`, ASP (`AED/MT`) vs. Avg Cost (`AED/MT`) scatter | Summary lines lacking SKU/MT mapped to `Unspecified` |
| **4** | **Customer & Concentration Risk** | Top 10 Customers Pareto, `Top 5 Concentration %` gauge vs. `dw_config_rules[concentration_warn_pct]`, Repeat vs. One-Time split | Unmerged customer policy preserved pending confirmation |
| **5** | **Supplier & Procurement** | Local `AED` vs. Mill Import `USD` split, Top 10 Suppliers, Purchase CN adjustments, Import FX peg check (`3.6725`) | Always show original `USD` beside pegged `AED` |
| **6** | **Inventory & Stock Aging** | **Side-by-side cards:** `Physical Stock (IN STOCK JAN-26)` vs. `Open Purchase Orders (OPEN_ORDER)` — never combined silently! | Static Jan-26 source snapshot; no continuous yard balance |
| **7** | **AR/AP & Cash Flow** | Aging buckets (`NOT_YET_DUE`, `0–30`, `31–60`, `61–90`, `90+`), `AR Collection Rate %`, PDC vs. Posted vs. True Open, Import USD Wires | **2025 domestic AR/AP only**; not full cash flow statement |
| **8** | **VAT & Financial Compliance** | 5% UAE Output VAT vs. 0% Zero-Rated KSA Exports, `Sales CN` VAT reversal, `Uninvoiced DN` VAT cutoff exposure, `Effective Blended VAT %` | `Uninvoiced DNs` await formal Tax Invoice issuance |
| **9** | **Regional / Branch Performance** | UAE Emirate breakdown (`uae_emirate`) + `destination_country` (`UAE` vs. `Saudi Arabia`), Export-halt timeline | **No multi-branch ledger exists** — geography reflects customer/origin only |
| **10** | **Drill-Through Transaction Detail** | Right-click drill-through from Pages 2–8 showing `document_no`, `sales_stream`, `date_sk`, `qty_mt`, `net_amount_aed`, `vat_amount_aed`, `gross_amount_aed` | **Omit in public Option B builds** to prevent re-identification |
| **11** | **Data Quality & Reconciliation Tie-Outs** | Live `vw_etl_dq_status_strip`, **28-check `R01`–`R28` matrix**, `Quarantined Rows` by sheet/rule, `Unknown SK -1 Sales Rows` (M45), `Pass-Through & CapEx Excluded` (M43–M44) | Displays exact `etl_quarantine_rows` counts without exposing raw PII |
