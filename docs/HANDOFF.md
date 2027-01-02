# Engineering Handoff Guide — Steel Company Business & Financial Analytics (UAE)

> **Audience:** Data Engineers, BI Developers & Analytics Owners maintaining the layered Python → MySQL → Power BI platform.

---

## 1. Repository Structure

| Path | Responsibility | Public / Private |
| :--- | :--- | :--- |
| `etl/` | **Modular `Decimal`-only Python ETL**: staging extractor, row-level quarantine, 18-table `core`, 7-table `dw` (`SK = -1`, SCD2), 28-check reconciliation halt gate, atomic `mart` swap | Public code |
| `sql/warehouse/` | **Layered MySQL 8.0+ / 26.10.0 DDL**: `01_schemas_and_audit.sql`, `02_stg_tables.sql`, `03_core_18_tables.sql`, `04_dw_star_schema_scd2.sql`, `05_mart_atomic_swap.sql`, `06_day2_debugging_queries.sql` | Public SQL |
| `powerbi/` | **49 structured DAX measures** (`dax/49_measures_structured.dax`), Star Schema relationship contract (`model/`), 11-page executive blueprint (`pages/`) | Public spec |
| `scripts/` & `sql/` | Existing validated forensic ETL, 18-table `steel_company_analytics` SQL, forecasting (`Statsmodels`), anomaly detection (`IQR`/`MAD`), and 12-page interactive HTML preview | Public |
| `dashboard/` | Existing Option B 12-page HTML preview + Star Schema CSVs + legacy DAX/PQ | Public (Option B) |
| `data/raw/` | Authoritative read-only raw workbook `2-ALL REPORT.xlsx` (**10 sheets**, NOT 11) | **Gitignored** |
| `data/internal/` | Exact private reconciliation outputs, `warehouse/steel_warehouse.db`, `reconciliation_report_28.{json,md}`, anonymization map | **Gitignored** |
| `sales_dashboard_new/` | Separate confidential 5-page sales dashboard + Cloudflare preview pack | **Gitignored** |
| `Makefile` | Repeatable commands (`make etl`, `make test`, `make recon`, `make check-privacy`) | Public |

---

## 2. Quickstart (`Makefile` & Power BI `.pbip`)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Run Decimal-only layered ETL (SQLite warehouse mirror + 28 recon checks)
make etl

# 2. Verify full automated QA suite
make test

# 3. Inspect latest 28-check reconciliation report (local only)
make recon
```

**MySQL Layered Deployment Order (Non-Destructive — Leaves `steel_company_analytics` Intact):**
1. `sql/warehouse/01_schemas_and_audit.sql`
2. `sql/warehouse/02_stg_tables.sql`
3. `sql/warehouse/03_core_18_tables.sql`
4. `sql/warehouse/04_dw_star_schema_scd2.sql`
5. `sql/warehouse/05_mart_atomic_swap.sql` *(run **only** when `steel_audit.etl_reconciliation_results` reports `0` `CRITICAL` failures!)*

**Power BI `.pbip` Setup:**
1. Open Power BI Desktop (Windows) → **File → Options → Preview Features → Power BI Project (.pbip) save option**.
2. Connect in **Import Mode** to **`steel_dw`** (7 tables + `dw_config_rules`) and **`steel_mart.vw_etl_dq_status_strip`**.
3. Apply single-direction `1:*` relationships from [relationships_and_star_schema.md](../powerbi/model/relationships_and_star_schema.md), mark `dim_calendar` as **Date Table** on `calendar_date`.
4. Create `_Measures` folder and load all **49 measures** from [49_measures_structured.dax](../powerbi/dax/49_measures_structured.dax).

---

## 3. Non-Obvious Data Invariants *(Do NOT Break These!)*

1. **`10` Raw Sheets, Not `11`:** `data/raw/2-ALL REPORT.xlsx` has 10 sheets (`PURCHASE`, `CN PRIME`, `SALSE`, `CN PARTY`, `Services`, `Expenses`, `Export`, `Import`, `PAYMENT RECEIVABLE`, `PAYMENT PAYBLE`). There is no standalone Inventory Movement, Branch, FX, or Trial Balance tab.
2. **Strict `Decimal` Arithmetic:** All money (`DECIMAL(18,4)`), weights (`DECIMAL(18,3)`), and FX/VAT rates (`DECIMAL(10,6)`) use Python `Decimal` / SQL `DECIMAL`. Never convert monetary fields to `float` or IEEE-754 doubles.
3. **`SK = -1` Fallback Dimension Rows:** Every dimension (`dim_calendar`, `dim_counterparty`, `dim_product_category`) reserves surrogate key **`-1`** (`UNKNOWN`). Never delete `SK = -1` — it guarantees zero silent row loss on outer/inner Power BI joins.
4. **Signed Credit Notes:** `sales_credit_notes` and `purchase_credit_notes` are stored **positive** in `steel_core` and **signed negative** in `steel_dw` (`fact_sales_unified`, `fact_procurement_unified`) so `SUM()` nets automatically.
5. **Physical Stock ≠ Open POs:** `IN STOCK JAN-26` (`PHYSICAL_STOCK`) and unreceived `OPEN_ORDER` contracts MUST remain separated in KPIs and charts.
6. **OpEx ≠ Pass-Through / CapEx:** Customs cargo valuation bases and vehicle CapEx (`NEW 6 TON PICKUP`) are excluded from `verified_opex_aed`.
7. **Atomic Blue/Green Mart Swap:** `steel_mart` builds `*_next` shadow tables via CTEs and swaps them in one metadata `RENAME TABLE` — keeping `*_prev` for 1-command emergency rollback. Refresh aborts if any `CRITICAL` check in `R01`–`R28` fails.
8. **Partial Reporting Cutoff & Option B Boundary:** `2026-09*` is a 15-day partial month (`is_partial_month = 1`) excluded from full-month MoM/YoY measures. Public `data/processed/` figures are uniformly scaled Option B data; exact raw figures stay strictly inside gitignored `data/raw/` and `data/internal/`.

---

## 4. Day-2 Debugging SQL Playbook

All ready-to-run operational queries live in [`sql/warehouse/06_day2_debugging_queries.sql`](../sql/warehouse/06_day2_debugging_queries.sql):
- **`Q1`:** Latest 10 ETL batch runs, statuses, quarantine counts, and `mart_swapped` flag.
- **`Q2`:** Failed/warning checks for the latest batch (`R01`–`R28`).
- **`Q3`:** Quarantine row distribution by sheet, rule ID, and severity.
- **`Q4`:** `SK = -1` leak audit across all 4 DW fact tables.
- **`Q5`:** SCD Type 2 version history (`dim_counterparty` historical changes).
- **`Q6`:** Physical Stock vs. Open Purchase Order separation audit.
- **`Q7`:** Commented 1-command atomic `mart` rollback (`_prev` → live).

---

## 5. Scaling Triggers — When to Move Beyond MySQL / Power BI Import Mode

| Trigger Signal | Threshold | Recommended Upgrade |
| :--- | :--- | :--- |
| **Fact row volume** | `> 5–10M` rows or Import refresh `> 20 min` | Incremental refresh in Power BI + partition `steel_dw` facts by `year_month` or migrate to **Snowflake** (`sql/snowflake_prep/`) |
| **Source sheet complexity** | `> 3` ERP/bank APIs or daily intraday feeds | Orchestrate via **Airflow / Dagster** + **dbt** models replacing manual Python/SQL runners |
| **Concurrent BI viewers** | `> 50` users or Row-Level Security per branch | **Power BI Pro / Fabric Capacity**, RLS roles on `dim_counterparty` / branch, or DirectLake |
| **Data quality SLA** | Silent drift in upstream Excel headers | Contract tests (Pandera / Great Expectations) + Slack/email webhook on `FAILED_RECON_GATE` |
