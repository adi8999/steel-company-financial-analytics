# End-to-End Steel Company Business & Financial Performance Analytics

[![Live Interactive 11-Page BI Dashboard](https://img.shields.io/badge/Live%20Interactive%20Dashboard-11--Page%20BI%20Suite-0284C7?style=for-the-badge&logo=powerbi&logoColor=white)](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) [![Python Cleaning & EDA Notebooks](https://img.shields.io/badge/Python%20Notebooks-Cleaning%20%2B%20EDA-0D9488?style=for-the-badge&logo=jupyter&logoColor=white)](notebooks/00_data_cleaning_and_preparation.ipynb) [![MySQL 8.0 Schema](https://img.shields.io/badge/MySQL%208.0-18%20Tables%20%C2%B7%2022%20Queries-4F46E5?style=for-the-badge&logo=mysql&logoColor=white)](sql/04_database_validation_and_advanced_bi_mysql.sql) [![4-Layer Reconciliation](https://img.shields.io/badge/4--Layer%20KPI%20Audit-21%2F21%20PASS-059669?style=for-the-badge)](docs/12_phase10_four_layer_kpi_reconciliation.md)

An end-to-end, portfolio-grade **Data Analytics & Business Intelligence** project analyzing 19 months of real multi-currency operational and financial data from a UAE B2B steel trading and coil-processing company (`Mar 2025 – Sep 15, 2026`). Built from raw messy spreadsheets through forensic data cleaning, **Option A full document & counterparty anonymization**, 3NF MySQL relational modeling, 22 analytical & validation SQL queries, executed Python Cleaning & EDA notebooks, an **11-page interactive Power BI Star-Schema dashboard suite (`46` DAX measures)**, and an automated **21-check 4-layer KPI reconciliation audit** — with **strict confidentiality protection** and **accrual-accounting discipline**.

> **Live Interactive Dashboard (Deep-Link Enabled):** [Launch the 11-Page Interactive BI Dashboard](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) *(Pages 1–11: Executive Overview, Sales, Purchases, Expenses, Import/Export, Payments, Inventory & Orders, AR/AP Due-Date Aging, Counterparty Concentration, Recorded Cash Flow & Business Insights — with live From–To date slicers, floating tooltips, searchable drill-downs & `?page=1..11` deep links)*.

---

## Executive Snapshot (`May 2025 – Sep 15, 2026`)

| Metric | Verified Value | Scope & Accounting Note |
| :--- | ---: | :--- |
| **Total Net Sales Revenue** | **AED 23,255,615.52** | `106` Domestic Tax Invoices (`13.68M`) + `37` Aug–Sep Delivery Notes (`2.92M`) − `3` Sales CNs (`-160.8k`) + `63` KSA Exports (`6.81M`), excl. 5% UAE VAT |
| **Total Steel Procurement** | **AED 29,191,114.76** | `AED 13.74M` Net UAE Stockists (`102` bills − `5` CN lines) + `USD 4,206,659.69` (`AED 15.45M` @ `3.6725` peg) Overseas Mill Imports (`7,539.5 MT`) |
| **Verified Operating Expenses** | **AED 895,603.27** | **`3.85%` of Net Revenue** (`AED 360k` Aggregated Payroll + `AED 341.4k` Direct Logistics/Slitting/Clearing + `AED 155.8k` Commissions + `AED 38.4k` Admin/PRO). Excludes `AED 2.09M` pass-through customs cargo valuation base & `AED 133.5k` pickup truck CapEx |
| **Physical Inventory (Jan-26 Snapshot)** | **AED 6,841,881.46 (`3,214.4 MT`)** | `9` received Chinese import lots tagged `IN STOCK JAN-26` (available source-data snapshot only; post-Jan physical drawdowns unrecorded) |
| **Open Mill Purchase Orders** | **AED 4,759,749.02 (`2,210.1 MT`)** | `2` unreceived Jun-2026 HR Coil contracts (`OPEN_ORDER`); reported strictly separately from physical inventory |
| **2025 AR / AP Invoice-Level Aging** | **AR `1.87M` · AP `1.14M`** | Exact penny-conserved invoice-level aging (`AR = AED 1,868,750.72` with `50.8%` `STATUS=1` posting backlog & `AED 450.8k` true open; `AP = AED 1,141,297.46`, `97.3%` in `PARTY_001`) |
| **Matched Physical Trading Margin** | **+7.40% (`+AED 180/MT`)** | Verified across `32` exact-tonnage back-to-back lots (`569.18 MT`); **HR Coil & Slit earns `+13.79%` (`+AED 340/MT`)** vs. `1.42%–3.67%` on commodity sheet/GI turns |
| **Customer & Supplier Concentration** | **Top 5 = 53.9% / 75.8%** | `49` active net-positive buyers (`Gini = 0.708`); **8 Dual-Role Traders** drive `39.64%` (`AED 9.22M`) of sales & `76.43%` (`AED 10.50M`) of net domestic purchases → **`AED 10.72M` (`54.4%`)** bilateral contra-netting float reduction |

> **Accounting Integrity Guardrail:** `Total Sales − Total Purchases` (`−AED 5.94M`) is **never** reported as Gross or Net Profit. Received imported stock tagged `IN STOCK JAN-26` (`AED 6.84M` / `3,214.4 MT`, `9` lots) and unreceived `OPEN_ORDER` mill purchase orders (`AED 4.76M` / `2,210.1 MT`, `2` orders) are tracked separately (analytical reference *Physical Stock + Open Orders* = `AED 11.60M` / `5,424.4 MT` — not live on-hand stock), and facility rent, depreciation, certain bank/FX charges, and closing physical yard stock are outside the source workbook.

---

## Live 11-Page Interactive BI Dashboard Previews (100% Anonymized)

### Page 1 — Executive Overview & Matched-Window YoY Growth
![Dashboard Page 1 - Executive Overview](reports/figures/dashboard_01_executive_overview.png)

### Page 7 — Inventory & Open Purchase Order Analysis
![Dashboard Page 7 - Inventory and Orders](reports/figures/dashboard_07_inventory_and_orders.png)

### Page 8 — Accounts Receivable & Payable Due-Date Aging (Invoice-Level Reconciled)
![Dashboard Page 8 - Receivables and Payables Aging](reports/figures/dashboard_08_receivables_and_payables_aging.png)

### Page 11 — Automated Business Insights & Management Recommendations
![Dashboard Page 11 - Business Insights](reports/figures/dashboard_11_business_insights.png)

---

## Project Architecture & 4-Layer Verification Pipeline

```mermaid
flowchart LR
    RAW["Layer 1: Raw Excel Workbook<br/>(Read-Only, Gitignored)<br/>10 Sheets · 136 Cols · SHA-256"] --> CLEAN["Layer 2: Python Cleaning & Option A<br/>23 Audit Rules · 14 Clean CSVs<br/>Cleaning Notebook (00_*.ipynb)"]
    CLEAN --> SQL["Layer 3: Relational SQL DB<br/>MySQL 8.0+ 3NF (18 Tables · 28 FKs)<br/>22 Analytical & Validation Queries"]
    SQL --> EDA["Python EDA Notebook<br/>(01_*.ipynb · 8 High-DPI Charts)"]
    SQL --> BI["Layer 4: 11-Page BI Suite<br/>7-Table Star Schema · 46 DAX<br/>Live HTML Dashboard + Power BI"]
    RAW -.-> AUDIT["Master Phase 10<br/>4-Layer Cross-Validation<br/>(21 / 21 Checks PASS)"]
    CLEAN -.-> AUDIT
    SQL -.-> AUDIT
    BI -.-> AUDIT
```

---

## Complete Project Documentation & Deliverables Index (All 15 Portfolio Items)

| # | Deliverable / Portfolio Area | Repository Path | Highlights |
| :-: | :--- | :--- | :--- |
| **1** | **Workbook Inspection & Capability Audit** | [01_workbook_inspection_report.md](docs/01_workbook_inspection_report.md) · [10_master_phase1_capability_and_missing_columns.md](docs/10_master_phase1_capability_and_missing_columns.md) | Forensic audit of all 10 tabs, formula bugs (`Export!K346` `+AED 6.81M` double-count, `CN PARTY!M22` `+91%` error), capability matrix & missing-columns spec |
| **2** | **Data Dictionary** | [02_data_dictionary.md](docs/02_data_dictionary.md) | Column-by-column catalog of all 136 populated columns across 10 worksheets, data types, missingness & verified join keys |
| **3** | **KPI Formula & Limitations Framework** | [03_business_understanding_and_kpi_framework.md](docs/03_business_understanding_and_kpi_framework.md) | Exact formulas, denominators, partial-month safeguards & accounting limitations for all supported vs. unsupported KPIs |
| **4** | **Data Cleaning Notebook & Report** | [00_data_cleaning_and_preparation.ipynb](notebooks/00_data_cleaning_and_preparation.ipynb) · [04_data_quality_and_cleaning_report.md](docs/04_data_quality_and_cleaning_report.md) | Executed Python Cleaning Notebook + 23-rule [cleaning_audit_log.csv](data/processed/cleaning_audit_log.csv) + [phase2_before_after_cleaning_comparison.csv](reports/eda_tables/phase2_before_after_cleaning_comparison.csv) |
| **5** | **Cleaned Datasets (CSV + Multi-Tab Excel)** | [data/processed/](data/processed/) · [cleaned_steel_analytics.xlsx](data/processed/cleaned_steel_analytics.xlsx) | 14 Option-A anonymized CSVs + formatted 15-tab workbook with `100%` verified cross-sheet referential integrity |
| **6** | **MySQL 8.0+ Database Schema & Seeds** | [01_schema_mysql.sql](sql/01_schema_mysql.sql) · [05_mysql_database_design.md](docs/05_mysql_database_design.md) | 18 normalized 3NF `InnoDB` tables (`1,595` rows), 28 Foreign Keys, `DECIMAL(14,2)` precision, `INSERT` seed + `LOAD DATA LOCAL INFILE` scripts |
| **7** | **SQL Analysis & Validation Suite (22 Queries)** | [03_analytical_queries_mysql.sql](sql/03_analytical_queries_mysql.sql) · [04_database_validation_and_advanced_bi_mysql.sql](sql/04_database_validation_and_advanced_bi_mysql.sql) | 14 core queries (`[Q01]`–`[Q12B]`) + 4 validation checks (`[V01]`–`[V04]`) + 4 extended BI queries (`[Q13]`–`[Q16]`); beginner guide in [11_sql_query_explanations_beginner_guide.md](docs/11_sql_query_explanations_beginner_guide.md) & execution note in [phase3_native_mysql_execution_report.md](phase3_native_mysql_execution_report.md) |
| **8** | **Python EDA Notebook & Charts** | [01_exploratory_data_analysis.ipynb](notebooks/01_exploratory_data_analysis.ipynb) · [07_python_eda_findings.md](docs/07_python_eda_findings.md) | Executed Jupyter Notebook (20 cells, 8 inline PNG visualizations, 6 HTML tables) + 8 high-DPI charts in `reports/figures/` |
| **9** | **11-Page Interactive BI Dashboard & Power BI Kit** | [Live 11-Page Dashboard](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) · [dashboard/](dashboard/) · [08_power_bi_dashboard_guide.md](docs/08_power_bi_dashboard_guide.md) | 7-table Star Schema (`dashboard/powerbi_model/`), Power Query M loader, `46` production DAX measures ([dax_measures.dax](dashboard/dax_measures.dax)), JSON theme & 11-page interactive browser app |
| **10** | **4-Layer KPI Cross-Validation Report** | [12_phase10_four_layer_kpi_reconciliation.md](docs/12_phase10_four_layer_kpi_reconciliation.md) · [phase10_four_layer_reconciliation.csv](reports/eda_tables/phase10_four_layer_reconciliation.csv) | Automated **21/21 PASS** proof reconciling Raw Excel, Python CSVs, Relational SQL DB & Live Dashboard JSON (`AED 0.00` drift across core KPIs) |
| **11** | **Business Insights & Recommendations** | [09_business_insights_and_recommendations.md](docs/09_business_insights_and_recommendations.md) | 8 data-backed strategic insights with exact calculations, bilateral contra-netting model & prioritized executive roadmap |
| **12** | **Resume, LinkedIn & Interview Guide** | [13_resume_and_portfolio_summary.md](docs/13_resume_and_portfolio_summary.md) | ATS-ready resume bullets, LinkedIn showcase post, top 5 interview defense Q&As, honest project limitations & future roadmap |

---

## Visual Highlights from Python EDA

### 1. Monthly Revenue Trajectory, KSA Export Halt & Billing Regime Shift
![Monthly Revenue Performance](reports/figures/fig02_monthly_yearly_revenue_and_regime_shift.png)

### 2. Operating Cost Structure & Forensic Reclassification (`3.48×` Overstatement Avoided)
![Sales vs Operating Expenses](reports/figures/fig03_sales_vs_operating_expenses_and_reclassification.png)

### 3. Customer & Supplier Concentration (`80/20` Pareto Curves & Dual-Role Overlap)
![Pareto Concentration](reports/figures/fig04_customer_and_supplier_pareto_concentration.png)

### 4. Physical Steel Unit Economics & 32 Matched Back-to-Back Trading Lots
![Matched Physical Spreads](reports/figures/fig06_back_to_back_trading_spreads_and_product_pricing.png)

---

## Key Business Insights & Recommendations (Summary)

1. **Uninvoiced Delivery Note Backlog (`AED 2.92M` Net / `AED 146.2k` Output VAT):** 100% of Aug–Sep 2026 domestic dispatches (`37` DNs) lacked formal UAE Tax Invoices, and manual ID `SAL_DN_034` was reused across two shipments (`AED 762.7k` combined). **Action:** Convert all 37 DNs to Tax Invoices immediately, enforce a 7-day DN-to-Invoice SLA, and lock unique numbering.
2. **Working Capital Posting Blind Spot (`50.8%` of Unpaid 2025 AR Already Marked Collected):** Of `AED 1,868,750.72` unposted 2025 AR, `AED 949.4k` is flagged `STATUS=1` without cash posted, `AED 468.5k` sits in PDC cheques (`PARTY_005`), and `PARTY_014` nets to `AED 0.00` across `SAL_INV_004–006`, leaving **`AED 450.8k`** truly open (`PARTY_008` & `PARTY_029`). **Action:** Run a 48-hour bank posting sprint and extend AR/AP tracking to 2026 sales (`AED 14.96M`) and KSA exports (`AED 6.81M`).
3. **Bilateral Contra-Netting Opportunity (`AED 10.72M` / `54.36%` Float Reduction):** Eight dual-role UAE traders generate `39.64%` of sales (`AED 9.22M`) and `76.43%` of net local purchases (`AED 10.50M`). **Action:** Execute monthly VAT-compliant bilateral contra-settlement statements starting with `PARTY_006` (`AED 7.75M` offsettable → `AED 497.9k` net residual) and `PARTY_001`.
4. **Value-Added Coil Slitting Outperforms Commodity Turns:** Across `32` exact-tonnage matched lots, slitted **HR Coil & Slit** delivered **`+13.79%` gross (`+AED 340/MT`, `~11.9%` after `~AED 47/MT` third-party slitting)** vs. **`1.42%–3.67%`** on plain sheet/GI resales. **Action:** Prioritize coil slitting mix and enforce a `5%` minimum margin floor.
5. **Physical Stock Snapshot vs. Open Mill Purchase Orders (`USD 685.7k` Open Mill Payables):** Received imported stock tagged `IN STOCK JAN-26` (`AED 6.84M` / `3,214.4 MT`, `9` lots) is tracked separately from unreceived `OPEN_ORDER` mill contracts (`AED 4.76M` / `2,210.1 MT`, `2` orders), with `USD 685.7k` (`AED 2.52M`) payable on `IMP_CNT_11` & `IMP_CNT_12` (`PARTY_070`). **Action:** Perform a physical lot-by-lot yard stock count to update the Jan-26 snapshot and align open PO delivery/wire schedules with expected collections.
6. **Data Granularity & Control Migration:** `77.5%` of domestic sales lack item/MT details after Jan 2026, while spreadsheet subtotals doubled `Export` totals and mixed `AED 2.09M` pass-through customs valuation into `Services`. **Action:** Migrate onto the 18-table MySQL schema with mandatory `qty_mt`, `product_category`, and separated GL clearing/CapEx/accrual fields.

---

## Privacy, Security & Data Governance (Option A Standard)

- **Original Data Protected:** `data/raw/`, `data/internal/`, and `reports/internal/` are strictly excluded via `.gitignore`; the raw Excel file is verified untouched via SHA-256 checksum (`27c3e0e441263d14...`).
- **Full Deterministic Anonymization (Option A):** Every corporate entity (`PARTY_001`–`PARTY_097`), cheque number (`CHQ_001`–`CHQ_054`), tax ID (`TAX_ID_01`–`TAX_ID_04`), deal tag, and source document/contract identifier (`SAL_INV_xxx`, `SAL_DN_xxx`, `EXP_INV_xxx`, `IMP_CNT_xx`, `MILL_INV_xx`, `PUR_BILL_xxx`, `SRV_BILL_xxx`, `EXP_VCH_xxx`) is deterministically tokenized. Employee payroll is aggregated under `PAYROLL_POOL` with zero individual salary disclosure.
- **Direct Identifiers Removed — Privacy Checks Completed:** [scripts/09_final_privacy_and_integrity_audit.py](scripts/09_final_privacy_and_integrity_audit.py) scans every public markdown file, CSV, SQL script, Jupyter Notebook, cleaned Excel tab, interactive HTML dashboard, and SQLite database table against `135` confidential & raw-prefix patterns (`data/internal/`), returning `0` matches. *Disclosure:* Automated pattern checks remove direct identifiers but **cannot guarantee complete protection against indirect re-identification** (for example, unique combinations of dates, tonnages, and prices); public display of actual financial values relies on company authorization, and sensitive values should be generalized or masked if public disclosure scope is uncertain.

---

## How to Reproduce & Explore

### 1. Explore the Live 11-Page Interactive BI Dashboard
- **Live Web App (GitHub Pages):** https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html
- **Deep-Link Any Page:** Append `?page=1` through `?page=11` (for example, `?page=8` jumps straight to Receivables & Payables Aging).
- **Offline Local Copy:** Open [dashboard/interactive_powerbi_preview.html](dashboard/interactive_powerbi_preview.html) directly in any desktop browser (zero internet or Power BI license required).

### 2. Build in Power BI Desktop (Windows)
1. Import [dashboard/steel_executive_theme.json](dashboard/steel_executive_theme.json) under **View → Themes**.
2. Load the 7 Star-Schema CSVs in `dashboard/powerbi_model/` using [dashboard/power_query_m_loader.pq](dashboard/power_query_m_loader.pq).
3. Paste the `46` production measures from [dashboard/dax_measures.dax](dashboard/dax_measures.dax) and follow the blueprint in [docs/08_power_bi_dashboard_guide.md](docs/08_power_bi_dashboard_guide.md).

### 3. Run the MySQL 8.0+ Database, Analytical Queries & Validation Suite
```bash
mysql -u root -p < sql/01_schema_mysql.sql
mysql -u root -p steel_company_analytics < sql/02_seed_cleaned_data_mysql.sql
mysql -u root -p steel_company_analytics < sql/03_analytical_queries_mysql.sql
mysql -u root -p steel_company_analytics < sql/04_database_validation_and_advanced_bi_mysql.sql

# Or run the automated native MySQL verifier (supply your local MySQL password via MYSQL_PWD):
MYSQL_PWD="<your_password>" .venv/bin/python scripts/05c_verify_native_mysql.py
```
*(Note: In this development environment, all 18 tables and 22 queries were verified 100% against the SQLite 3.53 mirror `data/processed/steel_analytics.db`; live local MySQL execution requires local `root@localhost` password configuration as documented in [phase3_native_mysql_execution_report.md](phase3_native_mysql_execution_report.md).)*

### 4. Re-Run the Python Analytics & Reconciliation Pipeline (On Public Cleaned Data)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 scripts/04_build_and_verify_sql_db.py
python3 scripts/05_run_and_verify_sql_analysis.py
python3 scripts/05b_run_phase3_sql_validation.py
python3 scripts/06_generate_eda_visuals_and_stats.py
python3 scripts/06b_build_executed_eda_notebook.py
python3 scripts/07_build_powerbi_star_schema.py
python3 scripts/07b_build_interactive_dashboard_preview.py
python3 scripts/08_verify_business_insights_metrics.py
```
*(Scripts `01`–`03`, `03b`, `09`, and `10` read the private read-only workbook in `data/raw/` and lookup maps in `data/internal/`.)*

---

## Repository Structure

```text
├── README.md                                # Portfolio overview, screenshots & reproduction guide
├── phase3_native_mysql_execution_report.md  # Honest native MySQL local auth verification log
├── requirements.txt                         # Python dependencies
├── .gitignore                               # Protects data/raw/, data/internal/, reports/internal/
├── data/
│   └── processed/                           # 14 Option-A CSVs, cleaned Excel, 18 SQL CSVs, SQLite mirror
├── sql/
│   ├── 01_schema_mysql.sql                  # 18-table 3NF MySQL 8.0+ DDL (28 Foreign Keys)
│   ├── 02_seed_cleaned_data_mysql.sql       # Portable INSERT seed script (Option A anonymized)
│   ├── 02b_load_csv_infile_mysql.sql        # Bulk LOAD DATA LOCAL INFILE loader
│   ├── 03_analytical_queries_mysql.sql      # 14 core analytical SQL queries ([Q01]–[Q12B])
│   └── 04_database_validation_and_advanced_bi_mysql.sql # 4 validation ([V01]–[V04]) + 4 extended BI ([Q13]–[Q16])
├── notebooks/
│   ├── 00_data_cleaning_and_preparation.ipynb # Executed Python Cleaning Notebook (Option A)
│   └── 01_exploratory_data_analysis.ipynb     # Executed Python EDA Notebook (8 charts inline)
├── dashboard/
│   ├── powerbi_model/                       # 7-table Power BI Star-Schema Data Mart
│   ├── power_query_m_loader.pq              # Power Query M CSV loader
│   ├── dax_measures.dax                     # 46 production DAX measures
│   ├── steel_executive_theme.json           # Custom Power BI JSON theme
│   └── interactive_powerbi_preview.html     # Live 11-page interactive BI dashboard (GitHub Pages)
├── reports/
│   ├── figures/                             # 8 high-DPI EDA charts + 4 anonymized dashboard screenshots
│   ├── sql_results/                         # 22 verified SQL query & validation result CSVs
│   └── eda_tables/                          # EDA tables + Phase 2 before/after + Phase 10 4-layer audit CSV
├── scripts/                                 # Reproducible end-to-end Python pipeline (01–10)
└── docs/                                    # Complete documentation suite (docs/01 through docs/13)
```
