# Phase 3 — Advanced Time-Series EDA, Structural Breaks & Forecasting Feasibility Report

> **Executed Notebook:** [`notebooks/02_time_series_eda_and_structural_breaks.ipynb`](../notebooks/02_time_series_eda_and_structural_breaks.ipynb)  
> **Diagnostic Figure:** [`reports/figures/fig09_timeseries_structural_breaks_and_acf.png`](../reports/figures/fig09_timeseries_structural_breaks_and_acf.png)  
> **Diagnostic Table:** [`reports/eda_tables/phase3_timeseries_diagnostics.csv`](../reports/eda_tables/phase3_timeseries_diagnostics.csv)

## 1. Time-Series Continuity & Period Completeness

- **Zero Missing Months:** Across the `18`-month analytical spine (`2025-04` through `2026-09`) in `vw_monthly_financial_timeseries`, **`0` calendar months are missing**.
- **Pre-Revenue Setup (`2025-04`):** Records initial administrative/setup OpEx (`AED 6,745.60` Option B) prior to first commercial steel billing in `2025-05`.
- **Partial Cutoff Month (`2026-09`, 15 days only):** Flagged `is_complete_month = 0`. Although 15-day September sales (`AED 1,327,480.83` Option B) already exceeded full-month August (`AED 1,157,334.83`), September expenses had not yet been posted (`AED 0.00`) and half-month totals cannot be mixed with 30-day months during statistical model fitting. **Rule:** All forecasting models train exclusively on complete calendar months (`is_complete_month = 1`, through `2026-08`), using `2026-09*` strictly as an out-of-sample 15-day run-rate check.

## 2. Summary Statistical Diagnostics (Complete Months Only)

| Series | Window | `n` | Mean (AED) | Median (AED) | Std Dev (AED) | CV | Skew | ACF(1) | OLS Slope/Mo | Trend `p` |
| :--- | :---: | --: | ---: | ---: | ---: | --: | ---: | ---: | ---: | ---: |
| **Total Net Sales Revenue** | `2025-05..2026-08` | 16 | 1,152,487.02 | 916,668.73 | 1,260,391.04 | 1.09 | 1.56 | -0.026 | +79,829.10 | 0.2564 |
| **UAE Domestic Net Sales** | `2025-05..2026-08` | 16 | 790,541.46 | 419,040.54 | 1,084,060.23 | 1.37 | 2.52 | -0.044 | +98,993.17 | 0.0924 |
| **KSA Export Sales (Zero-Rated)** | `2025-05..2026-08` | 16 | 361,945.56 | 0.00 | 668,504.81 | 1.85 | 1.81 | 0.405 | -19,164.07 | 0.6143 |
| **Total Steel Procurement** | `2025-05..2026-08` | 16 | 1,457,412.30 | 1,260,716.53 | 1,333,791.91 | 0.92 | 0.94 | -0.188 | +77,931.71 | 0.2968 |
| **Verified Operating Expenses** | `2025-04..2026-08` | 17 | 44,780.17 | 43,545.11 | 33,261.00 | 0.74 | 0.25 | 0.769 | +3,400.78 | 0.0339 |

## 3. Documented Structural Breaks & Operational Dynamics

1. **February 2026 KSA Overland Export Halt (Permanent Regime Shift):** Zero-rated exports to Riyadh averaged `AED 643,458.77/month` across `2025-05`–`2026-01` (`9` active months), then dropped to **`AED 0.00`** across every subsequent month (`2026-02`–`2026-09*`). Any forecasting model that ignores this regime break and extrapolates 2025 export levels into late 2026 would severely overstate export revenue.
2. **UAE Domestic Wholesale Expansion & Aug–Sep 2026 Delivery Note Shift:** Complete-month UAE domestic net sales rose **`3.69x`** from `AED 372,621.84/month` (`May 2025–Jan 2026`) to `AED 1,376,400.51/month` (`Feb–Aug 2026`). In `2026-08` and `2026-09*`, `100%` of domestic dispatches (`37` documents, `AED 2.48M` Option B net) were recorded on uninvoiced Delivery Notes (`SAL_DN`); including `SAL_DN` inside `vw_monthly_financial_timeseries` preserves true operational revenue continuity while surfacing the VAT billing control gap.
3. **March 2026 Mega-Deal Spike & Lag-1 Commission Proof:** March 2026 (`AED 4.31M` Option B) represents a genuine wholesale deal cluster (not a data error), followed by an April 2026 order air-pocket (`AED 56.5k`) and a 1-month lagged commission payout (`Lag-1 Pearson r = 0.653, p = 0.0083` vs. same-month `Lag-0 r = -0.221`).

## 4. Forecasting Feasibility Matrix & Methodological Guardrails

- **Supported Primary Horizons:** **3-Month and 6-Month forecasts** across `Total Net Sales Revenue`, `UAE Domestic Net Sales`, `KSA Export Sales` (regime-aware baseline), `Total Steel Procurement`, and `Verified Operating Expenses`. A **12-Month horizon** is reported only as a wide-interval illustrative planning projection with explicit sample-size warnings (`n = 16` complete revenue months).
- **Seasonality Gate (`m = 12` Excluded):** Standard annual seasonal models (`Seasonal Naive m=12`, `Holt-Winters m=12`) mathematically require at least `24` complete monthly observations (`2` full seasonal cycles) to initialize seasonal indices. With `16–17` complete months, forcing `m = 12` causes severe overfitting; we evaluate `Quarterly Lag-3 Naive (m=3)` and `Holt-Winters (m=4)` only as empirical benchmarks in backtesting and verify whether simpler level/damped-smoothing models dominate.
- **Accounting Prohibitions Enforced:** Net Profit, Gross Profit, and Complete Cash Flow are **not forecast** because opening/closing physical stock counts, post-Jan-2026 line-level COGS, 2026 AR/AP cash sub-ledgers, rent, and depreciation are absent from the source workbook.
