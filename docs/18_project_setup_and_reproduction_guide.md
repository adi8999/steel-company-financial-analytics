# Phase 5 — Complete Project Setup & Reproduction Guide

**Project:** End-to-End Steel Company Business & Financial Performance Analytics  
**Verified Environment:** `Python 3.11.4` (macOS arm64; compatible with Python `3.11+` on macOS, Linux, and Windows)  
**Dependency Manifest:** [`requirements.txt`](../requirements.txt) (`pandas>=2.2.0`, `numpy>=1.26.0`, `openpyxl>=3.1.2`, `matplotlib>=3.8.0`, `seaborn>=0.13.0`, `nbformat>=5.10.0`)

---

## 1. Two Reproduction Modes (Important First Distinction)

Because this project protects the company's original Excel workbook (`data/raw/`) and private anonymization lookup tables (`data/internal/`) via `.gitignore`, reproduction works in **two clear modes**:

| Mode | Who Uses It | Required Files | Scripts Included |
| :--- | :--- | :--- | :--- |
| **Mode A — Public Portfolio Reproduction** | Recruiters, reviewers, or anyone cloning GitHub | Public repository only (zero private files needed) | `04`, `05`, `05b`, `05c` (MySQL), `06`, `06b`, `07`, `07b`, `08` |
| **Mode B — Full Author End-to-End Pipeline** | Project author with local source data | Local read-only `data/raw/2-ALL REPORT.xlsx` + `data/internal/` configs | Mode A **plus** `01`, `02`, `03`, `03b`, `09`, `10` |

---

## 2. Environment Setup (Step-by-Step)

### Clone Repository & Create Virtual Environment

**macOS / Linux:**
```bash
git clone https://github.com/adi8999/steel-company-financial-analytics.git
cd steel-company-financial-analytics
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/adi8999/steel-company-financial-analytics.git
cd steel-company-financial-analytics
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

- **Expected Success Signal:** `python --version` prints `Python 3.11.x` (or higher), and `pip list` shows `pandas`, `numpy`, `openpyxl`, `matplotlib`, `seaborn`, and `nbformat` installed.
- **If It Fails:** Ensure Python `3.11+` is installed (`python3 --version`). On macOS/Linux, always invoke `.venv/bin/python` (or activate `.venv`) so packages do not conflict with system Python.

---

## 3. Data Preparation & Notebook Execution Order

### 3.1 Mode B Only — Raw Workbook Inspection & Cleaning (Requires Private `data/raw/` & `data/internal/`)
```bash
.venv/bin/python scripts/01_inspect_workbook.py
.venv/bin/python scripts/02_business_model_audit.py
.venv/bin/python scripts/03_clean_and_prepare_data.py
.venv/bin/python scripts/03b_build_cleaning_notebook.py
```
- **What It Does:** Audits `data/raw/2-ALL REPORT.xlsx` (read-only), applies all `23` documented cleaning rules & deterministic anonymization, exports `14` cleaned CSVs + `data/processed/cleaned_steel_analytics.xlsx` (`15` tabs), and generates the executed cleaning notebook `notebooks/00_data_cleaning_and_preparation.ipynb`.
- **Expected Success Signal:** Console confirms `0` unmapped counterparties, `14` CSVs exported, and `notebooks/00_data_cleaning_and_preparation.ipynb` written cleanly.
- **If It Fails (`FileNotFoundError: data/raw/2-ALL REPORT.xlsx`):** This is expected in **Mode A (Public Clone)** because raw company files are intentionally excluded from GitHub. Skip straight to **Section 4** using the pre-cleaned anonymized CSVs in `data/processed/`.

### 3.2 Mode A & B — Exploratory Data Analysis Charts & Executed Notebook
```bash
.venv/bin/python scripts/06_generate_eda_visuals_and_stats.py
.venv/bin/python scripts/06b_build_executed_eda_notebook.py
```
- **What It Does:** Computes statistical distributions, Pareto curves, matched back-to-back physical spreads (`32` lots), bilateral contra-netting (`8` dual-role traders), and anomaly Z-scores; writes `7` tables in `reports/eda_tables/` + `8` high-DPI PNG charts in `reports/figures/` + executed Jupyter notebook `notebooks/01_exploratory_data_analysis.ipynb`.
- **Expected Success Signal:** All `8` charts (`fig01`–`fig08`) saved cleanly and `notebooks/01_exploratory_data_analysis.ipynb` built with inline charts and tables.
- **If It Fails (`Matplotlib` backend error on headless servers):** Prefix with `MPLBACKEND=Agg .venv/bin/python scripts/06_generate_eda_visuals_and_stats.py`.

---

## 4. Relational Database & SQL Execution (SQLite Mirror & Native MySQL 8.0+)

### 4.1 Reproducible SQLite 3.53 Mirror & All 22 SQL Queries (Works Out-of-the-Box on Any Machine)
```bash
.venv/bin/python scripts/04_build_and_verify_sql_db.py
.venv/bin/python scripts/05_run_and_verify_sql_analysis.py
.venv/bin/python scripts/05b_run_phase3_sql_validation.py
```
- **What Each Command Does & Creates:**
  - `04_build_and_verify_sql_db.py` → Normalizes `data/processed/clean_*.csv` into `18` 3NF tables (`data/processed/sql_tables/*.csv`, `1,595` rows), builds `data/processed/steel_analytics.db` (`PRAGMA foreign_keys = ON`, `27` FKs, `0` violations), and regenerates `sql/02_seed_cleaned_data_mysql.sql`.
  - `05_run_and_verify_sql_analysis.py` → Executes all `14` core queries (`[Q01]`–`[Q12B]`) from `sql/03_analytical_queries_mysql.sql`, exports `14` CSVs to `reports/sql_results/`, and asserts zero fan-out.
  - `05b_run_phase3_sql_validation.py` → Executes `[V01]`–`[V04]` (row counts, duplicates, orphan FKs, header-vs-line conservation) and `[Q13]`–`[Q16]` (inventory holding age, invoice-level AR/AP aging, customer cohorts, matched-window YoY) from `sql/04_database_validation_and_advanced_bi_mysql.sql`, exporting `8` CSVs to `reports/sql_results/`.
- **Expected Success Signal:**
  - `[OK] All 14 SQL queries executed cleanly and passed 100% of financial & zero-fan-out assertions!`
  - `[OK] Exact invoice-level aging conservation verified: AR = AED 1,588,438.12, AP = AED 970,102.84!` *(Option B scaled portfolio totals)*
  - `[OK] All 4 Database Validation Checks (V01-V04) and 4 Extended BI Queries (Q13-Q16) PASSED 100%!`

### 4.2 Native MySQL 8.0+ Execution (Requires Local MySQL Server & Credentials)
**Option 1 — Direct MySQL CLI Execution:**
```bash
mysql -u root -p < sql/01_schema_mysql.sql
mysql -u root -p steel_company_analytics < sql/02_seed_cleaned_data_mysql.sql
mysql -u root -p steel_company_analytics < sql/03_analytical_queries_mysql.sql
mysql -u root -p steel_company_analytics < sql/04_database_validation_and_advanced_bi_mysql.sql
```
**Option 2 — Automated Native MySQL Parity Verifier (All 22 Queries vs. SQLite):**
```bash
# Recommended one-time encrypted login-path setup (never stores plaintext password in Git):
mysql_config_editor set --login-path=steel_local --host=localhost --user=root --password
.venv/bin/python scripts/05c_verify_native_mysql.py --login-path steel_local

# Or interactive hidden prompt:
.venv/bin/python scripts/05c_verify_native_mysql.py --user root
```
- **What It Creates:** `reports/mysql_native_results/*.csv` (`22` native MySQL CSVs) and updates `docs/15_native_mysql_execution_and_validation_report.md` with live server version and parity evidence.
- **If It Fails (`ERROR 1045: Access denied`):** Verify your local MySQL `root@localhost` password or create a dedicated local user with privileges on `steel_company_analytics`. If `mysql` is not on `PATH` on macOS, use `/usr/local/mysql/bin/mysql`.

---

## 5. Interactive 11-Page Dashboard & Power BI Build

### 5.1 Generate Star Schema & Interactive HTML Dashboard
```bash
.venv/bin/python scripts/07_build_powerbi_star_schema.py
.venv/bin/python scripts/07b_build_interactive_dashboard_preview.py
```
- **Input Dependencies:** Reads `data/processed/clean_*.csv`, `data/processed/dim_counterparties.csv`, `reports/eda_tables/eda_03_matched_back_to_back_physical_lots.csv`, and `reports/eda_tables/eda_04_bilateral_contra_netting_simulation.csv`.
- **Files Created:**
  - `7` Star-Schema CSVs in `dashboard/powerbi_model/` (`dim_calendar`, `dim_counterparty`, `dim_product_category`, `fact_sales_unified`, `fact_procurement_unified`, `fact_expenses_unified`, `fact_payments_and_balances`).
  - `dashboard/interactive_powerbi_preview.html` (self-contained 11-page interactive browser app).
- **Expected Success Signal:** `[OK] Generated enhanced 11-page interactive BI dashboard -> dashboard/interactive_powerbi_preview.html`.

### 5.2 Local Preview, Power BI Desktop & GitHub Pages Deployment
- **Local Offline Preview:** Open `dashboard/interactive_powerbi_preview.html` in Chrome/Edge/Safari (zero server or internet required). Append `?page=1` through `?page=11` to open a specific page directly.
- **Power BI Desktop (Windows):** Import `dashboard/steel_executive_theme.json`, load `dashboard/powerbi_model/*.csv` via `dashboard/power_query_m_loader.pq`, add all `46` measures from `dashboard/dax_measures.dax`, and follow `docs/08_power_bi_dashboard_guide.md`.
- **GitHub Pages Deployment:** In GitHub **Settings → Pages**, set **Source = Deploy from a branch**, **Branch = `main`**, **Folder = `/ (root)`**. Keep `.nojekyll` (skips Jekyll build) and `index.html` (redirects `/` to `dashboard/interactive_powerbi_preview.html`). Note: Free GitHub accounts require a **Public** repository for GitHub Pages.

---

## 6. Automated Validation, Reconciliation & Privacy Audits

```bash
# 1. Verify Business Insights metrics (Mode A & B)
.venv/bin/python scripts/08_verify_business_insights_metrics.py

# 2. Run 28-Check 4-Layer KPI Cross-Validation (Mode B — requires raw workbook)
.venv/bin/python scripts/10_cross_layer_kpi_reconciliation.py

# 3. Run 135-Pattern Direct-Identifier Privacy & SHA-256 Workbook Audit (Mode B — requires data/internal/)
.venv/bin/python scripts/09_final_privacy_and_integrity_audit.py
```
- **Expected Success Signals:**
  - `10_cross_layer_kpi_reconciliation.py` → `[OK] All 28 cross-layer KPI reconciliation checks PASSED across Python, SQL, and Live Dashboard!` + writes `reports/eda_tables/phase10_four_layer_reconciliation.csv`.
  - `09_final_privacy_and_integrity_audit.py` → `[OK] Raw workbook unchanged (SHA-256 27c3e0e441263d14...)` and `[OK] 0 leaks across ... public files (135 confidential patterns checked)`.
- **If `09` or `10` Fails in Mode A (Public Clone):** Expected when private `data/raw/` and `data/internal/` folders are absent; in Mode A, use `04`, `05`, `05b`, `07`, `07b`, and `08` to verify 100% end-to-end integrity across Cleaned CSVs, SQL DB, and Dashboard.
