# End-to-End Steel Company Business & Financial Performance Analytics

[![Live 11-Page Interactive BI Dashboard](https://img.shields.io/badge/Live%20Interactive%20Dashboard-11--Page%20BI%20Suite-0284C7?style=for-the-badge&logo=powerbi&logoColor=white)](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) [![Python Cleaning & EDA Notebooks](https://img.shields.io/badge/Python%20Notebooks-Cleaning%20%2B%20EDA-0D9488?style=for-the-badge&logo=jupyter&logoColor=white)](notebooks/01_exploratory_data_analysis.ipynb) [![MySQL 8.0 Schema](https://img.shields.io/badge/MySQL%208.0-18%20Tables%20%C2%B7%2027%20FKs%20%C2%B7%2022%20Queries-4F46E5?style=for-the-badge&logo=mysql&logoColor=white)](sql/04_database_validation_and_advanced_bi_mysql.sql) [![4-Layer Reconciliation](https://img.shields.io/badge/4--Layer%20Reconciliation-28%2F28%20PASS-059669?style=for-the-badge)](docs/16_final_four_layer_reconciliation_report.md)

An end-to-end **Data Analytics & Business Intelligence** portfolio case study built from 19 months of multi-currency UAE steel trading and coil-processing operations (`2025-03` – `2026-09*`). This project demonstrates practical **Excel auditing**, **Python/Pandas data cleaning**, **3NF relational database modeling (MySQL 8.0+)**, **advanced analytical SQL**, **exploratory data analysis**, **Power BI Star-Schema modeling (`46` DAX measures)**, **an 11-page interactive executive dashboard**, and **28-check cross-layer financial validation**.

> **Public-Safe Portfolio Edition (Option B Disclosure):** To protect commercial confidentiality and prevent indirect transaction re-identification, all direct identifiers have been removed, **all AED, USD, and metric-ton (MT) values in this public repository are uniformly scaled generalized portfolio figures (not exact company financials)**, daily transaction dates are generalized to `YYYY-MM`, and transaction-level drill-down tables are omitted. **All percentage shares, MoM/YoY growth rates, concentration indices (Gini/HHI), aging proportions, and matched-lot margins match the verified private source analysis.**

---

## 1. Business Problem

A B2B steel trading and coil-processing business tracked multi-currency domestic sales, cross-border KSA exports, overseas Chinese/Indian mill imports (USD), local stockist purchases, clearing/slitting services, SG&A expenses, and 2025 AR/AP sub-ledgers inside a manually maintained 10-worksheet Excel workbook. Raw spreadsheet formulas double-counted subtotals, misclassified pass-through customs cargo values and vehicle CapEx as operating expenses, split identical counterparties across spelling variants, and lacked unified relational reporting — leaving management without reliable visibility into revenue trends, inventory vs. open order commitments, receivables exposure, or counterparty concentration.

---

## 2. Project Objectives

1. **Forensic Source Inspection & Cleaning:** Identify and resolve spreadsheet formula errors, duplicates, spelling aliases, and accounting misclassifications without modifying the original read-only Excel workbook.
2. **Normalized Relational Modeling & SQL Analytics:** Design an 18-table Third Normal Form (3NF) MySQL 8.0+ database (`27` foreign keys, `1,595` rows) and author `22` analytical and validation SQL queries.
3. **Strict Financial & Operational Discipline:** Separate **Physical Inventory (Jan-26 Snapshot)** from **Open Purchase Orders**, enforce valid matched-window YoY comparisons, and never fabricate Gross/Net Profit or GAAP Cash Flow where required accounting records are absent.
4. **Executive BI Delivery & Validation:** Build a 7-table Power BI Star Schema (`46` DAX measures) and an interactive 11-page BI dashboard backed by an automated **28-check four-layer reconciliation audit**.
5. **Enterprise Privacy Governance:** Publish a confidentiality-safe **Option B** portfolio edition with direct identifiers removed, generalized dates (`YYYY-MM`), uniformly scaled values, and zero raw source files committed.

---

## 3. Interactive Dashboard Preview

- **Short Portfolio Link:** https://adi8999.github.io/steel-company-financial-analytics/
- **Direct 11-Page BI Dashboard:** https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html *(supports `?page=1` through `?page=11` deep links, From–To month slicers, Year/Category/Counterparty/Channel filters, interactive hover tooltips, and Page 8 Aging As-Of Date toggles)*.

### Executive KPI Snapshot (Option B Generalized Portfolio Figures · `2025-05` – `2026-09*`)

| Metric | Generalized Portfolio Value | Verified Ratio / Scope Note |
| :--- | ---: | :--- |
| **Net Sales Revenue (AED)** | **AED 19.77M** (`19,767,273.22`) | Matched `May–Aug` YoY: **`+670.8%`** · Latest full-month MoM (`2026-08`): **`+84.7%`** |
| **Steel Procurement (AED)** | **AED 24.81M** (`24,812,447.51`) | UAE Stockists `AED 11.68M` + Mill Imports `USD 3.58M` (`AED 13.13M` @ `3.6725` peg) |
| **Verified Operating Expenses** | **AED 761.3k** (`761,262.82`) | **`3.85%` of Net Sales** (excl. customs cargo valuation base & pickup truck CapEx) |
| **Physical Inventory (Jan-26 Snapshot)** | **AED 5.82M** (`2,603.7 MT`) | `9` received mill lots (`IN STOCK JAN-26` source snapshot; strictly separate from Open POs) |
| **Open Mill Purchase Orders** | **AED 4.05M** (`1,790.1 MT`) | `2` unreceived Jun-2026 HR Coil orders (`OPEN_ORDER`; NOT physical inventory) |
| **Accounts Receivable (2025 AR Only)** | **AED 1.59M** (`1,588,438.12`) | `50.8%` `STATUS=1` posting backlog · `25.1%` PDCs · `24.1%` (`AED 383.2k`) True Open |
| **Accounts Payable (Combined)** | **AED 3.11M** (`3,110,511.02`) | `AED 970.1k` 2025 Domestic AP (`97.3%` in `PARTY_001`) + `AED 2.14M` Open Mill Contracts |
| **Matched-Lot Trading Spread** | **`+7.40%`** (`32` lots) | Partial spread measure only (**HR Coil & Slit `+13.79%`** vs. HR Sheet `+1.42%`) |

---

## 4. Dashboard Screenshots (Option B Public-Safe Edition)

### Page 1 — Executive Overview (7 Separated KPIs + 5 Auto-Generated Management Highlights)
![Page 1 - Executive Overview](reports/figures/dashboard_01_executive_overview.png)

### Page 2 — Sales Analysis (Matched YoY/MoM Growth, Product Mix & 80/20 Pareto)
![Page 2 - Sales Analysis](reports/figures/dashboard_02_sales_analysis.png)

### Page 7 — Inventory & Orders (Separated Physical Stock Snapshot vs. Open Purchase Orders)
![Page 7 - Inventory and Orders](reports/figures/dashboard_07_inventory_and_orders.png)

### Page 8 — Receivables & Payables Aging (Invoice-Level Reconciled with As-Of Date Toggle)
![Page 8 - Receivables and Payables Aging](reports/figures/dashboard_08_receivables_and_payables_aging.png)

### Page 11 — Business Insights & Actionable Recommendations (5-Part Structured Framework)
![Page 11 - Business Insights](reports/figures/dashboard_11_business_insights.png)

---

## 5. Technologies Used

- **Data Auditing & Cleaning:** Python `3.11`, Pandas, NumPy, OpenPyXL
- **Relational Database & SQL:** MySQL `8.0+` (`InnoDB`, `utf8mb4`, `DECIMAL(14,2)`, CTEs, Window Functions), SQLite `3.53` (reproducible mirror)
- **Exploratory Data Analysis:** Jupyter Notebooks (`nbformat`), Matplotlib, Seaborn
- **Business Intelligence:** Power BI Star Schema, Power Query M, DAX (`46` measures), HTML5/CSS3/Vanilla JS SVG Interactive Web App
- **Governance & QA:** Automated `28`-check cross-layer reconciliation, `135`-pattern direct-identifier privacy audit, SHA-256 source integrity lock

---

## 6. Dataset Overview

The private read-only source workbook (`10` worksheets, `136` populated columns) spans `2025-03` through `2026-09*` covering domestic UAE steel sales (Tax Invoices, Delivery Notes, Credit Notes, Voided Invoices), zero-rated KSA overland exports, domestic stockist purchases & supplier credit notes, overseas mill import contracts/shipments/USD wire tranches, direct logistics/slitting/customs services, SG&A/payroll disbursements, and 2025 domestic AR/AP ledgers. See the full [Data Dictionary](docs/02_data_dictionary.md) and [Workbook Inspection Report](docs/01_workbook_inspection_report.md).

---

## 7. Data Cleaning & Preparation

Executed in [`03_clean_and_prepare_data.py`](scripts/03_clean_and_prepare_data.py) and documented in [`00_data_cleaning_and_preparation.ipynb`](notebooks/00_data_cleaning_and_preparation.ipynb) (`23` logged rules in [`cleaning_audit_log.csv`](data/processed/cleaning_audit_log.csv)):
- Eliminated a **`2×` (`+100%`) Export sheet subtotal double-count** (`Export!K346`) and a **`+91%` Purchase Credit Note subtotal bug** (`CN PARTY!M22`).
- Removed a verified exact duplicate sales row (`SALSE` Row 196) and duplicate salary accrual (`Expenses` Row 58), and flagged reused sequence key `SAL_DN_034`.
- Reclassified **`67%` of raw `Services` billing** (pass-through customs cargo valuation base + 6-ton pickup truck CapEx) out of operating expenses, preventing a **`3.48×` OpEx overstatement**.
- Consolidated `18` raw counterparty spelling aliases into `97` master entities (`PARTY_001`–`PARTY_097`), rescued unposted supplier cheque amounts from text remarks, and removed the duplicate copy-paste AR block.
- Applied **Option B public-safe transformation** (`scripts/11_build_public_safe_option_b.py`) for GitHub publication while preserving exact local data privately.

---

## 8. Database Architecture (3NF MySQL 8.0+)

Designed in [`sql/01_schema_mysql.sql`](sql/01_schema_mysql.sql) and documented in [`docs/05_mysql_database_design.md`](docs/05_mysql_database_design.md):
- **`18` normalized `InnoDB` tables (`1,595` total rows):** `1` master counterparty dimension (`97` rows) + `5` 3NF document/contract header tables (`465` rows) + `12` atomic line/sub-ledger tables (`1,033` rows).
- **`18` Primary Keys**, **`27` Foreign Keys** (`0` orphan violations), **`3` `UNIQUE` constraints**, **`27` secondary indexes**, `70` `DECIMAL` columns, and `37` native `DATE` columns (`utf8mb4`).
- Splitting flat Excel tabs into Header + Line tables eliminates many-to-many join fan-out when linking invoices to multi-instalment payment rows.

---

## 9. SQL Analysis (`22` Queries)

- **Core Analytical Suite ([`sql/03_analytical_queries_mysql.sql`](sql/03_analytical_queries_mysql.sql) — `14` queries `[Q01]`–`[Q12B]`):** Monthly/yearly trends with `LAG()` MoM growth & running YTD totals, Pareto `80/20` cumulative shares, product realized pricing, supplier performance, OpEx reclassification, cross-border trade, and customer-netted AR/AP balances.
- **Validation & Extended BI Suite ([`sql/04_database_validation_and_advanced_bi_mysql.sql`](sql/04_database_validation_and_advanced_bi_mysql.sql) — `8` queries `[V01]`–`[V04]`, `[Q13]`–`[Q16]`):** Dynamic table row counts, duplicate/reused ID detection, orphan FK check, `AED 0.00` header-to-line conservation proof, separated inventory snapshot vs. open orders, invoice-level 4-bucket AR/AP aging, customer retention/dormancy cohorts, and matched-window YoY growth.
- **Execution Status Transparency:** All `18` tables, `27` InnoDB FKs, `1,595` rows, and all `22` queries are **100% verified BOTH natively on live MySQL Community Server `26.10.0`** (via [`scripts/05c_verify_native_mysql.py`](scripts/05c_verify_native_mysql.py) using an encrypted local `mysql_config_editor` login-path, `0` numeric variances) **and on the portable SQLite 3.53 mirror** (`data/processed/steel_analytics.db`). Full live MySQL execution output is documented in [`docs/15_native_mysql_execution_and_validation_report.md`](docs/15_native_mysql_execution_and_validation_report.md).

---

## 10. Key Business Findings (Evidence-Based Summary)

Full 5-part analysis (*Finding · Evidence · Business Impact · Suggested Action · Data Limitation*) is documented in [`docs/17_business_analysis_and_management_recommendations.md`](docs/17_business_analysis_and_management_recommendations.md):

1. **Customer Concentration & Dormancy:** Top 5 buyers account for **`53.88%`** of net sales (`Top 12 = 79.21%`, `Gini = 0.708`, `HHI = 776`). `12` of `19` 2025 buyers (`59.7%` of 2025 sales: `5` KSA export buyers + `7` UAE buyers) recorded zero 2026 orders, and repeat buyer `PARTY_008` declined `−68.3%` while carrying **`92.8%`** of true open 2025 AR.
2. **Product-Level Spread Advantage in Coil Slitting:** Across `32` matched back-to-back physical lots (partial spread measure only), **HR Coil & Slit (`+13.79%`)** generated **`51.0%`** of total matched gross spread on `27.0%` of tonnage — nearly `10×` the percentage margin of plain **HR Sheet (`+1.42%`)**.
3. **Supplier Concentration & 2026 Stockist Rotation:** Top 5 suppliers represent **`75.84%`** of steel procurement (`Gini = 0.736`, `HHI = 1,305`). UAE stockist spend rose **`+172.9%`** in 2026 YTD while `PARTY_003` drove **`76.3%`** of purchase credit-note returns (`8.12%` return rate). Eight dual-role traders create a **`54.36%`** bilateral contra-netting float-reduction opportunity.
4. **2025 Receivables Posting Backlog & Late Collections:** **`50.8%`** of unposted 2025 AR is already marked `STATUS=1` collected without cash posted; `83.3%` (`20 / 24`) of dated posted receipts arrived past due date (median `40.5` days inv→cash); `37` Aug–Sep 2026 Delivery Notes (`12.6%` of total net sales) remain uninvoiced.
5. **Separated Physical Stock Snapshot vs. Open Purchase Orders:** Received imported lots tagged `IN STOCK JAN-26` (`9` lots, mean age `213` days to cutoff) and unreceived Jun-2026 mill contracts (`2` `OPEN_ORDER` contracts with open USD payables) represent distinct working-capital stages requiring physical yard verification and aligned settlement planning.

---

## 11. Financial & Operational Limitations

- **No Company-Wide Gross or Net Profit:** `Sales − Purchases` is never presented as profit; closing physical yard stock, warehouse/office rent, depreciation, and certain bank/FX charges are absent from the source workbook.
- **Static Inventory Snapshot:** `IN STOCK JAN-26` is a point-in-time tag without post-Jan local drawdowns; domestic warehouse stock counts and post-Jan 2026 local sales MT weights (`77.5%` summary-only) are unavailable.
- **Partial AR/AP & Cash Movement Scope:** AR/AP sub-ledgers cover **2025 domestic invoices only** (2026 sales and KSA exports lack AR tracking). Recorded cash movement (Page 10) is **not** a complete accounting cash flow statement.
- **Partial Month Cutoff:** `2026-09*` covers 15 days only and is excluded from full-month MoM and matched-window YoY calculations.
- **Currency Conversion Guardrail:** USD mill imports are converted at `1 USD = 3.6725 AED`; raw USD and AED series are never directly compared.

---

## 12. Data Validation Methodology

[`scripts/10_cross_layer_kpi_reconciliation.py`](scripts/10_cross_layer_kpi_reconciliation.py) executes **`28` automated reconciliation checks** across **Cleaned Python CSVs → Relational SQL DB → Live 11-Page Dashboard JSON** (with SHA-256 verification proving the private source workbook is untouched). Result: **`28 / 28 PASS`** (`25 / 28` literal `0.00` drift including all `17` monthly revenue buckets; `3 / 28` within `<= AED 0.04` / `USD 0.01` half-cent peg rounding across `36` wires). See [`docs/16_final_four_layer_reconciliation_report.md`](docs/16_final_four_layer_reconciliation_report.md).

---

## 13. Project Folder Structure

```text
├── README.md                                  # 18-section portfolio overview
├── index.html & .nojekyll                     # Root GitHub Pages redirect & fast static deploy
├── requirements.txt                           # Python dependencies
├── .gitignore                                 # Excludes data/raw/, data/internal/, reports/internal/
├── data/processed/                            # Option B public-safe CSVs, Excel, 18 SQL CSVs, SQLite mirror
├── sql/                                       # MySQL 8.0+ DDL (01), Option B seed (02), 22 queries (03, 04)
├── notebooks/                                 # Executed Cleaning (00) & EDA (01) Jupyter notebooks
├── dashboard/                                 # 7-table Star Schema, M loader, 46 DAX, theme, 11-page HTML app
├── reports/
│   ├── figures/                               # 8 EDA charts + 5 Option B dashboard screenshots
│   ├── sql_results/                           # 22 verified SQL query & validation CSVs
│   └── eda_tables/                            # EDA, Pareto, spread, contra-netting & 28-check audit CSVs
├── scripts/                                   # Reproducible pipeline (01–11)
└── docs/                                      # Complete technical, security, business & interview docs (01–19+)
```

---

## 14. Installation Instructions

```bash
git clone https://github.com/adi8999/steel-company-financial-analytics.git
cd steel-company-financial-analytics
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 15. Reproduction Instructions

Run the complete public portfolio pipeline (`Mode A` — zero private files required; full step-by-step instructions & troubleshooting in [`docs/18_project_setup_and_reproduction_guide.md`](docs/18_project_setup_and_reproduction_guide.md)):

```bash
# 1. Build 18-table SQLite mirror & verify all 22 SQL queries
python scripts/04_build_and_verify_sql_db.py
python scripts/05_run_and_verify_sql_analysis.py
python scripts/05b_run_phase3_sql_validation.py

# 2. Regenerate EDA charts & executed Jupyter notebook
MPLBACKEND=Agg python scripts/06_generate_eda_visuals_and_stats.py
python scripts/06b_build_executed_eda_notebook.py

# 3. Rebuild 7-table Power BI Star Schema, bilateral insights & 11-page interactive dashboard
python scripts/08_verify_business_insights_metrics.py
python scripts/07_build_powerbi_star_schema.py
python scripts/07b_build_interactive_dashboard_preview.py
```

For native MySQL 8.0+ execution on a local server:
```bash
mysql -u root -p < sql/01_schema_mysql.sql
mysql -u root -p steel_company_analytics < sql/02_seed_cleaned_data_mysql.sql
python scripts/05c_verify_native_mysql.py --user root
```

---

## 16. Privacy & Confidentiality Statement

- **Direct Identifiers Removed — Privacy Checks Completed:** All `97` counterparties (`PARTY_001`–`PARTY_097`), cheques (`CHQ_xxx`), tax IDs (`TAX_ID_xx`), document/contract prefixes (`SAL_INV_xxx`, `IMP_CNT_xx`), and individual salaries (`PAYROLL_POOL`) have been tokenized and verified (`0` matches across `135` patterns).
- **Option B Commercial Generalization:** All public monetary (AED/USD) and weight (MT) values are uniformly scaled by a confidential factor, daily dates are generalized to `YYYY-MM`, and transaction-level drill-down tables are removed to mitigate indirect re-identification.
- **Source Isolation:** Original Excel workbooks (`data/raw/`), private mapping tables, exact local datasets, and scaling configs (`data/internal/`) are strictly gitignored and never published. Automated checks cannot guarantee absolute immunity against indirect inference; see [`docs/14_final_security_and_confidentiality_review.md`](docs/14_final_security_and_confidentiality_review.md).

---

## 17. Documentation & Portfolio Guides

- **Security & Confidentiality Review:** [`docs/14_final_security_and_confidentiality_review.md`](docs/14_final_security_and_confidentiality_review.md)
- **Native MySQL Verification Report:** [`docs/15_native_mysql_execution_and_validation_report.md`](docs/15_native_mysql_execution_and_validation_report.md)
- **Final 4-Layer Reconciliation Report:** [`docs/16_final_four_layer_reconciliation_report.md`](docs/16_final_four_layer_reconciliation_report.md)
- **Deep-Dive Business Analysis & Recommendations:** [`docs/17_business_analysis_and_management_recommendations.md`](docs/17_business_analysis_and_management_recommendations.md)
- **Setup & Reproduction Guide:** [`docs/18_project_setup_and_reproduction_guide.md`](docs/18_project_setup_and_reproduction_guide.md)
- **Resume, LinkedIn & Portfolio Case Study:** [`docs/19_resume_linkedin_and_portfolio_summary.md`](docs/19_resume_linkedin_and_portfolio_summary.md)

---

## 18. Future Improvements

1. **Live Native MySQL CI/CD Pipeline:** Execute `sql/01`–`04` automatically inside a GitHub Actions MySQL 8.0 container on every pull request.
2. **Perpetual Coil-Lot Inventory & COGS Ledger:** Track lot IDs from mill receipt through slitting work orders to customer dispatch to enable true product-level Gross Margin reporting.
3. **Full-Year 2026 AR/AP & Bank Statement Integration:** Extend payment tracking across 2026 domestic/export invoices to upgrade Recorded Cash Movement into a complete Cash Flow Statement.
4. **ERP Data-Entry Controls:** Enforce unique Delivery Note / Tax Invoice keys and mandatory `qty_mt` + `product_category` capture at billing time.
