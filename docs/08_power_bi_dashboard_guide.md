# Phase 7: Power BI Star-Schema Architecture & 6-Page Dashboard Build Guide (Deliverable 8)

**Star-Schema CSV Data Mart (`7` tables):** `dashboard/powerbi_model/*.csv` (built by [07_build_powerbi_star_schema.py](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/scripts/07_build_powerbi_star_schema.py))  
**Power Query M Import Script:** [power_query_m_loader.pq](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/power_query_m_loader.pq)  
**Production DAX Measures Library (`30` measures):** [dax_measures.dax](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/dax_measures.dax)  
**Custom Corporate JSON Theme:** [steel_executive_theme.json](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/steel_executive_theme.json)  
**Interactive Browser Preview (macOS / Offline):** [interactive_powerbi_preview.html](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/interactive_powerbi_preview.html)

---

## 1. Why We Built a Dedicated 7-Table Star Schema for Power BI

In Phase 4, we normalized the source workbook into **18 Third Normal Form (3NF)** MySQL tables to guarantee transactional integrity. However, connecting Power BI visuals directly to 18 snowflake tables creates chained relationships, ambiguous filter paths, and complex cross-table DAX.

Following Microsoft's **VertiPaq Star-Schema Best Practices**, [07_build_powerbi_star_schema.py](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/scripts/07_build_powerbi_star_schema.py) consolidates the 18 OLTP tables into **3 shared conformed dimensions** and **4 unified business-process fact tables**:

```mermaid
erDiagram
    dim_calendar ||--o{ fact_sales_unified : "date -> txn_date (1:*)"
    dim_calendar ||--o{ fact_procurement_unified : "date -> txn_date (1:*)"
    dim_calendar ||--o{ fact_expenses_unified : "date -> txn_date (1:*)"
    dim_calendar ||--o{ fact_payments_and_balances : "date -> txn_date (1:*)"

    dim_counterparty ||--o{ fact_sales_unified : "party_id -> party_id (1:*)"
    dim_counterparty ||--o{ fact_procurement_unified : "party_id -> party_id (1:*)"
    dim_counterparty ||--o{ fact_expenses_unified : "party_id -> party_id (1:*)"
    dim_counterparty ||--o{ fact_payments_and_balances : "party_id -> party_id (1:*)"

    dim_product_category ||--o{ fact_sales_unified : "product_category (1:*)"
    dim_product_category ||--o{ fact_procurement_unified : "product_category (1:*)"
```

### Model Relationship Matrix (All `1:*` Single-Direction, Active)

| # | Dimension (`1` Side) | Fact (`*` Side) | Join Column | Cross-Filter Direction |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `dim_calendar` | `fact_sales_unified` | `date` -> `txn_date` | Single (`Dim -> Fact`) |
| 2 | `dim_calendar` | `fact_procurement_unified` | `date` -> `txn_date` | Single (`Dim -> Fact`) |
| 3 | `dim_calendar` | `fact_expenses_unified` | `date` -> `txn_date` | Single (`Dim -> Fact`) |
| 4 | `dim_calendar` | `fact_payments_and_balances` | `date` -> `txn_date` | Single (`Dim -> Fact`) |
| 5 | `dim_counterparty` | `fact_sales_unified` | `party_id` -> `party_id` | Single (`Dim -> Fact`) |
| 6 | `dim_counterparty` | `fact_procurement_unified` | `party_id` -> `party_id` | Single (`Dim -> Fact`) |
| 7 | `dim_counterparty` | `fact_expenses_unified` | `party_id` -> `party_id` | Single (`Dim -> Fact`) |
| 8 | `dim_counterparty` | `fact_payments_and_balances` | `party_id` -> `party_id` | Single (`Dim -> Fact`) |
| 9 | `dim_product_category` | `fact_sales_unified` | `product_category` | Single (`Dim -> Fact`) |
| 10 | `dim_product_category` | `fact_procurement_unified` | `product_category` | Single (`Dim -> Fact`) |

---

## 2. Quick Assembly Steps in Power BI Desktop

1. **Import Theme:** In Power BI Desktop, go to **View -> Themes -> Browse for themes** and select [steel_executive_theme.json](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/steel_executive_theme.json).
2. **Load Star-Schema Tables:** Open **Transform Data (Power Query)**, create text parameter `pModelFolder` pointing to `dashboard/powerbi_model`, and paste the helper function + 7 table queries from [power_query_m_loader.pq](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/power_query_m_loader.pq). Click **Close & Apply**.
3. **Configure Date Table & Month Sorting:**
   - Right-click `dim_calendar` -> **Mark as date table** -> select `date`.
   - Select `dim_calendar[year_month]` -> **Column tools -> Sort by column** -> select `year_month_sort`.
4. **Verify Relationships:** In **Model View**, connect the 10 `1:*` single-direction relationships listed above and hide foreign-key columns (`txn_date`, `party_id`, `product_category`) on the 4 fact tables so report authors always slice from the shared dimensions.
5. **Create `_Measures` Table:** Click **Enter Data** -> create an empty table named `_Measures`, then paste the measures from [dax_measures.dax](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/dax_measures.dax) (organized into Display Folders: `1. Sales`, `2. Procurement`, `3. Expenses`, `4. Payments`).

---

## 3. Page-by-Page Visual Specification (Pages 1–6)

### Page 1: Executive Overview
- **Top KPI Cards (`6` Cards):**
  1. `[Total Net Sales (AED)]` (`AED 23.26M`, subtitle `[Active Billing Document Count]` = `206 docs`)
  2. `[Total Steel Procurement (AED)]` (`AED 29.19M` = `AED 13.74M` UAE + `AED 15.45M` Import)
  3. `[Total Verified OpEx (AED)]` (`AED 895.6k`, subtitle `[OpEx % of Net Revenue]` = `3.85%`)
  4. `[Total Payments Received (2025 AR Posted AED)]` (`AED 1.36M`)
  5. `[Outstanding Receivables (2025 AR Unposted AED)]` (`AED 1.87M`, subtitle `True Open: AED 450.8k`)
  6. `[Outstanding Payables (Combined AED)]` (`AED 3.66M` = `AED 1.14M` 2025 AP + `AED 2.52M` Open Imports)
- **Visual 1A (Stacked Column + Line Combo):** X-Axis `dim_calendar[year_month]`; Columns `fact_sales_unified[transaction_type]` with `[Total Net Sales (AED)]`; Line `[YTD Net Sales (AED)]`.
- **Visual 1B (Clustered Bar):** Top 8 Customers (`dim_counterparty[party_id]`, `[Total Net Sales (AED)]`, conditional color on `is_dual_role_trader`).
- **Visual 1C (Clustered Bar):** Top 8 Steel Suppliers (`dim_counterparty[party_id]`, `[Total Steel Procurement (AED)]`).
- **Visual 1D (Donut / Bar):** Verified OpEx by `fact_expenses_unified[cost_pool]` & `expense_category`.
- **Footer Banner:** Explicit accounting note that `Sales − Purchases` is not Profit (`[Unsold & Open Import Inventory (AED)]` = `AED 11.60M`) and `2026-09` covers 15 days.

### Page 2: Sales Analysis
- **KPI Strip:** `[Domestic Tax Invoice Sales (AED)]` (`AED 13.68M`), `[Uninvoiced Delivery Note Sales (AED)]` (`AED 2.92M`), `[Domestic Sales Returns CN (AED)]` (`-AED 160.8k`), `[Export Sales Revenue (AED)]` (`AED 6.81M`), `[Realized Avg Price per MT (AED)]` (`AED 2,135/MT` blended itemized).
- **Visual 2A (Line & Clustered Column):** Monthly Sales (`[Total Net Sales (AED)]` bars + `[MoM Revenue Growth %]` secondary line + `[MoM Growth Status Banner]` dynamic subtitle).
- **Visual 2B (Clustered Bar + Tooltip):** Sales by Product (`dim_product_category[product_category]`, `[Total Net Sales (AED)]`, tooltip showing `[Known Sold Steel Tonnage (MT)]` and `[Realized Avg Price per MT (AED)]`).
- **Visual 2C (Combo Pareto Chart):** X-Axis `dim_counterparty[party_id]` (filtered `is_customer = 1`); Column `[Total Net Sales (AED)]`; Line `[Customer Cumulative Pareto %]` with `80%` constant reference line.
- **Visual 2D (Matrix Table):** Top-performing customers ranked with `Region`, `dual_role_label`, `Active Billing Document Count`, `[Net Domestic Revenue (AED)]`, `[Export Sales Revenue (AED)]`, and `[Customer Cumulative Pareto %]`.

### Page 3: Purchase & Supplier Analysis
- **KPI Strip:** `[Total Steel Procurement (AED)]` (`AED 29.19M`), `[Net Domestic Purchases (AED)]` (`AED 13.74M`), `[Import CIF Value (AED Peg)]` (`AED 15.45M`), `[Supplier Credit Note Returns (AED)]` (`-AED 94.8k`), `[Procured Known Tonnage (MT)]` (`9,402.4 MT`).
- **Visual 3A (Stacked Column):** Monthly Purchase Trends (`dim_calendar[year_month]`, Legend `procurement_channel`, Value `[Total Steel Procurement (AED)]`).
- **Visual 3B (Horizontal Bar):** Purchases by Supplier (`dim_counterparty[party_id]`, `[Total Steel Procurement (AED)]`, Legend `procurement_channel`).
- **Visual 3C (Horizontal Bar / Treemap):** Purchase Categories (`dim_product_category[product_category]`, `[Total Steel Procurement (AED)]`).
- **Visual 3D (Supplier Performance Scorecard Table):** `party_id`, `procurement_channel`, `origin_region`, `dual_role_label`, bill/shipment count, `[Procured Known Tonnage (MT)]`, `[Supplier Credit Note Returns (AED)]`, and `[Total Steel Procurement (AED)]`.

### Page 4: Expense Analysis (Option A Privacy-Compliant Payroll)
- **KPI Strip:** `[Total Verified OpEx (AED)]` (`AED 895.6k`), `[Aggregated Payroll Expense (AED)]` (`AED 360.0k`), `[Direct Logistics & Clearing OpEx (AED)]` (`AED 341.4k`), `[Sales Commissions Expense (AED)]` (`AED 155.8k`), `[Memo Excluded Cargo Customs Base (AED)]` (`AED 2.09M` excluded).
- **Visual 4A (Horizontal Bar):** Expense Categories (`fact_expenses_unified[expense_category]`, `[Total Verified OpEx (AED)]`).
- **Visual 4B (Stacked Column):** Monthly Expenses (`dim_calendar[year_month]`, Legend `cost_pool`, Value `[Total Verified OpEx (AED)]`).
- **Visual 4C (Area / Line Trend — Authorized Aggregated Payroll & Commission Trend):** X-Axis `dim_calendar[year_month]`, Lines `[Aggregated Payroll Expense (AED)]` and `[Sales Commissions Expense (AED)]`. *(Strictly displays company-wide `PAYROLL_POOL` total with zero individual employee breakdown.)*
- **Visual 4D (Waterfall / Decomposition Bar):** Raw Billed (`AED 3.12M`) minus `[Memo Excluded Cargo Customs Base (AED)]` (`-AED 2.09M`) minus `[Memo Excluded Vehicle CapEx (AED)]` (`-AED 133.5k`) = `[Total Verified OpEx (AED)]` (`AED 895.6k`).

### Page 5: Import & Export Analysis
- **KPI Strip:** `[Import CIF Value (USD)]` (`\$4.21M`), `[Import CIF Value (AED Peg)]` (`AED 15.45M`), `[Export Sales Revenue (AED)]` (`AED 6.81M`), `[Unsold & Open Import Inventory (AED)]` (`AED 11.60M` / `75.1%`).
- **Visual 5A (Clustered Column):** Monthly Cross-Border Trends (`dim_calendar[year_month]`, `[Import CIF Value (AED Peg)]` vs. `[Export Sales Revenue (AED)]`).
- **Visual 5B (Stacked Bar — Origin & Stock Disposition):** `fact_procurement_unified[origin_country]` (`China`, `India`) × `stock_disposition` (`IN STOCK JAN-26`, `OPEN_ORDER`, `SOLD`, `RECEIVED_UNSPECIFIED`).
- **Visual 5C (Horizontal Bar — Export Destination & Customer):** Riyadh (`Saudi Arabia`) buyers (`PARTY_064`, `PARTY_061`, `PARTY_063`, `PARTY_062`, `PARTY_060`, `PARTY_059`) by `[Export Sales Revenue (AED)]` and `[Known Sold Steel Tonnage (MT)]`.

### Page 6: Payment Analysis
- **KPI Strip:** `[Total Payments Received (2025 AR Posted AED)]` (`AED 1.36M`), `[Total Verified Payments Made (AED)]` (`AED 16.19M`), `[True Open Unpaid 2025 AR (Net Customer Exposure AED)]` (`AED 450.8k`), `[AR Posting Backlog (STATUS=1 Unposted AED)]` (`AED 949.4k`), `[Outstanding Payables (Combined AED)]` (`AED 3.66M`).
- **Visual 6A (Clustered Bar):** Payments Received & Payments Made by `fact_payments_and_balances[payment_method]` and `subledger`.
- **Visual 6B (Stacked Column):** Monthly Settlement Timeline (`dim_calendar[year_month]`, `[Total Payments Received (2025 AR Posted AED)]` vs. `[Total Verified Payments Made (AED)]`).
- **Visual 6C (Stacked Bar — 2025 AR Customer Exposure):** `dim_counterparty[party_id]` broken down into `[AR Posting Backlog (STATUS=1 Unposted AED)]`, `[AR PDC Cheques in Hand (AED)]`, and `[True Open Unpaid 2025 AR (Net Customer Exposure AED)]` (showing `PARTY_014` netted to `AED 0`).
- **Visual 6D (Stacked Bar — Supplier Payables Exposure):** `dim_counterparty[party_id]` × `subledger` (`PARTY_001` `AED 1.11M` 2025 AP and `PARTY_070` `AED 2.52M` open import contracts).

---

## 4. Synced Slicer Design Across All 6 Pages

| Slicer Field | Source Table.Column | Synced Pages | Why Supported Only on Specific Pages |
| :--- | :--- | :---: | :--- |
| **Date / Year-Month** | `dim_calendar[year]`, `dim_calendar[year_month]` | **Pages 1–6** | Conformed across all 4 fact tables (`txn_date`) |
| **Counterparty** | `dim_counterparty[party_id]`, `dual_role_label` | **Pages 1–6** | Filters Customers (Pages 2, 5, 6), Suppliers (Pages 3, 5, 6), and Vendors/Payees (Pages 4, 6) |
| **Product Category** | `dim_product_category[product_category]` | **Pages 1, 2, 3, 5** | Hidden on Pages 4 & 6 because SG&A Expenses and AR/AP lump-sum payments are not tracked at steel product level |
| **Sales Transaction Type** | `fact_sales_unified[transaction_type]` | **Pages 1, 2, 5** | Isolates `Tax Invoice`, `Uninvoiced Delivery Note`, `Credit Note`, or `KSA Export` |
| **Procurement Channel** | `fact_procurement_unified[procurement_channel]` | **Pages 1, 3, 5** | Toggles `Domestic Stockist (UAE)` vs. `Overseas Direct Import` |
| **Settlement Sub-Ledger** | `fact_payments_and_balances[subledger]` | **Page 6** | Toggles `2025 Domestic AR`, `2025 AP`, `Import Mill USD Wires`, and `Operating Expenses` |


---

## 5. Phase 7 Enhancement: 5 Advanced BI Pages (Pages 7–11) & MoM/YoY Upgrades

To elevate the dashboard from a 6-page core reporting pack into an **11-page executive analytics suite**, the following enhancements were added to [interactive_powerbi_preview.html](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/interactive_powerbi_preview.html), [dax_measures.dax](file:///Users/aditya/End-to-End%20Steel%20Company%20Business%20&%20Financial%20Performance%20Analytics/dashboard/dax_measures.dax) (`46` total measures), and `dashboard/powerbi_model/*.csv`:

### Cross-Cutting Upgrades (Pages 1–11)
- **From–To Month Date-Range Slicers:** Upgraded single-month selection to full `From Month` / `To Month` range filtering alongside `Year`, `Product Category`, `Counterparty`, and `Channel / Stream`.
- **Safe MoM & Matched-Window YoY Growth Strips (Pages 2–5):** Added latest full-month MoM Growth %, explicit **Partial Sep-2026 (15-day) Warning Cards**, and equivalent full-month YoY comparisons (`May–Aug 2026 vs. May–Aug 2025` for Sales `+670.8%`, Procurement `+307.1%`, Imports; `Apr–Aug` for Verified OpEx `+717.0%`; `Jun–Aug` for KSA Exports `-100.0%`).
- **Custom Floating Hover Tooltips & Searchable Transaction Drill-Down Tables:** Added interactive tooltips across all SVG bars/lines and searchable transaction tables on Pages 2, 3, 4, 7, 8, and 10.

### New Pages Specification (Pages 7–11)
- **Page 7 — Inventory & Order Analysis:** Tracks verified **Imported Material Still in Stock (`IN STOCK JAN-26`: `AED 6.84M` / `3,214.4 MT` across 4 steel categories)**, **Open Mill Orders (`2` contracts / `AED 4.76M` / `2,210.1 MT`)** vs. **Completed Mill Shipments (`6` lots / `AED 3.85M`)**, Domestic Billing Pipeline (`106` Tax Inv vs. `37` Open Uninvoiced DNs vs. `15` Voided), Procurement-vs-Sales Alignment over time, and Import Lot Holding Age (`received_date`). Displays explicit **Missing-Data Disclosures** for unavailable Total Company Physical Stock and Perpetual SKU Turnover.
- **Page 8 — Receivables & Payables (Due-Date Aging):** Implements standard **`0–30`, `31–60`, `61–90`, and `Above 90 Days`** aging buckets with an interactive **As-Of Date Toggle** (`2026-09-15 Cutoff`, `2026-03-31 Q1-26 Close`, `2025-12-31 YE-25`), automatically netting `PARTY_014` to `AED 0`, separating `STATUS=1` posting backlog (`AED 949.4k`) from true open overdue AR (`AED 450.8k`), and clearly labeling Open Jun-2026 Import Mill contracts (`\$685.7k`) as aged by mill invoice date (no contractual due date recorded).
- **Page 9 — Customer & Supplier Concentration:** Displays **Top 10 Customers & Top 10 Suppliers** with `%` share, **Top 5 Concentration %** (`53.9%` Customers / `75.8%` Suppliers) with automatic **Concentration Risk Warning Banners**, Gini & HHI, **Monthly Sales Trends (Top 5 Customers Multi-Line Chart)**, and **Declining vs. Dormant Customers (`2026 vs. 2025`)**.
- **Page 10 — Cash Flow Analysis (Recorded Payment Movements Only):** Summarizes Recorded Customer Inflows (`AED 1.36M`), Recorded Supplier Outflows (`AED 15.64M`), Other Recorded Cash Expenses (`AED 552.7k`), Net Recorded Cash Movement (`-AED 14.83M`), Monthly Inflow vs. Outflow bars, Payment Method breakdown, and a prominent banner distinguishing **Recorded Payment Activity** from a complete accounting Cash Flow Statement.
- **Page 11 — Business Insights & Recommendations:** Dynamically renders **8 data-backed insight cards** in the 4-part executive format (*What Happened / Supporting Figure / Why It Matters / Recommended Action*) plus an **Unavailable KPIs & Missing Data Transparency Matrix**.
