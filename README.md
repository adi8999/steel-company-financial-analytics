# End-to-End Steel Company Financial & Operational Intelligence Platform

[![Live 12-Page Interactive BI Dashboard](https://img.shields.io/badge/Live%20Interactive%20Dashboard-12--Page%20BI%20%2B%20Forecast%20Suite-0284C7?style=for-the-badge&logo=powerbi&logoColor=white)](https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html) [![Live Tableau Public Dashboard](https://img.shields.io/badge/Tableau%20Public-Interactive%20Executive%20Dashboard-E97627?style=for-the-badge&logo=tableau&logoColor=white)](https://public.tableau.com/shared/S5JDX7MPT?:display_count=n&:origin=viz_share_link) [![Forecasting & EDA Notebooks](https://img.shields.io/badge/Jupyter%20Notebooks-Cleaning%20%C2%B7%20EDA%20%C2%B7%20Forecasting-0D9488?style=for-the-badge&logo=jupyter&logoColor=white)](notebooks/03_financial_forecasting_and_backtesting.ipynb) [![MySQL 26.10 Verified](https://img.shields.io/badge/MySQL%208.0%2B%20%2F%2026.10-18%20Tables%20%C2%B7%205%20Views%20%C2%B7%2028%20Queries-4F46E5?style=for-the-badge&logo=mysql&logoColor=white)](sql/06_advanced_financial_views_and_analytics_mysql.sql) [![Automated QA & Pytest](https://img.shields.io/badge/Automated%20QA-121%20ETL%20%C2%B7%2028%20KPI%20%C2%B7%2016%20Pytest%20PASS-059669?style=for-the-badge)](docs/27_automated_testing_and_ci_guide.md)

An advanced, end-to-end **Financial Intelligence, Predictive Forecasting & Business Analytics** portfolio platform built from 19 months of multi-currency UAE steel trading and coil-processing operations (`2025-03` – `2026-09*`). Upgrades a real operational Excel workbook into a production-disciplined pipeline featuring **121-check Python ETL & SHA-256 lineage tracking**, **an 18-table 3NF MySQL database + 5 reusable analytical views + 28 SQL queries (verified live on MySQL 26.10.0)**, **structural-break time-series EDA**, **walk-forward backtested statistical forecasting (`80%`/`95%` prediction intervals)**, **explainable statistical anomaly & risk detection**, **a 12-page interactive BI dashboard with What-If financial planning & global search**, **automated `pytest` + GitHub Actions CI**, and an **optional Snowflake cloud warehouse blueprint**.

> **Public-Safe Portfolio Edition (Option B Disclosure):** To protect commercial confidentiality and prevent indirect transaction re-identification, all direct identifiers have been removed, **all AED, USD, and metric-ton (MT) values in this public repository are uniformly scaled generalized portfolio figures (not exact company financials)**, daily transaction dates are generalized to `YYYY-MM`, and transaction-level drill-down tables are omitted. **All percentage shares, MoM/YoY growth rates, concentration indices (Gini/HHI), aging proportions, backtest WAPE/skill ratios, and matched-lot margins match the verified private source analysis.**

---

## 1. Business Problem

A B2B steel trading and coil-processing business tracked multi-currency domestic sales, cross-border KSA exports, overseas Chinese/Indian mill imports (USD), local stockist purchases, clearing/slitting services, SG&A expenses, and 2025 AR/AP sub-ledgers inside a manually maintained 10-worksheet Excel workbook. Raw spreadsheet formulas double-counted subtotals (`2x` export overstatement), misclassified pass-through customs cargo values and vehicle CapEx as operating expenses (`3.48x` raw OpEx overstatement), split identical counterparties across spelling variants, and lacked unified relational reporting, forward-looking revenue/expense forecasts, or automated anomaly controls.

---

## 2. Project Objectives

1. **Forensic Data Engineering & Repeatable ETL:** Detect and resolve spreadsheet formula bugs, duplicates, date anomalies, and accounting misclassifications with structured logging, SHA-256 hash tracking, and zero silent record discards.
2. **Normalized MySQL Analytics & Reusable Views:** Model an 18-table 3NF MySQL 8.0+ database (`27` foreign keys, `1,595` rows), extend it with `5` analytical views and `28` SQL queries (`Q01`–`Q22`, `V01`–`V04`), and verify `0` numeric variance between live MySQL `26.10.0` and SQLite `3.53`.
3. **Time-Series Forecasting & Explainable Risk Detection:** Diagnose structural regime breaks (`Feb-2026` KSA export halt, `Aug-Sep 2026` Delivery Note shift, `15`-day partial `2026-09*`), evaluate statistical forecasters via expanding-window rolling-origin backtesting, and flag anomalies using explainable statistical fences (`IQR`, `Modified MAD Z-score`, `3M Rolling Deviation`, `Gini`/`HHI`).
4. **12-Page Interactive BI Suite & What-If Planning:** Deliver a zero-dependency interactive executive dashboard (`Pages 1–12`) featuring Dark/Light mode, KPI sparklines, click-to-cross-filter, global search, sortable/exportable tables, prediction-interval fan charts, and a 5-lever Financial What-If Simulator.
5. **Automated QA, CI/CD & Cloud Readiness:** Enforce `28/28` cross-layer KPI reconciliation, `16` `pytest` test suites (including Node.js VM 12-page rendering & negative ETL rejection tests), GitHub Actions CI, and a zero-rebuild Snowflake integration blueprint.

---

## 3. System Architecture

```mermaid
flowchart TD
    A["Raw 10-Tab Excel Workbook (Read-Only, Gitignored, SHA-256 Locked)"] --> B["Phase 1 Python Forensic Cleaning & Option B Anonymizer (scripts/03, 11, 13)"]
    B -->|"23 Logged Rules · 121 DQ Checks · 39 SHA-256 Hashes"| C["18 Normalized 3NF Tables (1,595 Rows · 27 FKs)"]
    C --> D["Primary RDBMS: Live MySQL 8.0+ / 26.10.0 + Portable SQLite 3.53 Mirror"]
    D --> E["5 Reusable Analytical SQL Views + 28 Queries (Q01–Q22, V01–V04)"]
    E --> F["Phase 3–4 Walk-Forward Time-Series Forecasting Engine (scripts/15)"]
    E --> G["Phase 6 Explainable Statistical Anomaly & Risk Detector (scripts/16)"]
    C --> H["7-Table Power BI Star Schema + 49 DAX Measures (scripts/07)"]
    F & G & H --> I["12-Page Interactive Financial BI Dashboard + What-If Simulator (scripts/07b)"]
    D -.->|"Optional Future Extension (Phase 9)"| J["Snowflake Cloud Warehouse Blueprint (sql/snowflake_prep/)"]
    I --> K["Phase 7 Automated QA: 16 Pytest Suites + Node VM + GitHub Actions CI"]
```

---

## 4. Dataset Description

The private read-only source workbook (`10` worksheets, `136` populated columns, `2025-03` – `2026-09*`) covers UAE domestic steel sales (`106` Tax Invoices, `37` uninvoiced Delivery Notes, `3` Credit Notes, `15` Voided placeholders), zero-rated KSA overland exports (`63` commercial invoices / `271` lines), UAE stockist purchases (`102` bills / `138` lines + `5` supplier CN lines), overseas Chinese/Indian mill imports (`12` contracts, `17` shipments, `36` USD wire tranches), clearing/slitting/freight services (`145` bills / `171` lines), SG&A/payroll disbursements (`63` entries), and 2025 domestic AR (`41` rows) & AP (`96` rows) sub-ledgers. Full column reference: [`docs/02_data_dictionary.md`](docs/02_data_dictionary.md).

---

## 5. Tools & Technologies

- **Data Engineering & ETL:** Python `3.11`, Pandas, NumPy, OpenPyXL, Structured Logging & JSONL Run History, SHA-256 Manifests
- **Forecasting & Statistical Risk:** Statsmodels (`SimpleExpSmoothing`, `ExponentialSmoothing` Holt Linear/Damped/Holt-Winters), SciPy (`ttest_ind`, `mannwhitneyu`, `linregress`, `spearmanr`), Tukey IQR & Modified MAD Z-Scores
- **Relational Database & Cloud Prep:** MySQL `8.0+ / 26.10.0` (`InnoDB`, `utf8mb4`, `DECIMAL(14,2)`, Views, CTEs, Window Functions), SQLite `3.53` mirror, Snowflake DDL/Stage Blueprint
- **BI & Visualization:** Power BI 7-Table Star Schema, Power Query M, DAX, HTML5/CSS3/Vanilla JS Custom SVG Interactive Web App, Matplotlib, Seaborn, Jupyter (`nbformat`)
- **Testing & CI/CD:** `pytest`, Node.js `vm` Headless DOM Runtime QA, GitHub Actions (`.github/workflows/ci_analytics_qa.yml`)

---

## 6. Data Cleaning & Phase 1 ETL Pipeline

Implemented across [`scripts/03_clean_and_prepare_data.py`](scripts/03_clean_and_prepare_data.py), [`scripts/11_build_public_safe_option_b.py`](scripts/11_build_public_safe_option_b.py), and [`scripts/13_advanced_etl_pipeline.py`](scripts/13_advanced_etl_pipeline.py) (documented in [`docs/22_advanced_etl_and_data_quality_report.md`](docs/22_advanced_etl_and_data_quality_report.md)):
- **Formula & Duplicate Fixes (`23` logged rules, `0` silent discards):** Removed a `2x` Export subtotal double-count (`Export!K346`), a `+91%` Purchase CN subtotal double-count (`CN PARTY!M22`), exact duplicate sales/expense rows, and a duplicate 63-row AR copy-paste block; preserved and flagged reused Delivery Note key `SAL_DN_034`.
- **Forensic Cost Reclassification:** Separated `67%` of raw `Services` spend (pass-through customs cargo valuation base + 6-ton pickup truck CapEx) from true Logistics/Slitting/Clearing OpEx, preventing a **`3.48x` OpEx overstatement**.
- **Automated 121-Check Validator:** Verifies schema columns, finite numeric types, primary-key uniqueness, `0` critical NULLs, ISO `YYYY-MM-DD` bounds, `due_date >= inv_date`, `Net + 5% VAT == Gross`, `0%` KSA Export VAT, `USD * 3.6725 == AED` peg, all `27` foreign keys, and all `5` header-to-line financial sums (`0.00` drift).

---

## 7. Database Design & Advanced MySQL Analytics (`18` Tables · `5` Views · `28` Queries)

- **3NF Schema ([`sql/01_schema_mysql.sql`](sql/01_schema_mysql.sql)):** `18` `InnoDB` tables (`1,595` rows), `18` PKs, `27` FKs (`0` orphans), `3` `UNIQUE` constraints, `27` indexes (`docs/05_mysql_database_design.md`).
- **Reusable Views & Advanced Window Queries ([`sql/06_advanced_financial_views_and_analytics_mysql.sql`](sql/06_advanced_financial_views_and_analytics_mysql.sql)):** Deploys `vw_monthly_financial_timeseries`, `vw_customer_revenue_intelligence`, `vw_supplier_procurement_intelligence`, `vw_product_category_price_trends`, and `vw_ar_ap_settlement_and_timing`, plus queries `[Q17]`–`[Q22]` demonstrating `LAG`, `LEAD`, `ROW_NUMBER`, `RANK`, `DENSE_RANK`, 3-month rolling averages, YTD running totals, HHI contributions, settlement lag timing, and explicit `NULL` guardrails for unavailable GAAP profit metrics ([`docs/23_advanced_sql_views_and_kpi_formulas.md`](docs/23_advanced_sql_views_and_kpi_formulas.md)).
- **Live Dual-Engine Verification:** All `18` tables, `5` views, and `28` queries (`Q01`–`Q22` + `V01`–`V04`) passed **100% natively on live MySQL Community Server `26.10.0` AND on SQLite `3.53` with `0` numeric variances** ([`docs/15_native_mysql_execution_and_validation_report.md`](docs/15_native_mysql_execution_and_validation_report.md)).

---

## 8. Financial Analysis & Executive KPI Snapshot (Option B Generalized Figures)

| Metric | Generalized Portfolio Value | Verified Ratio / Accounting Guardrail |
| :--- | ---: | :--- |
| **Sales Revenue — Without Tax (Net)** | **AED 19.77M** (`19,767,273.22`) | Matched `May–Aug` YoY: **`+670.8%`** · Latest full-month MoM (`2026-08`): **`+84.7%`** |
| **Sales Revenue — With Tax (Gross)** | **AED 20.47M** (`20,466,080.50`) | Includes **AED 698.8k** (`3.54%` blended) `5%` UAE Output VAT; KSA Exports `0%` zero-rated |
| **Steel Procurement (AED)** | **AED 24.81M** (`24,812,447.51`) | UAE Stockists `AED 11.68M` + Mill Imports `USD 3.58M` (`AED 13.13M` @ `3.6725` peg) — *not COGS* |
| **Verified Operating Expenses** | **AED 761.3k** (`761,262.82`) | **`3.85%` of Net Sales** (excl. customs cargo base, truck CapEx & unrecorded rent/depreciation) |
| **Physical Inventory (Jan-26 Snapshot)** | **AED 5.82M** (`2,603.7 MT`) | `9` received mill lots (`IN STOCK JAN-26` static snapshot; strictly separate from Open POs) |
| **Open Mill Purchase Orders** | **AED 4.05M** (`1,790.1 MT`) | `2` unreceived Jun-2026 HR Coil orders (`OPEN_ORDER`; NOT physical inventory) |
| **Accounts Receivable (2025 AR Only)** | **AED 1.59M** (`1,588,438.12`) | `50.8%` `STATUS=1` posting backlog · `25.1%` PDCs · `24.1%` (`AED 383.2k`) True Open |
| **Accounts Payable (Combined)** | **AED 3.11M** (`3,110,511.02`) | `AED 970.1k` 2025 Domestic AP + `AED 2.14M` Open Overseas Mill Contracts |
| **Matched-Lot Physical Spread** | **`+7.40%`** (`32` lots) | Partial spread measure only (**HR Coil & Slit `+13.79%`** vs. HR Sheet `+1.42%`) |

---

## 9. Time-Series Forecasting & Anomaly Detection Methodology

- **Structural-Break Diagnostics ([`notebooks/02_time_series_eda_and_structural_breaks.ipynb`](notebooks/02_time_series_eda_and_structural_breaks.ipynb), [`docs/24_time_series_eda_and_forecasting_feasibility.md`](docs/24_time_series_eda_and_forecasting_feasibility.md)):** Verifies zero missing months across `2025-04`–`2026-09`, quantifies the **Feb-2026 KSA Export Halt** (`100%` drop to `AED 0`), the **3.69x UAE Domestic Expansion**, the **Aug–Sep 2026 Delivery Note regime**, and the **1-month lagged Revenue -> Commission correlation (`r = 0.99`, `p < 0.0001`)**.
- **Walk-Forward Statistical Forecasting ([`scripts/15_financial_forecasting_engine.py`](scripts/15_financial_forecasting_engine.py), [`docs/25_forecasting_methodology_and_model_evaluation.md`](docs/25_forecasting_methodology_and_model_evaluation.md)):**
  - Trains **strictly on complete calendar months (`is_complete_month = 1`, through `2026-08`)**, holding out 15-day partial `2026-09*` to prevent downward bias.
  - Evaluates `Naive_Last_Value`, `Seasonal_Naive_Lag3`, `Moving_Average_3M`, `Simple_Exp_Smoothing`, `Holt_Linear_Trend`, `Holt_Damped_Trend`, and `Holt_Winters_Additive_m4` via expanding-window rolling-origin backtesting (`MAE`, `RMSE`, `WAPE %`, `Bias`). Annual `m = 12` seasonal models and Net Profit / Full Cash Flow forecasts are explicitly gated out (`n = 16 < 24` months; missing COGS/cash ledgers).
  - Out-of-sample champions reduce MAE vs. Naive by **`+44.5%`** on Monthly Net Sales (`Seasonal_Naive_Lag3`), **`+43.6%`** on UAE Domestic Sales (`Moving_Average_3M`, near-zero bias), and **`+37.4%`** on Steel Procurement, while `Naive_Last_Value` wins on post-halt KSA Exports (`AED 0`) and persistent Verified OpEx (`ACF(1) = +0.769`, `WAPE = 33.2%`).
- **Explainable Anomaly & Risk Register ([`scripts/16_anomaly_detection_and_risk_analysis.py`](scripts/16_anomaly_detection_and_risk_analysis.py), [`docs/26_anomaly_detection_and_financial_risk_report.md`](docs/26_anomaly_detection_and_financial_risk_report.md)):** Flags `14` traceable risk signals using Tukey IQR fences, Modified MAD Z-scores, 3-month rolling deviations, Gini/HHI concentration rules, and sub-ledger control checks (never labeled as fraud).

---

## 10. Interactive 12-Page BI Dashboard Features & Screenshots

- **Live 12-Page HTML Dashboard:** https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html *(supports `?page=1`..`?page=12`, Dark/Light mode `D`, Global Search `/`, Click-to-Cross-Filter bars & months, Period Presets, KPI Sparklines, Sortable/Searchable Tables, CSV/Print-PDF Export, Page 2 Tax Toggle, Page 8 Aging Toggle, Page 10 Working-Capital Simulator, and **Page 12 Financial Forecast, 5-Lever What-If Planning Simulator & Risk Register**)*.
- **Live Tableau Public Dashboard (Option B Anonymized Star Schema):** https://public.tableau.com/shared/S5JDX7MPT?:display_count=n&:origin=viz_share_link *(6-table relational model covering Net Sales `AED 19.77M`, stream breakdown, monthly trend, and Top 10 `PARTY_XXX` customer concentration `73.5%` with live cross-filtering)*.

### Page 1 — Executive Overview (KPI Sparklines, Global Search, Dark/Light Theme & Management Highlights)
![Page 1 - Executive Overview](reports/figures/dashboard_01_executive_overview.png)

### Page 12 — Financial Forecast, 5-Lever What-If Simulator & Statistical Risk Register (NEW)
![Page 12 - Financial Forecast and Planning](reports/figures/dashboard_12_forecast_and_planning.png)

### Page 2 — Sales Analysis (With Tax vs. Without Tax Toggle & Billing Stream Reconciliation)
![Page 2 - Sales Analysis](reports/figures/dashboard_02_sales_analysis.png)

### Page 7 & Page 8 — Separated Physical Inventory vs. Open POs & Reconciled 2025 AR/AP Aging
![Page 7 - Inventory and Orders](reports/figures/dashboard_07_inventory_and_orders.png)
![Page 8 - Receivables and Payables Aging](reports/figures/dashboard_08_receivables_and_payables_aging.png)

### Page 11 — Business Insights & Actionable Recommendations (5-Part Structured Framework)
![Page 11 - Business Insights](reports/figures/dashboard_11_business_insights.png)

---

## 11. Key Business Insights

Full 5-part analysis (*Finding · Evidence · Business Impact · Suggested Action · Data Limitation*) in [`docs/17_business_analysis_and_management_recommendations.md`](docs/17_business_analysis_and_management_recommendations.md):
1. **Billing & VAT Cutoff Control Gap:** `37` Aug–Sep 2026 domestic deliveries (`AED 2.48M` net / `AED 124.2k` 5% VAT) sit on uninvoiced Delivery Notes, plus reused sequence key `SAL_DN_034`.
2. **2025 Receivables Posting Backlog:** `50.8%` (`AED 807.0k`) of unposted 2025 AR is flagged `STATUS=1` paid without typed receipt amounts, obscuring true open collection risk (`AED 383.2k`, `92.8%` in `PARTY_008`).
3. **Customer & Supplier Concentration + Contra-Netting:** Top 5 buyers = **`53.88%`** (`Gini = 0.708`); Top 5 suppliers = **`75.84%`** (`HHI = 1,305`); `8` dual-role UAE stockists allow **`54.36%`** (`AED 9.11M`) bilateral cheque-float reduction.
4. **Value-Added Coil Slitting Margin Advantage:** Across `32` matched physical lots, **HR Coil & Slit (`+13.79%`)** generated **`51.0%`** of matched gross spread on `27.0%` of tonnage vs. `+1.42%` on plain HR Sheet.
5. **Separated Physical Stock vs. Open Mill Orders:** `AED 5.82M` (`9` received lots tagged `IN STOCK JAN-26`) vs. `AED 4.05M` (`2` unreceived Jun-2026 `OPEN_ORDER` contracts) require separate yard-count and USD wire planning.

---

## 12. Known Financial, Statistical & Privacy Limitations

- **No Company-Wide Gross or Net Profit:** `Sales - Purchases` is never presented or forecast as profit; closing physical yard stock, warehouse/office rent, depreciation, and bank/FX charges are outside the source workbook.
- **Forecast Sample Window (`n = 16–17` Complete Months):** Supports `3M` and `6M` statistical baselines with wide empirical intervals; `< 24` months precludes annual (`m = 12`) seasonal estimation (`12M` horizon is flagged as illustrative only).
- **Partial Sub-Ledgers & Cutoff:** AR/AP aging covers **2025 domestic invoices only**; `2026-09*` covers **15 days only**; `IN STOCK JAN-26` is a static source snapshot.
- **Confidentiality Boundary:** Automated `135`-pattern scans (`0` leaks) + Option B scaling/month-generalization mitigate disclosure risk, while raw files (`data/raw/`) and exact private artifacts (`data/internal/`) remain strictly local and gitignored.

---

## 13. How to Reproduce & Test the Complete Platform

```bash
git clone https://github.com/adi8999/steel-company-financial-analytics.git
cd steel-company-financial-analytics
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. Phase 1 ETL & 121-Check Data Quality Validation
python scripts/13_advanced_etl_pipeline.py

# 2. Phase 2 SQLite Mirror + 5 Analytical Views + 28 SQL Queries (add --login-path steel_local for live MySQL)
python scripts/04_build_and_verify_sql_db.py
python scripts/05_run_and_verify_sql_analysis.py
python scripts/05b_run_phase3_sql_validation.py
python scripts/14_verify_advanced_mysql_views_and_analytics.py --login-path ""

# 3. Phase 3 Time-Series EDA, Phase 4 Forecasting & Phase 6 Anomaly Detection
python scripts/15a_build_timeseries_eda_notebook.py
python scripts/15_financial_forecasting_engine.py
python scripts/16_anomaly_detection_and_risk_analysis.py

# 4. Phase 5 Rebuild 7-Table Star Schema & 12-Page Interactive BI Dashboard
python scripts/07_build_powerbi_star_schema.py
python scripts/07b_build_interactive_dashboard_preview.py

# 5. Phase 7 Run Full Automated Test Suite (16 Pytest Suites + 28-Check Reconciliation + Privacy Audit)
python -m pytest -v
python scripts/10_cross_layer_kpi_reconciliation.py
python scripts/09_final_privacy_and_integrity_audit.py
```

---

## 14. Complete Documentation Index

- **Data Inspection & Dictionary:** [`docs/01_workbook_inspection_report.md`](docs/01_workbook_inspection_report.md) · [`docs/02_data_dictionary.md`](docs/02_data_dictionary.md)
- **Phase 1 ETL & Data Quality Architecture:** [`docs/22_advanced_etl_and_data_quality_report.md`](docs/22_advanced_etl_and_data_quality_report.md) · [`docs/04_data_quality_and_cleaning_report.md`](docs/04_data_quality_and_cleaning_report.md)
- **Phase 2 MySQL Design, Views & Live Verification:** [`docs/05_mysql_database_design.md`](docs/05_mysql_database_design.md) · [`docs/23_advanced_sql_views_and_kpi_formulas.md`](docs/23_advanced_sql_views_and_kpi_formulas.md) · [`docs/15_native_mysql_execution_and_validation_report.md`](docs/15_native_mysql_execution_and_validation_report.md)
- **Phase 3 & 4 Time-Series EDA & Forecasting Evaluation:** [`docs/24_time_series_eda_and_forecasting_feasibility.md`](docs/24_time_series_eda_and_forecasting_feasibility.md) · [`docs/25_forecasting_methodology_and_model_evaluation.md`](docs/25_forecasting_methodology_and_model_evaluation.md)
- **Phase 6 Anomaly Detection & Financial Risk Report:** [`docs/26_anomaly_detection_and_financial_risk_report.md`](docs/26_anomaly_detection_and_financial_risk_report.md)
- **Phase 7 Automated Testing, Reconciliation & Security:** [`docs/27_automated_testing_and_ci_guide.md`](docs/27_automated_testing_and_ci_guide.md) · [`docs/16_final_four_layer_reconciliation_report.md`](docs/16_final_four_layer_reconciliation_report.md) · [`docs/14_final_security_and_confidentiality_review.md`](docs/14_final_security_and_confidentiality_review.md)
- **Business Insights, Reproduction, Snowflake & Interviews:** [`docs/17_business_analysis_and_management_recommendations.md`](docs/17_business_analysis_and_management_recommendations.md) · [`docs/18_project_setup_and_reproduction_guide.md`](docs/18_project_setup_and_reproduction_guide.md) · [`docs/28_optional_snowflake_integration_blueprint.md`](docs/28_optional_snowflake_integration_blueprint.md) · [`docs/20_data_analyst_project_interview_guide.md`](docs/20_data_analyst_project_interview_guide.md)
