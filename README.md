# End-to-End Steel Company Business & Financial Performance Analytics

[![Live Interactive 11-Page BI Dashboard](https://img.shields.io/badge/Live%20Interactive%20Dashboard-11--Page%20BI%20Suite-0284C7?style=for-the-badge&logo=powerbi&logoColor=white)](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) [![Jupyter EDA Notebook](https://img.shields.io/badge/Python%20EDA%20Notebook-8%20Charts%20Inline-0D9488?style=for-the-badge&logo=jupyter&logoColor=white)](notebooks/01_exploratory_data_analysis.ipynb) [![MySQL 8.0 Schema](https://img.shields.io/badge/MySQL%208.0-18%20Tables%20%C2%B7%2014%20Queries-4F46E5?style=for-the-badge&logo=mysql&logoColor=white)](sql/03_analytical_queries_mysql.sql)

An end-to-end, portfolio-grade **Data Analytics & Business Intelligence** project analyzing real multi-currency operational and financial data from a UAE B2B steel trading and coil-processing company (`Mar 2025 – Sep 15, 2026`). Built from raw messy spreadsheets through forensic data cleaning, 3NF MySQL relational modeling, analytical SQL, Python EDA, an **11-page interactive Power BI Star-Schema dashboard suite**, and executive strategic recommendations — with **strict confidentiality anonymization** and **accrual-accounting discipline**.

> **Live Interactive Dashboard:** [Launch the 11-Page Interactive BI Dashboard](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) *(Executive Overview, Sales, Purchases, Expenses, Import/Export, Payments, Inventory & Orders, AR/AP Aging, Concentration, Recorded Cash Flow & Business Insights — with live date-range slicers, tooltips & transaction drill-downs)*.

---

## Executive Snapshot (`May 2025 – Sep 15, 2026`)

| Metric | Verified Value | Scope & Accounting Note |
| :--- | ---: | :--- |
| **Total Net Sales Revenue** | **AED 23,255,615.52** | `106` Domestic Tax Invoices (`13.68M`) + `37` Aug–Sep Delivery Notes (`2.92M`) − `3` Sales CNs (`-160.8k`) + `63` KSA Exports (`6.81M`), excl. 5% UAE VAT |
| **Total Steel Procurement** | **AED 29,191,114.76** | `AED 13.74M` Net UAE Stockists (`102` bills − `5` CN lines) + `USD 4,206,659.69` (`AED 15.45M` @ `3.6725` peg) Overseas Mill Imports (`7,539.5 MT`) |
| **Verified Operating Expenses** | **AED 895,603.27** | **`3.85%` of Net Revenue** (`AED 360k` Aggregated Payroll + `AED 341.4k` Direct Logistics/Slitting/Clearing + `AED 155.8k` Commissions + `AED 38.4k` Admin/PRO). Excludes `AED 2.09M` pass-through customs cargo valuation base & `AED 133.5k` pickup truck CapEx |
| **Matched Physical Trading Margin** | **+7.40% (`+AED 180/MT`)** | Verified across `32` exact-tonnage back-to-back lots (`569.18 MT`); **HR Coil & Slit earns `+13.79%` (`+AED 340/MT`)** vs. `1.42%–3.67%` on commodity sheet/GI turns |
| **Customer Concentration (Pareto)** | **Top 12 = 79.21%** | `49` active net-positive buyers (`Gini = 0.708`, `HHI = 776`); **8 Dual-Role Traders** drive **`39.64%`** (`AED 9.22M`) of sales & **`76.43%`** (`AED 10.50M`) of net domestic purchases |
| **Working Capital & Controls** | **AED 2.92M Uninvoiced DNs** | `50.8%` (`AED 949.4k`) of apparent unpaid 2025 AR is an unposted `STATUS=1` backlog (`AED 450.8k` true open); **`AED 10.72M` (`54.4%`)** bilateral cheque float offsettable via contra-netting |

> **Accounting Integrity Guardrail:** `Total Sales − Total Purchases` (`-AED 5.94M`) is **never** reported as Gross or Net Profit. Forensic stock disposition analysis proved **`75.10%` (`AED 11.60M` / `5,424.4 MT`)** of imported mill steel remained tagged `IN STOCK JAN-26` or `OPEN_ORDER`, and facility rent, depreciation, and bank/FX charges are outside the source workbook.

---

## Project Architecture & Pipeline

```mermaid
flowchart LR
    RAW["Raw Excel Workbook<br/>(Read-Only, Gitignored)<br/>10 Sheets · 136 Cols"] --> P1["Phase 1–2<br/>Inspection & KPI Audit<br/>(Python + openpyxl)"]
    P1 --> P3["Phase 3<br/>Cleaning, Reclassification<br/>& PII Anonymization"]
    P3 --> CSV["14 Cleaned CSVs +<br/>cleaned_steel_analytics.xlsx"]
    CSV --> P4["Phase 4<br/>MySQL 8.0+ 3NF Schema<br/>(18 Tables · 28 FKs)"]
    P4 --> P5["Phase 5<br/>Analytical SQL Suite<br/>(14 Queries · CTEs & Windows)"]
    P4 --> P6["Phase 6<br/>Python EDA Notebook<br/>(Pandas, NumPy, Seaborn)"]
    P4 --> P7["Phase 7<br/>Power BI Star Schema<br/>(7 Tables · 30 DAX · 6 Pages)"]
    P5 --> P8["Phase 8<br/>8 Executive Insights &<br/>Contra-Netting Simulation"]
    P6 --> P8
    P7 --> P8
```

---

## All 10 Project Deliverables

| # | Deliverable | Repository Path | Highlights |
| :-: | :--- | :--- | :--- |
| **1** | **Workbook Inspection Report** | [docs/01_workbook_inspection_report.md](docs/01_workbook_inspection_report.md) | Forensic audit of all 10 tabs, formula bugs (`Export` `+AED 6.81M` double-count, `CN PARTY` `+91%` error), merged cells & PII classification |
| **2** | **Data Dictionary** | [docs/02_data_dictionary.md](docs/02_data_dictionary.md) | Column-by-column catalog of all 136 populated columns across 10 worksheets, data types, missingness & join keys |
| **3** | **Data Quality & Cleaning Report** | [docs/04_data_quality_and_cleaning_report.md](docs/04_data_quality_and_cleaning_report.md) | 22 documented cleaning rules ([cleaning_audit_log.csv](data/processed/cleaning_audit_log.csv)), clearing-bill OpEx reclassification & decimal typo rescue |
| **4** | **Cleaned Datasets (CSV + Excel)** | [data/processed/](data/processed/) & [cleaned_steel_analytics.xlsx](data/processed/cleaned_steel_analytics.xlsx) | 14 anonymized CSVs + formatted multi-tab workbook with `100%` verified cross-sheet referential integrity |
| **5** | **MySQL 8.0+ Database Schema** | [sql/01_schema_mysql.sql](sql/01_schema_mysql.sql) & [docs/05_mysql_database_design.md](docs/05_mysql_database_design.md) | 18 normalized 3NF `InnoDB` tables, 28 Foreign Keys, `DECIMAL(14,2)` precision, seed SQL + `LOAD DATA LOCAL INFILE` scripts |
| **6** | **SQL Analysis Scripts & Results** | [sql/03_analytical_queries_mysql.sql](sql/03_analytical_queries_mysql.sql) & [docs/06_sql_analysis_results.md](docs/06_sql_analysis_results.md) | 14 verified MySQL 8.0+ queries using CTEs, `JOIN`s, `CASE`, `HAVING`, `LAG()`, `DENSE_RANK()`, and running window totals |
| **7** | **Python EDA Notebook & Charts** | [notebooks/01_exploratory_data_analysis.ipynb](notebooks/01_exploratory_data_analysis.ipynb) & [docs/07_python_eda_findings.md](docs/07_python_eda_findings.md) | Executed Jupyter Notebook (20 cells, 8 inline PNG visualizations, 6 HTML tables) + 8 high-DPI charts in `reports/figures/` |
| **8** | **Power BI Dashboard Suite** | [Live 11-Page Dashboard](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) · [dashboard/](dashboard/) · [Build Guide](docs/08_power_bi_dashboard_guide.md) | 7-table Star Schema (`dashboard/powerbi_model/`), Power Query M loader, 46 DAX measures, JSON theme & live 11-page interactive BI suite |
| **9** | **Business Insights Report** | [docs/09_business_insights_and_recommendations.md](docs/09_business_insights_and_recommendations.md) | 8 data-backed strategic insights with exact calculations, bilateral contra-netting model & prioritized recommendations |
| **10** | **Portfolio Documentation** | [README.md](README.md) & [scripts/09_final_privacy_and_integrity_audit.py](scripts/09_final_privacy_and_integrity_audit.py) | End-to-end documentation, reproduction guide, automated repo-wide zero-PII audit & interview talking points |

*(Additional reference: [docs/03_business_understanding_and_kpi_framework.md](docs/03_business_understanding_and_kpi_framework.md) documents the 15-KPI formula & limitation matrix.)*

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

1. **Uninvoiced Delivery Note Backlog (`AED 2.92M` Net / `AED 146.2k` Output VAT):** 100% of Aug–Sep 2026 domestic dispatches (`37` DNs) lacked formal UAE Tax Invoices, and manual ID `PFGS/2026/DN/0120` was reused across two shipments (`AED 762.7k` combined). **Action:** Convert all 37 DNs to Tax Invoices immediately, set a 7-day DN-to-Invoice SLA, and enforce unique sequence locking.
2. **Working Capital Posting Blind Spot (`50.8%` of Unpaid 2025 AR Already Collected/Flagged):** Of `AED 1.87M` unposted 2025 AR, `AED 949.4k` is marked `STATUS=1` collected without cash typed, `AED 468.5k` sits in PDC cheques (`PARTY_005`), `PARTY_014` nets to `AED 0.00` across `INV/004–006`, leaving only `AED 450.8k` truly open (`PARTY_008` & `PARTY_029`). **Action:** Complete a 48-hour bank posting sprint and extend AR/AP tracking to 2026 invoices (`AED 14.96M`) and exports (`AED 6.81M`).
3. **Bilateral Contra-Netting Opportunity (`AED 10.72M` / `54.36%` Float Reduction):** Eight dual-role UAE traders generate `39.64%` of sales (`AED 9.22M`) and `76.43%` of net local purchases (`AED 10.50M`). **Action:** Execute monthly VAT-compliant bilateral contra-settlement statements starting with `PARTY_006` (`AED 7.75M` offsettable -> `AED 497.9k` net residual) and `PARTY_001`.
4. **Value-Added Coil Slitting Outperforms Commodity Turns:** Across `32` exact-tonnage matched lots, slitted **HR Coil & Slit** delivered **`+13.79%` gross (`+AED 340/MT`, `~11.9%` after `~AED 47/MT` third-party slitting)** vs. **`1.42%–3.67%`** on plain sheet/GI resales and `0.00%` on `INV/005`. **Action:** Prioritize coil slitting mix and enforce a `5%` minimum margin floor.
5. **Inventory Visibility & `\$685.7k` (`AED 2.52M`) Open Mill Liability:** `75.1%` (`AED 11.60M`) of imports carry static `IN STOCK JAN-26` or `OPEN_ORDER` tags, with `\$685.7k` due on two `PARTY_070` HR Coil contracts. **Action:** Run a physical lot-by-lot stock count and earmark incoming receipts against mill wire settlements.
6. **Data Granularity & Control Migration:** `77.5%` of domestic sales lack item/MT details after Jan 2026, while spreadsheet subtotals doubled `Export` totals and mixed `AED 2.09M` pass-through customs valuation into `Services`. **Action:** Migrate onto the normalized MySQL schema with mandatory `qty_mt`, `product_category`, and separated GL clearing/CapEx/accrual fields.

---

## Privacy, Security & Data Governance

- **Original Data Protected:** `data/raw/`, `data/internal/`, and `reports/internal/` are strictly excluded via `.gitignore`; the raw Excel file is verified read-only via SHA-256 checksum.
- **Deterministic Anonymization:** All 97 corporate entities (`PARTY_001`–`PARTY_097`), 46 cheque numbers (`CHQ_001`–`CHQ_054`), 4 tax IDs (`TAX_ID_01`–`TAX_ID_04`), and 2 external commission agents are tokenized. Employee salaries are strictly aggregated under `PAYROLL_POOL` (`Payroll & Salaries`) with zero individual salary disclosure.
- **Zero-PII Pre-Commit Audit:** [scripts/09_final_privacy_and_integrity_audit.py](scripts/09_final_privacy_and_integrity_audit.py) scans every public text file, CSV, SQL script, Jupyter Notebook, cleaned Excel tab, interactive HTML dashboard, and SQLite database table against the private lookup map (`data/internal/`) to guarantee **0 confidential leaks**.

---

## How to Reproduce & Explore

### 1. Explore the Live 6-Page Interactive BI Dashboard
- **Live Web App (GitHub Pages):** https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html
- **Offline Local Copy:** Open [dashboard/interactive_powerbi_preview.html](dashboard/interactive_powerbi_preview.html) directly in any desktop browser (zero internet or Power BI license required) to explore all 6 pages and test live slicers (`Year`, `Month`, `Product Category`, `Counterparty`, `Channel`).

### 2. Build in Power BI Desktop (Windows)
1. Import [dashboard/steel_executive_theme.json](dashboard/steel_executive_theme.json) under **View → Themes**.
2. Load the 7 Star-Schema CSVs in `dashboard/powerbi_model/` using [dashboard/power_query_m_loader.pq](dashboard/power_query_m_loader.pq).
3. Paste the 30 measures from [dashboard/dax_measures.dax](dashboard/dax_measures.dax) and follow the visual blueprint in [docs/08_power_bi_dashboard_guide.md](docs/08_power_bi_dashboard_guide.md).

### 3. Run the MySQL 8.0+ Database & Analytical Queries
```bash
mysql -u root -p < sql/01_schema_mysql.sql
mysql -u root -p steel_company_analytics < sql/02_seed_cleaned_data_mysql.sql
mysql -u root -p steel_company_analytics < sql/03_analytical_queries_mysql.sql
```

### 4. Re-Run the Python Pipeline (On Cleaned Public Data)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 scripts/04_build_and_verify_sql_db.py
python3 scripts/05_run_and_verify_sql_analysis.py
python3 scripts/06_generate_eda_visuals_and_stats.py
python3 scripts/06b_build_executed_eda_notebook.py
python3 scripts/07_build_powerbi_star_schema.py
python3 scripts/07b_build_interactive_dashboard_preview.py
python3 scripts/08_verify_business_insights_metrics.py
```
*(Scripts `01`–`03` and `09` require the private raw workbook in `data/raw/` and alias/PII lookup tables in `data/internal/`.)*

---

## Repository Structure

```text
├── README.md                          # Portfolio overview & reproduction guide (Deliverable 10)
├── requirements.txt                   # Python dependencies
├── .gitignore                         # Protects data/raw/, data/internal/, reports/internal/
├── data/
│   └── processed/                     # 14 cleaned CSVs, cleaned Excel workbook, 18 SQL CSVs, SQLite mirror
├── sql/
│   ├── 01_schema_mysql.sql            # 18-table 3NF MySQL 8.0+ DDL (Deliverable 5)
│   ├── 02_seed_cleaned_data_mysql.sql # Portable INSERT seed script
│   ├── 02b_load_csv_infile_mysql.sql  # Bulk LOAD DATA LOCAL INFILE loader
│   └── 03_analytical_queries_mysql.sql# 14 analytical SQL queries (Deliverable 6)
├── notebooks/
│   └── 01_exploratory_data_analysis.ipynb # Executed Python EDA notebook (Deliverable 7)
├── dashboard/
│   ├── powerbi_model/                 # 7-table Power BI Star-Schema Data Mart
│   ├── power_query_m_loader.pq        # Power Query M CSV loader
│   ├── dax_measures.dax               # 30 production DAX measures
│   ├── steel_executive_theme.json     # Custom Power BI JSON theme
│   └── interactive_powerbi_preview.html # Offline 6-page interactive browser preview (Deliverable 8)
├── reports/
│   ├── figures/                       # 8 high-DPI Matplotlib/Seaborn charts
│   ├── sql_results/                   # 14 verified SQL query result CSVs
│   └── eda_tables/                    # 7 statistical, Pareto, spread & contra-netting CSVs
├── scripts/                           # Reproducible end-to-end Python pipeline (01–09)
└── docs/                              # Full analytical reports (Deliverables 1, 2, 3, 5, 6, 7, 8, 9)
```
