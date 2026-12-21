# Phase 6: Python Exploratory Data Analysis (EDA) Findings

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


**Executed Jupyter Notebook (Deliverable 7):** [01_exploratory_data_analysis.ipynb](../notebooks/01_exploratory_data_analysis.ipynb)  
**EDA Pipeline Scripts:** [06_generate_eda_visuals_and_stats.py](../scripts/06_generate_eda_visuals_and_stats.py) & [06b_build_executed_eda_notebook.py](../scripts/06b_build_executed_eda_notebook.py)  
**High-Resolution Visualizations (`200 DPI`):** `reports/figures/fig01_*.png` – `fig08_*.png`  
**Statistical Output Tables:** `reports/eda_tables/eda_01_*.csv` – `eda_05_*.csv`

---

## 1. Distribution Profiling & Tukey IQR Outlier Summary

| Metric Distribution | `n` | Mean | Median | `75th %` | Max | Mean / Median | Skewness | `1.5 × IQR` Outliers |
| :--- | --: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Domestic Tax Invoices (`AED`) | 106 | `129,057.06` | `75,425.45` | `129,846.60` | `1,568,160.70` | `1.71×` | `+4.43` | 8 |
| Domestic Delivery Notes (`AED`) | 37 | `79,008.45` | `13,041.00` | `33,750.00` | `762,656.92` | `6.06×` | `+3.10` | 5 |
| Export Commercial Invoices (`AED`) | 63 | `108,144.33` | `101,813.68` | `112,700.28` | `267,474.21` | `1.06×` | `+1.95` | 14 |
| Domestic Purchase Bills (`AED`) | 102 | `135,656.90` | `58,903.32` | `150,315.00` | `1,738,612.95` | `2.30×` | `+4.76` | 9 |
| Overseas Import Shipments (`AED` peg) | 17 | `908,762.22` | `829,441.95` | `1,233,263.69` | `3,371,930.66` | `1.10×` | `+2.04` | 1 |
| Domestic Sales Price (`AED/MT`, itemized) | 71 | `2,297.87` | `2,175.00` | `2,500.00` | `3,031.34` | `1.06×` | `+0.80` | **0** |
| Export Sales Price (`AED/MT`, itemized) | 271 | `2,094.25` | `2,047.00` | `2,200.00` | `2,458.58` | `1.02×` | `+1.04` | **0** |
| Domestic Purchase Price (`AED/MT`, itemized) | 81 | `2,153.80` | `2,075.00` | `2,200.00` | `3,031.34` | `1.04×` | `+1.48` | 7 |
| Direct Logistics & Clearing OpEx (`AED`) | 170 | `2,008.37` | `850.00` | `1,862.56` | `49,044.00` | `2.36×` | `+7.67` | 22 |

### Business Meaning
- **Order values are strongly right-skewed while unit steel prices per MT are tightly bounded:** Domestic Tax Invoices (`Skew = +4.43`) and Delivery Notes (`Skew = +3.10`, Mean `6.06×` Median) combine frequent small yard pickups (`AED 6.0k–35k`) with occasional `AED 0.6M–1.57M` stockist bulk transfers. Management KPIs should report **Median Order Value** alongside **Average Order Value** so mega-deals do not distort commercial benchmarks.
- **Physical Truckload Standardization on Exports:** Export invoice values cluster tightly (`Median = AED 86.5k`, `Mean/Median = 1.06×`), driven by standard **`~24–20.2 MT` GCC flatbed trailer payload limits** (typically 2 trailers = `~48–40.5 MT` per Riyadh invoice).

---

## 2. Monthly & Yearly Performance, Channel Pivot & Billing Control Gap

- **Complete Geographic Revenue Inversion (`2025` vs. `2026 YTD`):**
  - **2025 (`AED 7,051,652.09`, 8 months):** `62.91%` Riyadh Exports (`AED 4.44M`) vs. `37.09%` UAE Domestic (`AED 2.62M`).
  - **2026 YTD (`AED 12,715,621.10`, 8.5 months through `2026-09-15`):** `10.66%` Riyadh Exports (`AED 1.35M`, all in Jan 2026; **`AED 0` from Feb–Sep 2026**) vs. **`89.34%` UAE Domestic (`AED 11.36M` net)**.
- **Volatility & Partial-Month Run-Rate:** After peaking at **`AED 4,311,628.14` in March 2026** (`21.8%` of 17-month sales) and dropping `-98.69%` to **`AED 56,488.75` in April 2026**, domestic demand stabilized above `AED 1.0M/month`. Notably, **September 1–15, 2026 (`AED 1,327,480.84` in 15 days)** exceeded full-month August (`AED 1,157,334.82`), pointing to a `~AED 2.6M/month` underlying run-rate.
- **`AED 2.48M` Uninvoiced Delivery Note Exposure:** Every Aug–Sep 2026 domestic dispatch (`37` documents totaling `AED 2,484,815.66` net / `AED 2,609,056.44` gross) sits on **Delivery Notes (`DN`)** with zero Tax Invoices issued after `2026-07`.

---

## 3. Sales vs. Operating Expenses & Cost Reclassification

- **Verified Operating Cost Structure (`AED 761,262.78` = `3.85%` of Net Sales):**
  - **Aggregated Payroll & Salaries (`PAYROLL_POOL`):** `AED 306,000.00` (`40.20%`)
  - **Direct Logistics, Slitting, Customs Duty & Clearing Commission:** `AED 290,208.93` (`38.12%`)
  - **Sales Commissions:** `AED 132,440.20` (`17.40%`)
  - **Admin, Visa, Trade License, Accounting & PRO Typing:** `AED 32,613.65` (`4.28%`)
- **Accounting Boundary Note:** Unadjusted `Services + Expenses` (`AED 2,650,202.85`) would overstate OpEx by **`3.48×`** without excluding **`AED 1,775,465.07`** of pass-through import cargo valuation base and **`AED 113,475.00`** of 6-ton pickup truck CapEx. Conversely, office/yard rent, depreciation, and bank charges are not recorded in the workbook.
- **Cash Commission Lag:** April 2026 OpEx (`AED 104,347`) exceeded April sales (`AED 56,488`) because `AED 97,538` of commissions earned on March's `AED 4.31M` peak were disbursed in April.

---

## 4. Counterparty Concentration (`Gini` & `HHI`) and Bilateral Trading

- **Customer Concentration (`49` net-positive buyers, `Gini = 0.708`, `HHI = 776.0`):** Top 2 customers = **`30.38%` (`AED 6.01M`)**; Top 5 = **`53.88%` (`AED 10.65M`)**; Top 12 = **`79.21%` (`AED 15.66M`)**.
- **Supplier Concentration (`27` steel suppliers, `Gini = 0.736`, `HHI = 1,305.4`):** Top 5 suppliers (`3` Chinese mills + `2` Dubai traders) = **`76.59%` (`AED 18.82M`)** of total `AED 24.81M` steel spend.
- **Dual-Role Inter-Trader Network:** `8` active customers are also steel suppliers (`is_dual_role_trader = 1`), generating **`39.64%` (`AED 7,835,602.82`)** of total net sales — led by `PARTY_006` (`AED 3.30M` sales vs. `AED 3.72M` purchases).

---

## 5. Matched Physical Deal Spreads vs. Bulk Inventory Accumulation

- **Why `Sales − Purchases` (`-AED 5.05M`) is Inventory Growth, Not Operating Loss:** **`75.10%` (`AED 9,861,385.91` across `4,393.803 MT`)** of overseas mill imports were tagged `IN STOCK JAN-26` (`AED 5.81M`) or `OPEN_ORDER` (`AED 4.05M`).
- **True Physical Unit Margin (`+7.40%` / `+AED 152.85/MT` across `32` Matched Back-to-Back Lots):** Pairing exact-tonnage itemized domestic purchases (`AED 1,087,825.71` across `461.036 MT`) with their matched resales (`AED 1,174,820.95`) proves positive gross trading spreads of **`+AED 86,995.24` (`7.40%`)** — ranging from `9.4%–17.2%` on slitted HR Coil and Chequered Sheet down to `1.8%–5.8%` on high-volume GI Coil / HR Sheet turns.

---

## 6. Forensic Catalog of Unusual Transactions

1. **Mega-Order Outliers (`Z >= +2.5`, `> AED 476.8k`):** `6` documents (`INV/044` at `AED 1.33M`, `INV/060` at `AED 0.94M`, `INV/040` at `AED 796.4k`, `SAL_INV_006` at `AED 761.6k`, `DN/0111` at `AED 623.9k`, `SAL_DN_036` at `AED 492.1k`), concentrated in `PARTY_006`, `PARTY_009`, and `PARTY_055`.
2. **Reused Delivery Note Sequence Number (`SAL_DN_034`):** Used on two distinct dates for `PARTY_055` (`AED 156,108.38` on `2026-09` and `AED 492,150.00` on `2026-09`, combined `AED 648,258.38`).
3. **Delayed 100% Credit Note Reversals (`CN PRIME`):** `INV/045` (`2026-04`, `AED 31,803`) and `INV/055` (`2026-04`, `AED 21,185`) billed to `PARTY_037` were reversed 100% three months later in July 2026 alongside `INV/082` (`AED 83,725`).
4. **Zero-Margin Pass-Through Accommodation Sale (`SAL_INV_040`):** `3` `Tubes & Hollow Sections` lines (`AED 16,519.75`) bought and resold on `2026-01` at **`0.00%` markup**.
5. **High Return-Rate Domestic Supplier (`PARTY_003`):** **`8.12%` purchase credit-note return rate** (`AED 61,505.49` returned out of `AED 757,910.57`) vs. `< 0.8%` on all other suppliers.
6. **2025 AR Posting Backlog (`AED 806,982.14`):** `50.8%` of apparent uncollected 2025 AR is already flagged `STATUS = 1` collected/cheque-received without a posted cash figure.
7. **Cash-Basis Payroll Double-Hit (`Feb 2026 = AED 53,550`, `Apr 2026 = AED 0`):** Two monthly payroll runs landed in Feb 2026 and zero in Apr 2026 due to payment-date recording.

---

## 7. Visualization Gallery Index

1. [fig01_transaction_distributions_and_outliers.png](../reports/figures/fig01_transaction_distributions_and_outliers.png)
2. [fig02_monthly_yearly_revenue_and_regime_shift.png](../reports/figures/fig02_monthly_yearly_revenue_and_regime_shift.png)
3. [fig03_sales_vs_operating_expenses_and_reclassification.png](../reports/figures/fig03_sales_vs_operating_expenses_and_reclassification.png)
4. [fig04_customer_and_supplier_pareto_concentration.png](../reports/figures/fig04_customer_and_supplier_pareto_concentration.png)
5. [fig05_procurement_waves_and_inventory_disposition.png](../reports/figures/fig05_procurement_waves_and_inventory_disposition.png)
6. [fig06_back_to_back_trading_spreads_and_product_pricing.png](../reports/figures/fig06_back_to_back_trading_spreads_and_product_pricing.png)
7. [fig07_working_capital_ar_ap_reconciliation.png](../reports/figures/fig07_working_capital_ar_ap_reconciliation.png)
8. [fig08_unusual_transactions_and_anomaly_catalog.png](../reports/figures/fig08_unusual_transactions_and_anomaly_catalog.png)
