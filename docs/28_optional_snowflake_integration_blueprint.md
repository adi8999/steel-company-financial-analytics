# Phase 9 — Optional Snowflake Cloud Warehouse Integration Blueprint

> **Source-of-Truth Policy:** **MySQL 8.0+ / 26.10.0 (`steel_company_analytics`) remains the active primary relational database** for this project. No migration has been performed. This blueprint documents how our ANSI-compatible 3NF tables and Phase 2 analytical views integrate with **Snowflake** in the future without rebuilding a single Python module or BI dashboard model.

---

## 1. Hybrid MySQL -> Snowflake Target Architecture

```mermaid
flowchart LR
    A["Python Phase 1 ETL & Option B Anonymizer (13_advanced_etl_pipeline.py)"] --> B["MySQL 8.0+ Primary Operational Mart (18 Tables, 5 Views)"]
    A -->|"Option B Anonymized CSVs + SHA-256 Manifest"| C["Snowflake Internal Stage (@STG_OPTION_B_NORMALIZED)"]
    C -->|"COPY INTO (ON_ERROR=ABORT)"| D["Snowflake CORE_3NF & ANALYTICS_VIEWS"]
    B <-->|"28-Check Cross-Warehouse Parity Audit"| D
    D --> E["Power BI DirectQuery / Python Forecasting Engine"]
```

---

## 2. Compatible Analytical Tables & Reusable Views

Because [`sql/06_advanced_financial_views_and_analytics_mysql.sql`](../sql/06_advanced_financial_views_and_analytics_mysql.sql) was authored using portable ANSI SQL (`WITH` CTEs, `SUBSTRING(col, 1, 7)`, `COALESCE`, `NULLIF`, `CASE WHEN`, `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`, `LEAD`, `SUM/AVG OVER (ROWS BETWEEN ...)`), all **`18` base tables** and all **`5` analytical views** map 1:1 to Snowflake:

- `CORE_3NF.*` (`18` tables, `1,595` normalized rows)
- `ANALYTICS_VIEWS.VW_MONTHLY_FINANCIAL_TIMESERIES` (`18` monthly rows)
- `ANALYTICS_VIEWS.VW_CUSTOMER_REVENUE_INTELLIGENCE` (`50` buyer rows)
- `ANALYTICS_VIEWS.VW_SUPPLIER_PROCUREMENT_INTELLIGENCE` (`28` supplier rows)
- `ANALYTICS_VIEWS.VW_PRODUCT_CATEGORY_PRICE_TRENDS` (`46` category-month rows)
- `ANALYTICS_VIEWS.VW_AR_AP_SETTLEMENT_AND_TIMING` (`137` sub-ledger rows)

---

## 3. MySQL 8.0+ vs. Snowflake Datatype & SQL Dialect Differences

| Feature / Construct | MySQL 8.0+ (`steel_company_analytics`) | Snowflake Equivalent | Migration Impact |
| :--- | :--- | :--- | :--- |
| Fixed-Point Currency / Tonnage | `DECIMAL(14,2)`, `DECIMAL(14,3)` | `NUMBER(14,2)`, `NUMBER(14,3)` | Exact 1:1 fixed-point precision |
| Boolean / Binary Flags | `TINYINT(1)` (`0` / `1`) | `NUMBER(1,0)` or `BOOLEAN` | Keep `NUMBER(1,0)` for 1:1 CSV parity |
| Auto-Increment Surrogate Keys | `INT AUTO_INCREMENT` | `NUMBER(10,0) IDENTITY` (or explicit CSV ID) | Load explicit deterministic IDs from CSV |
| Unsigned Casts | `CAST(expr AS UNSIGNED)` | `CAST(expr AS INTEGER)` | Single token swap in `vw_monthly_financial_timeseries` |
| Date Difference (Days) | `DATEDIFF(end_date, start_date)` | `DATEDIFF('day', start_date, end_date)` | Argument order reverses in Snowflake (`start, end`) |
| Foreign Key Enforcement | Enforced by `InnoDB` at write time | Informational (`NOT ENFORCED` metadata) | Must run `V03` zero-orphan SQL test post-load! |

---

## 4. Anonymized Sample-Data Loading & Validation Process

1. **Privacy Gate First:** Run `.venv/bin/python scripts/09_final_privacy_and_integrity_audit.py` and `.venv/bin/python scripts/13_advanced_etl_pipeline.py` locally to verify **`0` direct-identifier leaks** and confirm `dataset_hash_manifest.csv` checksums before staging any CSVs. **Never stage `data/raw/` or `data/internal/` to Snowflake.**
2. **Stage & Load (`sql/snowflake_prep/01_snowflake_ddl_and_views_template.sql`):** Upload `data/processed/sql_tables/*.csv` to `@STG_OPTION_B_NORMALIZED` and execute `COPY INTO <table> ... ON_ERROR = 'ABORT_STATEMENT'`.
3. ** Mandatory Post-Load Validation Against MySQL:**
   - **Row-Count Parity (`V01`):** Verify all `18` tables sum to `1,595` rows with `0` per-table variance against MySQL.
   - **Referential & Duplicate Check (`V02`–`V03`):** Because Snowflake does not enforce PK/FK constraints on `COPY INTO`, explicitly execute `V02` (duplicate check) and `V03` (`0` orphan rows across all `27` FK joins).
   - **28-KPI Reconciliation (`scripts/10`):** Compare `VW_MONTHLY_FINANCIAL_TIMESERIES` and `Q01`–`Q22` outputs from Snowflake against `reports/mysql_native_results/*.csv` (`max allowed drift <= AED 0.01`).
