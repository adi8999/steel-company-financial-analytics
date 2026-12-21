# Data Analyst Portfolio Summary, Resume Bullets & Interview Guide

**Project:** End-to-End Steel Company Business & Financial Performance Analytics  
**Live 11-Page BI Dashboard:** https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html  
**GitHub Repository:** https://github.com/adi8999/steel-company-financial-analytics  
**Confidentiality Standard:** Direct Identifiers Removed — Privacy Checks Completed (`PARTY_xxx`, `SAL_INV_xxx`, `SAL_DN_xxx`, `EXP_INV_xxx`, `IMP_CNT_xx`, `MILL_INV_xx`, `PUR_BILL_xxx`, `SRV_BILL_xxx`, `EXP_VCH_xxx`, `CHQ_xxx`, `TAX_ID_xx`, `PAYROLL_POOL`) — `0` direct-identifier matches across `116+` public files. *(Automated pattern checks cannot guarantee complete protection against indirect re-identification; public presentation of real financial figures assumes explicit company authorization.)*

---

## 1. Business Problem Statement & Project Objectives

### Problem Statement
A UAE B2B steel trading and coil-processing company tracked 19 months of multi-currency business operations (`Mar 2025 – Sep 15, 2026`) across a fragmented, manually maintained 10-worksheet Excel workbook (`2-ALL REPORT.xlsx`). Because raw spreadsheet formulas double-counted subtotals, mixed capital expenditures and customs cargo valuations into operating expenses, split identical customers across spelling variants, and left 2025 payment postings incomplete, management lacked trustworthy visibility into true sales revenue, procurement spend, inventory exposure, customer/supplier concentration, and working capital risk.

### Core Objectives
1. **Audit & Clean Raw Financial Data:** Detect formula bugs, duplicates, missing fields, and misclassified accounting entries without altering the read-only source workbook.
2. **Design a Normalized Relational Database:** Transform 10 flat Excel tabs into an 18-table Third Normal Form (3NF) MySQL 8.0+ database with 28 foreign keys and automated header-to-line financial conservation checks.
3. **Deliver Actionable Business Intelligence:** Calculate strictly verified KPIs across Sales, Procurement, Operating Expenses, Import/Export, Inventory Snapshot, AR/AP Due-Date Aging, Counterparty Concentration, and Recorded Cash Movement — enforcing strict accrual-accounting discipline (never fabricating profit where closing inventory or overhead ledgers are absent).
4. **Build an Executive Portfolio Suite:** Ship an interactive 11-page BI dashboard, executed Jupyter notebooks, automated 4-layer reconciliation proof (`21/21 PASS`), and direct-identifier privacy governance.

---

## 2. Ready-to-Paste Data Analyst Resume Bullets

Choose 3–4 bullets tailored to the role you are applying for:

- **End-to-End Financial & Operational Analytics (Python, SQL, Power BI):** Built a complete BI analytics pipeline on 19 months of real UAE steel-trading operations (`AED 23.26M` net revenue, `AED 29.19M` procurement across UAE stockists & overseas steel mills), transforming a 10-sheet Excel workbook into an 18-table 3NF MySQL schema, 7-table Power BI Star Schema (`46` DAX measures), and live 11-page interactive executive dashboard.
- **Forensic Data Cleaning & Accounting Controls (Python/Pandas):** Engineered a reproducible 23-rule cleaning & Option-A anonymization pipeline that caught an `AED 6.81M` Excel subtotal double-count in Export sales, rescued `AED 169.7k` in unposted supplier cheque payments, and reclassified `AED 2.09M` pass-through customs cargo valuations and `AED 133.5k` vehicle CapEx out of operating expenses (`3.48×` cost overstatement prevented).
- **Relational SQL & Working Capital Optimization (MySQL 8.0+):** Authored `22` analytical & validation SQL queries (CTEs, window functions, `LAG()`, `DENSE_RANK()`, invoice-level AR/AP due-date aging), uncovering a `50.8%` (`AED 949.4k`) unposted AR clerical backlog, an `AED 2.92M` uninvoiced Delivery Note backlog, and an `AED 10.72M` (`54.4%`) bilateral contra-netting float reduction across 8 dual-role trading partners.
- **Data Governance & 4-Layer Reconciliation:** Built an automated 21-check cross-layer audit reconciling Raw Excel, Cleaned Python CSVs, Relational SQL DB, and Live Dashboard JSON to `AED 0.00` drift across core KPIs, paired with an automated 135-pattern direct-identifier privacy scanner (`0` matches across `116+` public artifacts).

---

## 3. LinkedIn / Portfolio Showcase Post Template

> **Just published my end-to-end Data Analytics & BI portfolio project: Steel Company Business & Financial Performance Analytics**
>
> Real-world company spreadsheets are rarely clean. Working with 19 months of real multi-currency operational data (fully anonymized for confidentiality), I built an end-to-end analytics pipeline using **Python (Pandas, NumPy, Matplotlib, Seaborn)**, **MySQL 8.0+**, and an **11-page interactive Power BI-style dashboard**.
>
> **3 real data-cleaning catches that changed the entire executive story:**
> 1. **AED 6.81M Sales Overstatement Caught:** A raw Excel `=SUM()` included embedded month-end subtotals, doubling KSA Export sales from `AED 6.81M` to `AED 13.63M`.
> 2. **3.48× Operating Expense Overstatement Prevented:** `AED 2.09M` of pass-through customs cargo valuation and an `AED 133.5k` pickup truck purchase were mixed into service expenses — reclassifying them revealed true OpEx is only **`3.85%` of Net Sales (`AED 895.6k`)**.
> 3. **AED 10.72M Working Capital Opportunity:** Merging 18 counterparty spelling variants uncovered 8 dual-role UAE steel traders generating `39.6%` of sales and `76.4%` of local purchases — enabling a **`54.4%` bilateral cheque-float reduction** via monthly contra-netting.
>
> Just as important: **I refused to compute fake Net Profit.** Because closing stock counts, warehouse rent, depreciation, and bank charges are absent from the workbook, treating `Sales − Purchases` as profit would mislead leadership. Instead, I isolated **`32` exact-tonnage back-to-back matched physical lots** showing **`+7.40%` gross spread** (`+13.79%` on value-added HR Coil & Slit).
>
> Explore the live 11-page interactive dashboard & full repo here:
> - Live Dashboard: https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html
> - GitHub Repo: https://github.com/adi8999/steel-company-financial-analytics
>
> `#DataAnalytics` `#SQL` `#Python` `#PowerBI` `#BusinessIntelligence` `#FinancialAnalytics` `#PortfolioProject`

---

## 4. Top 5 Interview Talking Points (How to Defend Your Project)

1. **"Why didn't you calculate Gross Profit or Net Profit?"**
   - *Answer:* Subtracting `AED 23.26M` sales minus `AED 29.19M` purchases gives `−AED 5.94M`, which is **not a loss** — `AED 6.84M` (`3,214.4 MT`, `9` lots) of received imported mill steel remained tagged `IN STOCK JAN-26` and a separate `AED 4.76M` (`2,210.1 MT`, `2` contracts) sat in unreceived `OPEN_ORDER` purchase orders (neither is COGS), while facility rent, depreciation, and certain bank/FX charges are outside the workbook. Instead, I measured true unit economics on `32` exact-tonnage matched lots (`+7.40%` spread; `+13.79%` on HR Coil & Slit).
2. **"What was the trickiest SQL or BI bug you caught during validation?"**
   - *Answer:* During Phase 3 & Phase 10 invoice-level AR/AP aging reconciliation, filtering raw tranche rows by `outstanding > 0` accidentally picked up Tranche 1 (`+AED 91,917.79`) of a fully paid two-tranche invoice (`SAL_INV_013`) while dropping its offsetting Tranche 2 (`−AED 91,917.79`), and picked up `PARTY_014`'s cross-invoice offset (`+AED 17,561.20`). Rolling up to customer-netted invoice level conserved both AR Aging (`AED 1,868,750.72`) and AP Aging (`AED 1,141,297.46`) to `AED 0.00` drift across Python, SQL, and the dashboard.
3. **"How did you protect company confidentiality while still publishing a realistic portfolio?"**
   - *Answer:* I implemented deterministic **Option A anonymization** — replacing every customer, supplier, cheque number, tax ID, deal tag, and raw invoice/contract prefix with synthetic tokens (`PARTY_xxx`, `SAL_INV_xxx`, `IMP_CNT_xx`), aggregating employee payroll into `PAYROLL_POOL`, gitignoring `data/raw/` and `data/internal/`, and running an automated `135`-pattern pre-commit leak scanner (`0` leaks across `114+` public files).
4. **"How do you compare 2025 vs. 2026 growth fairly when the data ends on Sep 15, 2026?"**
   - *Answer:* I never compare a 15-day partial month (`Sep 2026`) or an 8.5-month year (`2026 YTD`) blindly against full periods. Both SQL `[Q16]` and the dashboard's MoM/YoY engine compare **equivalent matched windows** (`May–Aug 2026` vs. `May–Aug 2025` for sales/procurement, and `Apr–Aug` for OpEx) and display explicit partial-month warnings for `Sep 2026`.
5. **"What would you verify next if hired by this company?"**
   - *Answer:* (a) Complete the 48-hour bank posting sprint to clear the `AED 949.4k` `STATUS=1` AR backlog; (b) convert all `37` Aug–Sep 2026 Delivery Notes (`AED 2.92M`) into UAE Tax Invoices to protect VAT compliance; (c) run a physical yard stock count against the `3,214.388 MT` `IN STOCK JAN-26` import tag; and (d) extend AR/AP ledgers into 2026 and execute native MySQL deployment.

---

## 5. Project Limitations & Future Improvement Roadmap

### Documented Limitations (Honest Scope Boundaries)
1. **No Complete P&L or Accounting Cash Flow Statement:** Opening/closing stock counts, weighted-average COGS, warehouse rent, equipment depreciation, interest/FX fees, and opening bank balances are not present in the source workbook.
2. **2026 AR/AP Sub-Ledgers & Export Receipts Absent:** `PAYMENT RECEIVABLE` and `PAYMENT PAYBLE` cover 2025 domestic invoices only; collection status for `AED 14.96M` in 2026 sales and `AED 6.81M` in KSA exports is unrecorded.
3. **Static Inventory Snapshot:** `IN STOCK JAN-26` (`9` import lots / `3,214.388 MT` / `AED 6.84M`) is a point-in-time text tag without subsequent local drawdowns or warehouse movement logs.
4. **Reduced Post-Jan 2026 Domestic Item Granularity:** `77.5%` of domestic sales lack product/tonnage breakdown after Jan 2026 (`General / Unspecified Steel`), limiting unit-price analytics to detailed invoices & exports.
5. **Native MySQL Live Server Auth Pending Locally:** All 18 tables, 28 FKs, and 22 SQL queries are verified 100% on the SQLite 3.53 mirror (`data/processed/steel_analytics.db`), while live local MySQL server execution awaits local `root@localhost` password configuration (`phase3_native_mysql_execution_report.md`).

### Recommended Future Improvements
1. **ERP / Cloud Accounting Migration:** Replace manual Excel tabs with an ERP or MySQL-backed billing app enforcing unique sequence locks (`SAL_DN_034` reuse prevention), mandatory `qty_mt` & `product_category`, and automated DN-to-Invoice conversion.
2. **Perpetual Inventory & Weighted-Average COGS Engine:** Link coil lot IDs (`heat_no` / `coil_id`) from `import_shipments` and `purchase_lines` through slitting work orders to `domestic_sales_lines` to unlock true gross-margin reporting by coil grade.
3. **Full 2026 Working Capital & Bank Reconciliation Integration:** Import monthly bank statements and 2026 AR/AP ledgers to upgrade Page 10 from *Recorded Cash Movement* to a complete indirect/direct Cash Flow Statement.
4. **Automated CI/CD Testing on Live MySQL 8.0 Container:** Add a GitHub Actions workflow spinning up a clean MySQL 8.0 service container to automatically run `sql/01` → `02` → `03` → `04` and `scripts/10_cross_layer_kpi_reconciliation.py` on every pull request.
