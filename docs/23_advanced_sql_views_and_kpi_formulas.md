# Phase 2 — Advanced MySQL Analytical Views, Window Queries & KPI Formula Reference

> **Non-Destructive Extension:** All `18` existing 3NF tables (`1,595` rows, `27` FKs) and all `22` prior queries (`Q01`–`Q16`, `V01`–`V04`) are preserved untouched. This layer adds **`5` reusable SQL views** and **`6` advanced financial queries (`Q17`–`Q22`)** in [`sql/06_advanced_financial_views_and_analytics_mysql.sql`](../sql/06_advanced_financial_views_and_analytics_mysql.sql).

## 1. Reusable Analytical SQL Views

| View Name | Grain | Rows | Business Purpose & Downstream Consumers |
| :--- | :--- | ---: | :--- |
| `vw_monthly_financial_timeseries` | `YYYY-MM` (`2025-03`..`2026-09`) | `18` | Unified monthly revenue (Tax Inv, DN, Export, 5% VAT), procurement (UAE + Import Peg), OpEx pools, `is_complete_month` & `business_regime` flags; feeds Phase 4 Forecasting & Page 12 BI Dashboard |
| `vw_customer_revenue_intelligence` | `party_id` (active buyers) | `50` | `ROW_NUMBER`, `RANK`, `DENSE_RANK`, Pareto cumulative share %, dual-role flag, and 2025 vs 2026 YTD retention cohort |
| `vw_supplier_procurement_intelligence` | `party_id` (active suppliers) | `28` | Domestic stockist vs overseas mill spend, `RANK`/`DENSE_RANK`, and cumulative procurement concentration |
| `vw_product_category_price_trends` | `YYYY-MM x product_category` | `46` | Itemized weighted buy vs sell `AED/MT` unit prices separated from summary-only post-Jan-2026 rows |
| `vw_ar_ap_settlement_and_timing` | Sub-ledger obligation row | `137` | Contractual credit days vs actual `DATEDIFF` settlement lag across 2025 AR & 2025 AP |

## 2. Advanced SQL Techniques Demonstrated (`Q17`–`Q22`)

- **`[Q17]` Monthly Revenue Intelligence:** Multi-CTE pipeline + `LAG()` (prior month) + `LEAD()` (next month) + 3-month rolling `AVG(...) OVER (ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` + `SUM(...) OVER (PARTITION BY calendar_year ...)` YTD running total + complete-month MoM % & matched-month YoY % (automatically masking partial 15-day `2026-09`).
- **`[Q18]` Procurement & Cost Efficiency Ratios:** 3-month rolling procurement & OpEx smoothing + `Procurement-to-Revenue %` and `Verified OpEx-to-Revenue %` with `NULLIF` zero-division protection.
- **`[Q19]` Concentration & HHI Leaderboard:** `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, cumulative Pareto % and squared market-share HHI point contributions across Top 10 Customers & Top 10 Suppliers.
- **`[Q20]` Steel Category Price & Mix Contribution:** Volume-weighted buy vs sell `AED/MT` pricing strictly on itemized tonnage rows + gross line revenue contribution %.
- **`[Q21]` AR Collection & AP Payment Timing:** Contractual credit tenor vs actual settlement lag grouped by posted, unposted `STATUS=1` backlog, PDC in hand, and true open overdue.
- **`[Q22]` Financial Performance & Accounting Guardrail Scorecard:** Computes verified operational ratios (`OpEx/Sales = 3.85%`) while returning explicit `NULL` + audit explanation for company-wide GAAP Gross Profit, Net Profit, and Balance-Sheet Working Capital so incomplete accounting components are never fabricated.

## 3. KPI Formula & Accounting Guardrail Dictionary

| KPI / Ratio | Exact SQL / Analytical Formula | Guardrail & Scope Limitation |
| :--- | :--- | :--- |
| **Net Sales Revenue** | `Dom Tax Invoices + Uninvoiced DNs - Sales CNs + Zero-Rated Exports` | Excludes `5%` UAE Output VAT; `2026-09` covers 15 days only |
| **Gross Sales (Incl. Tax)** | `Net Sales + Net UAE 5% Output VAT` | KSA exports carry `0%` VAT (`Net == Gross`) |
| **Full-Month MoM Growth %** | `100 * (Rev_t - Rev_{t-1}) / NULLIF(Rev_{t-1}, 0)` where `is_complete_month = 1` | Excludes partial `2026-09` from full-month MoM denominator/numerator |
| **Matched-Month YoY Growth %** | `100 * (Rev_{2026,m} - Rev_{2025,m}) / NULLIF(Rev_{2025,m}, 0)` | Valid strictly on overlapping complete months (`May–Aug`) |
| **Verified OpEx-to-Revenue %** | `100 * (Direct Logistics OpEx + SG&A/Payroll/Commissions) / Net Sales` | `3.85%`; excludes pass-through customs cargo base, pickup CapEx & unrecorded rent/depreciation |
| **Procurement-to-Revenue %** | `100 * (Net UAE Purchases + Mill Imports @ 3.6725) / Net Sales` | `125.52%`; exceeds `100%` due to Jan-26 stock snapshot & Jun-26 open POs (never COGS!) |
| **Company-Wide Gross / Net Profit** | `NULL` *(Unavailable)* | Requires opening/closing physical inventory count, full COGS, rent, depreciation & bank fees |

## 4. Live MySQL `26.10.0` vs. SQLite `3.53` Verification Matrix

| View / Query | Rows Returned | Parity Result | Status |
| :--- | ---: | :--- | :---: |
| `vw_monthly_financial_timeseries` | 18 | Exact match (18x23, 0 numeric variances) | **PASS** |
| `vw_customer_revenue_intelligence` | 50 | Exact match (50x16, 0 numeric variances) | **PASS** |
| `vw_supplier_procurement_intelligence` | 28 | Exact match (28x14, 0 numeric variances) | **PASS** |
| `vw_product_category_price_trends` | 46 | Exact match (46x8, 0 numeric variances) | **PASS** |
| `vw_ar_ap_settlement_and_timing` | 137 | Exact match (137x12, 0 numeric variances) | **PASS** |
| `Q17` | 17 | Exact match (17x13, 0 numeric variances) | **PASS** |
| `Q18` | 18 | Exact match (18x14, 0 numeric variances) | **PASS** |
| `Q19` | 20 | Exact match (20x12, 0 numeric variances) | **PASS** |
| `Q20` | 12 | Exact match (12x9, 0 numeric variances) | **PASS** |
| `Q21` | 10 | Exact match (10x8, 0 numeric variances) | **PASS** |
| `Q22` | 6 | Exact match (6x7, 0 numeric variances) | **PASS** |
