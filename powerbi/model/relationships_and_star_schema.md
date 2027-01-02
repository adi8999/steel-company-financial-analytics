# Power BI Import-Mode Star Schema & Relationship Contract

Connect Power BI Desktop (`.pbip` project mode) to **`steel_dw`** (7-table Star Schema + `dw_config_rules`) and **`steel_mart.vw_etl_dq_status_strip`**.

## 1. Exact Relationships (Single-Direction `1:*` Only)

| From Table (One Side) | Key Column | To Table (Many Side) | Key Column | Active? | Filter Direction |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `dim_calendar` | `date_sk` | `fact_sales_unified` | `date_sk` | Yes | Single (`dim` → `fact`) |
| `dim_calendar` | `date_sk` | `fact_procurement_unified` | `date_sk` | Yes | Single (`dim` → `fact`) |
| `dim_calendar` | `date_sk` | `fact_expenses_unified` | `date_sk` | Yes | Single (`dim` → `fact`) |
| `dim_calendar` | `date_sk` | `fact_payments_and_balances` | `date_sk` | Yes | Single (`dim` → `fact`) |
| `dim_calendar` | `date_sk` | `fact_payments_and_balances` | `due_date_sk` | No (`USERELATIONSHIP`) | Single (`dim` → `fact`) |
| `dim_counterparty` | `counterparty_sk` | `fact_sales_unified` | `counterparty_sk` | Yes | Single (`dim` → `fact`) |
| `dim_counterparty` | `counterparty_sk` | `fact_procurement_unified` | `counterparty_sk` | Yes | Single (`dim` → `fact`) |
| `dim_counterparty` | `counterparty_sk` | `fact_expenses_unified` | `counterparty_sk` | Yes | Single (`dim` → `fact`) |
| `dim_counterparty` | `counterparty_sk` | `fact_payments_and_balances` | `counterparty_sk` | Yes | Single (`dim` → `fact`) |
| `dim_product_category` | `product_sk` | `fact_sales_unified` | `product_sk` | Yes | Single (`dim` → `fact`) |
| `dim_product_category` | `product_sk` | `fact_procurement_unified` | `product_sk` | Yes | Single (`dim` → `fact`) |

## 2. Mandatory Model Settings
1. **Mark `dim_calendar` as Date Table** using `calendar_date` (filter out `date_sk = -1` from visual time-axis slicers while keeping `date_sk = -1` in the model so joins never drop rows!).
2. **SCD Type 2 Filtering:** Default report-level page filters may keep `dim_counterparty[is_current] = 1` for current rollups, while historical point-in-time analysis joins fact rows directly on `counterparty_sk` / `product_sk`.
3. **Measure Home Table:** Store all **49 DAX measures** (`powerbi/dax/49_measures_structured.dax`) inside a dedicated empty `_Measures` table organized into Display Folders `01`–`06`.
4. **Data Types:** Ensure all monetary columns import as **Fixed Decimal Number** (`Currency`, `4` dp internally, displayed `AED #,##0.00`); `qty_mt` as Decimal (`3` dp). Never convert monetary columns to floating-point.
5. **`.pbip` Source Control:** Save Power BI projects in `.pbip` (TMDL + PBIR JSON) format so DAX diffs, visual layouts, and theme changes stay reviewable in Git.
