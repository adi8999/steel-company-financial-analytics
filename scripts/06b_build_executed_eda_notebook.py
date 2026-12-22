"""
Phase 6B - Build & Execute Portfolio Jupyter Notebook (`notebooks/01_exploratory_data_analysis.ipynb`)
======================================================================================================
Constructs Deliverable 7 using `nbformat` v4 with full inline Pandas, NumPy, Matplotlib, and Seaborn
analysis and visualization code. Executes every Python code cell live in an isolated namespace, hooks
`plt.show()` to capture real inline base64 `image/png` figures alongside `stdout` and HTML DataFrames,
and validates the resulting `.ipynb` schema with `nbformat.validate()`.

Run with project venv:
    .venv/bin/python scripts/06b_build_executed_eda_notebook.py
"""

import base64
import contextlib
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nbformat
import pandas as pd
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook, new_output

NB_PATH = Path("notebooks/01_exploratory_data_analysis.ipynb")
NB_PATH.parent.mkdir(parents=True, exist_ok=True)


CELLS_SPEC: list[tuple[str, str]] = [
    ("md", """# End-to-End Steel Company Business & Financial Performance Analytics
## Phase 6 — Python Exploratory Data Analysis (Deliverable 7)

**Objective:** Explore transaction distributions, statistical outliers, monthly and yearly revenue dynamics, operating cost structures, customer/supplier concentration (Pareto, Gini, HHI), physical steel trading spreads, working-capital sub-ledgers, and unusual transactions using **Pandas, NumPy, Matplotlib, and Seaborn**.

### Governance & Accounting Guardrails
1. **Confidentiality Preserved:** Every counterparty, payroll entry, tax ID, and cheque reference uses deterministic anonymized tokens (`PARTY_001`..`PARTY_097`, `PAYROLL_POOL`, `CHQ_xxx`). Individual employee salaries are strictly aggregated under `Payroll & Salaries`.
2. **Accounting Integrity:** We never treat `Total Sales − Total Purchases` as Gross or Net Profit because **`AED 5.82M` (`2,603.65 MT`, Option B generalized)** of overseas mill imports remained tagged `IN STOCK JAN-26`, **`AED 4.05M` (`1,790.15 MT`, Option B generalized)** sat in unreceived open June 2026 purchase orders, and warehouse rent, depreciation, and bank/FX charges are outside the workbook. Instead, we evaluate physical unit margins only on **matched back-to-back physical lots** where exact purchase and sale weights/specifications align."""),

    ("code", """from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

# Resolve project root whether notebook is run from repo root or `notebooks/`
PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
SQL_TABLES_DIR = PROJECT_ROOT / "data" / "processed" / "sql_tables"
SQL_RESULTS_DIR = PROJECT_ROOT / "reports" / "sql_results"
EDA_TABLES_DIR = PROJECT_ROOT / "reports" / "eda_tables"

USD_TO_AED = 3.6725
PALETTE = {
    "navy": "#0F172A", "blue": "#0284C7", "teal": "#0D9488", "amber": "#D97706",
    "crimson": "#DC2626", "indigo": "#4F46E5", "slate": "#64748B", "emerald": "#059669",
}
sns.set_theme(style="whitegrid", context="notebook")
pd.set_option("display.max_columns", 20, "display.width", 140, "display.float_format", "{:,.2f}".format)

def fmt_aed(x, pos=None):
    return f"{x/1e6:.1f}M" if abs(x) >= 1e6 else (f"{x/1e3:.0f}k" if abs(x) >= 1e3 else f"{x:.0f}")

# Load normalized 3NF cleaned datasets
dim_parties = pd.read_csv(SQL_TABLES_DIR / "dim_counterparties.csv")
sal_docs    = pd.read_csv(SQL_TABLES_DIR / "domestic_sales_documents.csv")
sal_lines   = pd.read_csv(SQL_TABLES_DIR / "domestic_sales_lines.csv")
sal_cns     = pd.read_csv(SQL_TABLES_DIR / "sales_credit_notes.csv")
exp_docs    = pd.read_csv(SQL_TABLES_DIR / "export_invoices.csv")
exp_lines   = pd.read_csv(SQL_TABLES_DIR / "export_lines.csv")
pur_docs    = pd.read_csv(SQL_TABLES_DIR / "purchase_invoices.csv")
pur_lines   = pd.read_csv(SQL_TABLES_DIR / "purchase_lines.csv")
pur_cns     = pd.read_csv(SQL_TABLES_DIR / "purchase_credit_notes.csv")
imp_ships   = pd.read_csv(SQL_TABLES_DIR / "import_shipments.csv")
imp_pays    = pd.read_csv(SQL_TABLES_DIR / "import_payments.csv")
srv_lines   = pd.read_csv(SQL_TABLES_DIR / "service_lines.csv")
expn        = pd.read_csv(SQL_TABLES_DIR / "operating_expenses.csv")
ar_2025     = pd.read_csv(SQL_TABLES_DIR / "receivables_2025.csv")
ap_2025     = pd.read_csv(SQL_TABLES_DIR / "payables_2025.csv")

print(f"Loaded {len(dim_parties)} canonical counterparties across 15 analytical tables.")
print(f"Active Revenue Documents: {len(sal_docs)} Domestic (106 Tax Inv + 37 DN) + {len(exp_docs)} KSA Export = {len(sal_docs)+len(exp_docs)} docs")"""),

    ("md", """---
## 1. Exploring Distributions, Skewness & IQR Statistical Outliers

In B2B wholesale steel trading, order values rarely follow a symmetrical normal distribution: a single structural fabrication or stockist lot can exceed `AED 1.0M`, while a spot retail pickup of 2 sheets or tubes may be under `AED 5,000`.

Below we compute **NumPy** percentiles (`25th`, `50th / median`, `75th`), the **Mean-to-Median Ratio**, **Pearson Skewness**, and Tukey's **Interquartile Range (`IQR = Q3 − Q1`) upper fence (`Q3 + 1.5 × IQR`)**, and plot a 4-panel distribution grid with **Seaborn** and **Matplotlib**."""),

    ("code", """# Compute distribution & Tukey IQR outlier metrics directly from cleaned tables
dist_inputs = [
    ("Domestic Tax Invoices (Doc Net AED)", sal_docs.loc[sal_docs["document_type"] == "TAX_INVOICE", "doc_net_aed"]),
    ("Domestic Delivery Notes (Doc Net AED)", sal_docs.loc[sal_docs["document_type"] == "DELIVERY_NOTE", "doc_net_aed"]),
    ("Export Commercial Invoices (Doc Net AED)", exp_docs["invoice_net_aed"]),
    ("Domestic Purchase Invoices (Doc Net AED)", pur_docs["invoice_net_aed"]),
    ("Overseas Import Shipments (CIF AED Peg)", imp_ships["inv_value_aed_peg"]),
    ("Domestic Sales Price (AED/MT, Itemized)", sal_lines["effective_price_per_mt_aed"].dropna()),
    ("Export Sales Price (AED/MT, Itemized)", exp_lines["effective_price_per_mt_aed"].dropna()),
    ("Domestic Purchase Price (AED/MT, Itemized)", pur_lines["effective_price_per_mt_aed"].dropna()),
]
dist_rows = []
for label, series in dist_inputs:
    s = pd.to_numeric(series, errors="coerce").dropna()
    q1, med, q3 = np.percentile(s, [25, 50, 75])
    fence = q3 + 1.5 * (q3 - q1)
    dist_rows.append({
        "metric_distribution": label, "n": len(s), "mean": round(s.mean(), 2),
        "median": round(med, 2), "p75": round(q3, 2), "max": round(s.max(), 2),
        "mean_to_median": round(s.mean() / med, 2), "skewness": round(s.skew(), 2),
        "iqr_outliers": int(((s > fence) | (s < q1 - 1.5 * (q3 - q1))).sum()),
    })
df_dist = pd.DataFrame(dist_rows)

fig, axes = plt.subplots(2, 2, figsize=(14, 9.5))
fig.suptitle("Figure 1: Order Value, Unit Steel Price (AED/MT), Tonnage & Credit-Term Distributions",
             fontsize=13.5, fontweight="bold", y=0.98)

# 1A: Log-scale order value boxplots
doc_frames = pd.concat([
    pd.DataFrame({"Channel": "UAE Tax Invoice (n=106)", "Net_AED": sal_docs.loc[sal_docs["document_type"] == "TAX_INVOICE", "doc_net_aed"]}),
    pd.DataFrame({"Channel": "UAE Delivery Note (n=37)", "Net_AED": sal_docs.loc[sal_docs["document_type"] == "DELIVERY_NOTE", "doc_net_aed"]}),
    pd.DataFrame({"Channel": "KSA Export Invoice (n=63)", "Net_AED": exp_docs["invoice_net_aed"]}),
    pd.DataFrame({"Channel": "UAE Purchase Bill (n=102)", "Net_AED": pur_docs["invoice_net_aed"]}),
], ignore_index=True)
sns.boxplot(data=doc_frames, x="Net_AED", y="Channel", hue="Channel", legend=False, ax=axes[0, 0],
            palette=[PALETTE["blue"], PALETTE["amber"], PALETTE["teal"], PALETTE["indigo"]], width=0.55)
axes[0, 0].set_xscale("log")
axes[0, 0].xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
axes[0, 0].set_title("1A. Document Net Value Distribution (Log Scale, AED)")
axes[0, 0].set_ylabel("")

# 1B: Unit price AED/MT across major steel categories
price_df = pd.concat([
    sal_lines.loc[sal_lines["qty_mt_clean"] > 0, ["product_category", "effective_price_per_mt_aed"]].assign(Stream="UAE Domestic"),
    exp_lines.loc[exp_lines["qty_mt_clean"] > 0, ["product_category", "effective_price_per_mt_aed"]].assign(Stream="KSA Export"),
    pur_lines.loc[pur_lines["qty_mt"] > 0, ["product_category", "effective_price_per_mt_aed"]].assign(Stream="UAE Purchase"),
])
top_cats = ["Hot-Rolled (HR) Sheet", "Hot-Rolled (HR) Coil & Slit", "Galvanized (GI) Coil & Slit",
            "Hot-Rolled Chequered Sheet", "Mild Steel (MS) Sheet", "Structural Beams & Angles"]
sns.boxplot(data=price_df[price_df["product_category"].isin(top_cats)],
            x="effective_price_per_mt_aed", y="product_category", hue="Stream",
            palette=[PALETTE["blue"], PALETTE["teal"], PALETTE["slate"]], ax=axes[0, 1], fliersize=3)
axes[0, 1].set_title("1B. Unit Steel Price (AED / MT) by Category & Stream")
axes[0, 1].set_ylabel("")

# 1C: Export trailer tonnage distribution
sns.histplot(exp_lines["qty_mt_clean"], bins=24, kde=True, color=PALETTE["teal"], ax=axes[1, 0], edgecolor="white")
axes[1, 0].axvline(25.0, color=PALETTE["crimson"], linestyle="--", lw=1.5, label="~24-25 MT GCC Trailer Payload")
axes[1, 0].set_title("1C. KSA Export Line Tonnage (n=271; Bimodal Truckload Peak)")
axes[1, 0].legend()

# 1D: 2025 AR vs AP credit terms
terms_df = pd.concat([
    pd.DataFrame({"Ledger": "2025 Customer AR", "Credit_Days": ar_2025["payment_terms_days"]}),
    pd.DataFrame({"Ledger": "2025 Supplier PDC AP", "Credit_Days": ap_2025["pdc_credit_days"]}),
])
sns.histplot(data=terms_df, x="Credit_Days", hue="Ledger", multiple="dodge",
             bins=[-5, 5, 20, 35, 50, 70, 95], shrink=0.8, palette=[PALETTE["blue"], PALETTE["amber"]], ax=axes[1, 1])
axes[1, 1].set_title("1D. Agreed Credit / PDC Tenor: 2025 AR vs. 2025 AP (Days)")

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.show()
df_dist"""),

    ("md", """### Business Meaning of Finding 1 (Distributions & Outliers — Option B Generalized)
- **Extreme Right-Skewness in Domestic Billing (`Skewness = 4.43` on Tax Invoices, `3.10` on Delivery Notes):**
  - The *average* UAE Tax Invoice is **`AED 109,698`**, which is **`1.71×` the median (`AED 64,112`)** because `8` high-value stockist invoices above the `AED 228.1k` IQR fence (up to **`AED 1,332,937`**) pull the mean upward.
  - On Aug–Sep 2026 **Delivery Notes**, the skew is even sharper (**Mean `AED 67,157` = `6.06×` Median `AED 11,085`**): most DNs are small local pickups, punctuated by `5` bulk dispatches up to `AED 648.3k`. **Management takeaway:** Report *"Median Order Size"* alongside *"Average Order Value (AOV)"* so mega-deals do not mask small-ticket operational workload.
- **Standardized Cross-Border Truckload Economics (`KSA Export Median = AED 86,542`, `Mean/Median = 1.06×`):**
  - Unlike domestic orders, KSA Export invoices cluster tightly around **`AED 77.1k–95.8k`** (two standardized GCC flatbed trailers per commercial invoice, visible as the secondary `24–25 MT` physical payload peak in Panel 1C).
- **Tight Unit Steel Pricing (`0` IQR Outliers on Cleaned Domestic & Export `AED/MT`):**
  - After correcting the raw spreadsheet's decimal typo on Row 32 (`90.040 -> 9.040 MT`), **zero unit-price outliers** breach the `1.5 × IQR` fence on either Domestic Sales (`AED 2,036–3,181/MT`) or KSA Exports (`AED 1,986–2,580/MT`), confirming strong market pricing discipline across steel grades."""),

    ("md", """---
## 2. Monthly & Yearly Performance, Export Halt & Billing Regime Shift

Next, we examine the company's 17-month top-line trajectory (`May 2025 – Sep 15, 2026`), comparing **2025 (`8` active months)** against **2026 YTD (`8.5` months)** and overlaying a 3-month rolling average."""),

    ("code", """q02 = pd.read_csv(SQL_RESULTS_DIR / "q02_monthly_yearly_sales_trends_with_mom_growth_ytd_running.csv")
q02["rolling_3m_aed"] = q02["total_net_revenue_aed"].rolling(3, min_periods=1).mean()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.8), gridspec_kw={"width_ratios": [2.4, 1]})
fig.suptitle("Figure 2: Monthly & Yearly Net Revenue Performance, Export Halt & Billing Regime Shift",
             fontsize=13.5, fontweight="bold", y=0.98)

x = np.arange(len(q02))
dom_net_inv = q02["domestic_invoice_aed"] - q02["sales_returns_cn_aed"]
ax1.bar(x, dom_net_inv, label="UAE Tax Invoices (Net of CN)", color=PALETTE["blue"], width=0.68)
ax1.bar(x, q02["domestic_delivery_note_aed"], bottom=dom_net_inv,
        label="UAE Delivery Notes (Uninvoiced Aug-Sep 26)", color=PALETTE["amber"], width=0.68)
ax1.bar(x, q02["export_revenue_aed"], bottom=dom_net_inv + q02["domestic_delivery_note_aed"],
        label="KSA Exports (Zero-Rated 0% VAT)", color=PALETTE["teal"], width=0.68)
ax1.plot(x, q02["rolling_3m_aed"], color=PALETTE["navy"], marker="o", lw=2, markersize=4.5, label="3-Month Rolling Avg")

ax1.set_xticks(x)
ax1.set_xticklabels(q02["sales_month"], rotation=45, ha="right")
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax1.set_ylim(0, 5600000)
ax1.set_title("2A. Monthly Net Revenue by Channel (May 2025 – Sep 15, 2026)")
ax1.set_ylabel("Net Revenue (AED)")
ax1.legend(loc="upper left")

yr = q02.groupby("sales_year", as_index=False).agg(
    dom_inv=("domestic_invoice_aed", "sum"), cn=("sales_returns_cn_aed", "sum"),
    dom_dn=("domestic_delivery_note_aed", "sum"), exp=("export_revenue_aed", "sum"),
    tot=("total_net_revenue_aed", "sum"),
)
yr["dom_inv_net"] = yr["dom_inv"] - yr["cn"]
yx = np.arange(len(yr))
ax2.bar(yx, yr["dom_inv_net"], width=0.5, color=PALETTE["blue"])
ax2.bar(yx, yr["dom_dn"], width=0.5, bottom=yr["dom_inv_net"], color=PALETTE["amber"])
ax2.bar(yx, yr["exp"], width=0.5, bottom=yr["dom_inv_net"] + yr["dom_dn"], color=PALETTE["teal"])
for i, r in yr.iterrows():
    ax2.text(i, r["tot"] + 300000, f"AED {r['tot']/1e6:.2f}M", ha="center", fontweight="bold")
ax2.set_xticks(yx)
ax2.set_xticklabels(["2025 (8m)", "2026 YTD (8.5m)"])
ax2.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax2.set_ylim(0, 17000000)
ax2.set_title("2B. Annual Channel Mix Pivot")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()
q02[["sales_month", "active_billing_docs", "net_domestic_revenue_aed", "export_revenue_aed", "total_net_revenue_aed", "mom_growth_pct", "period_completeness_flag"]]"""),

    ("md", """### Business Meaning of Finding 2 (Monthly & Yearly Performance — Option B Generalized)
1. **Structural Pivot from KSA Exports to UAE Domestic Wholesale:** In **2025 (`AED 7.05M`)**, zero-rated overland exports to Riyadh generated **`62.91%` (`AED 4.44M`)** of company revenue. Following **`AED 1.35M`** of exports in Jan 2026, export shipments stopped completely (`AED 0` from Feb–Sep 2026), while UAE domestic net revenue expanded **`4.34×`** from `AED 2.62M` (2025) to **`AED 11.36M`** (2026 YTD, **`89.34%`** of 2026 revenue).
2. **Lumpy Deal Concentration (`Mar 2026 Peak = AED 4.31M` vs. `Apr 2026 Dip = AED 56.5k`):** March 2026 delivered **`21.8%`** of lifetime company sales in a single month, immediately followed by a `-98.69%` MoM air-pocket in April (`AED 56,489`) before rebounding to `AED 1.0M–1.6M/month`.
3. **Strong Run-Rate in Partial September 2026 — Paired With a `AED 2.48M` Invoicing Control Gap:** Even though September 2026 contains only **15 days** (`AED 1,327,480.83`), it already surpassed full-month August (`AED 1,157,334.83`), implying a strong run-rate. However, **100% of Aug–Sep 2026 domestic sales (`37` documents, `AED 2,484,815.66` net / `AED 2,609,056.44` gross)** remain on **Delivery Notes (`DN`)** without formal UAE VAT Tax Invoices."""),

    ("md", """---
## 3. Comparing Sales vs. Operating Expenses & Forensic Cost Reclassification

Here we compare monthly Net Revenue against verified Operating Expenses and visualize why separating `Services` into Direct Logistics/Clearing OpEx (`AED 290.2k`), Pass-Through Customs Cargo Principal (`AED 1.78M`), and Vehicle CapEx (`AED 113.5k`) prevented a `3.48×` expense distortion *(Option B generalized portfolio figures)*."""),

    ("code", """rev_opex = pd.read_csv(EDA_TABLES_DIR / "eda_02_monthly_revenue_vs_opex.csv")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.6), gridspec_kw={"width_ratios": [1.65, 1.15]})
fig.suptitle("Figure 3: Monthly Operating Cost Composition vs. Forensic Services/Expenses Reclassification",
             fontsize=13.5, fontweight="bold", y=0.98)

mx = np.arange(len(rev_opex))
b1 = rev_opex["payroll_salaries_aed"]
b2 = rev_opex["direct_logistics_clearing_opex_aed"]
b3 = rev_opex["sales_commissions_aed"]
b4 = rev_opex["admin_regulatory_pro_aed"]
total_opex_val = rev_opex["total_true_opex_aed"].sum()
ax1.bar(mx, b1, label=f"Aggregated Payroll & Salaries (AED {b1.sum()/1e3:.1f}k)", color=PALETTE["indigo"], width=0.68)
ax1.bar(mx, b2, bottom=b1, label=f"Direct Logistics, Slitting & Clearing (AED {b2.sum()/1e3:.1f}k)", color=PALETTE["teal"], width=0.68)
ax1.bar(mx, b3, bottom=b1 + b2, label=f"Sales Commissions (AED {b3.sum()/1e3:.1f}k)", color=PALETTE["amber"], width=0.68)
ax1.bar(mx, b4, bottom=b1 + b2 + b3, label=f"Admin, Visa, License & PRO (AED {b4.sum()/1e3:.1f}k)", color=PALETTE["slate"], width=0.68)
ax1.set_xticks(mx)
ax1.set_xticklabels(rev_opex["month"], rotation=45, ha="right")
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax1.set_title(f"3A. Monthly Verified Operating Expenses by Pool (Total = AED {total_opex_val/1e3:.1f}k)")
ax1.legend(loc="upper left")

labels = ["Raw Unadjusted\\n(Services+Expenses)", "Excluded:\\nCargo Base", "Excluded:\\nPickup CapEx", "Verified True OpEx\\n(3.85% of Sales)"]
vals = [
    srv_lines["raw_net_amount_aed"].sum() + expn["amount_aed"].sum(),
    srv_lines["passthrough_cargo_base_aed"].sum(),
    srv_lines["capex_net_aed"].sum(),
    total_opex_val,
]
cols = [PALETTE["slate"], PALETTE["crimson"], PALETTE["amber"], PALETTE["emerald"]]
bars = ax2.bar(np.arange(4), vals, color=cols, width=0.55)
for b, v in zip(bars, vals):
    ax2.text(b.get_x() + b.get_width()/2, v + 55000, f"AED {v/1e6:.2f}M" if v >= 1e6 else f"AED {v/1e3:.1f}k",
             ha="center", fontweight="bold", fontsize=8.5)
ax2.set_xticks(np.arange(4))
ax2.set_xticklabels(labels, fontsize=8.5)
ax2.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax2.set_ylim(0, max(vals) * 1.16)
ax2.set_title("3B. Forensic Reclassification Saved a 3.48x OpEx Overstatement")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()
rev_opex[["month", "total_net_revenue_aed", "payroll_salaries_aed", "direct_logistics_clearing_opex_aed", "sales_commissions_aed", "total_true_opex_aed", "opex_pct_of_rev"]]"""),

    ("md", """### Business Meaning of Finding 3 (Sales vs. Expenses — Option B Generalized)
- **Lean Tracked Trading Cost Ratio (`3.85%` Verified OpEx-to-Sales):** Verified OpEx totaled **`AED 761.3k` (Option B generalized)** (`40.2%` Payroll, `38.1%` Direct Logistics/Slitting/Duty/Clearing, `17.4%` Sales Commissions, `4.3%` Admin/Visa/License) against **`AED 19.77M`** net revenue (Option B generalized). Because warehouse/office rent, depreciation, and bank LC fees are outside the workbook, `3.85%` reflects tracked operational cash overhead and freight/processing.
- **One-Month Commission Lag Explains April 2026 (`184.7%` OpEx/Sales):** April 2026 OpEx (`AED 104,347`) exceeded April sales (`AED 56,489`) because **`AED 97,538`** of sales commissions earned on **March 2026's `AED 4.31M` record revenue** were paid out in April."""),

    ("md", """---
## 4. Customer & Supplier Concentration (Pareto Curves, Gini, HHI & Dual-Role Traders)

We calculate **Gini Coefficients** and **Herfindahl-Hirschman Indices (`HHI`)** with NumPy and plot dual-axis Pareto curves across the Top 15 Customers and Top 15 Steel Suppliers."""),

    ("code", """q05 = pd.read_csv(SQL_RESULTS_DIR / "q05_customer_revenue_concentration_pareto_80_20_tiers_dual_.csv")
q07 = pd.read_csv(SQL_RESULTS_DIR / "q07_supplier_purchase_performance_domestic_stockists_overse.csv")

def calc_gini(arr):
    x = np.sort(np.asarray(arr, dtype=float))
    x = x[x > 0]
    n = len(x)
    return float(np.sum((2 * np.arange(1, n + 1) - n - 1) * x) / (n * np.sum(x)))

def calc_hhi(arr):
    x = np.asarray(arr, dtype=float)
    s = 100.0 * x / np.sum(x)
    return float(np.sum(s ** 2))

cust_gini, cust_hhi = calc_gini(q05["total_net_revenue_aed"]), calc_hhi(q05["total_net_revenue_aed"])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.8))
fig.suptitle("Figure 4: Customer & Supplier Concentration — Pareto (80/20) Curves & Dual-Role Overlap",
             fontsize=13.5, fontweight="bold", y=0.98)

t15c = q05.head(15)
cx = np.arange(len(t15c))
c_cols = [PALETTE["indigo"] if r == "DUAL_CUSTOMER_SUPPLIER" else PALETTE["blue"] for r in t15c["trading_relationship"]]
ax1.bar(cx, t15c["total_net_revenue_aed"], color=c_cols, width=0.68)
ax1_t = ax1.twinx()
ax1_t.plot(cx, t15c["cumulative_share_pct"], color=PALETTE["crimson"], marker="o", lw=2)
ax1_t.axhline(80.0, color=PALETTE["crimson"], ls="--", alpha=0.6)
ax1_t.set_ylim(0, 105)
ax1_t.grid(False)
ax1.set_xticks(cx)
ax1.set_xticklabels(t15c["party_id"], rotation=45, ha="right")
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax1.set_title(f"4A. Top 15 Customers (Gini={cust_gini:.2f}, HHI={cust_hhi:,.0f} | Indigo = Dual-Role)")

t15s = q07.head(15).copy()
t15s["cum_pct"] = t15s["total_procurement_share_pct"].cumsum()
sx = np.arange(len(t15s))
s_cols = [PALETTE["teal"] if ch == "Overseas Direct Import" else (PALETTE["indigo"] if d == "YES" else PALETTE["amber"])
          for ch, d in zip(t15s["supplier_channel"], t15s["dual_role_trader"])]
ax2.bar(sx, t15s["net_spend_aed"], color=s_cols, width=0.68)
ax2_t = ax2.twinx()
ax2_t.plot(sx, t15s["cum_pct"], color=PALETTE["crimson"], marker="s", lw=2)
ax2_t.axhline(80.0, color=PALETTE["crimson"], ls="--", alpha=0.6)
ax2_t.set_ylim(0, 105)
ax2_t.grid(False)
ax2.set_xticks(sx)
ax2.set_xticklabels(t15s["party_id"], rotation=45, ha="right")
ax2.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax2.set_title("4B. Top 15 Steel Suppliers (Teal=Overseas Mill | Indigo=Dual-Role UAE)")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()
q05.head(12)[["revenue_rank", "party_id", "market_region", "trading_relationship", "total_net_revenue_aed", "revenue_share_pct", "cumulative_share_pct"]]"""),

    ("md", """### Business Meaning of Finding 4 (Concentration & Bilateral Trading — Option B Generalized)
- **80/20 Customer Concentration (`Gini = 0.708`, `HHI = 776`):** The **Top 2 buyers** (`PARTY_006` in Dubai at `16.67%` and `PARTY_064` in Riyadh at `13.71%`) account for **`30.38%` (`AED 6.01M`)** of revenue, and the **Top 12 accounts (`24.5%`) drive `79.21%` (`AED 15.66M`)**.
- **High Supplier Concentration (`Gini = 0.736`, `HHI = 1,305`):** Five counterparties — three Chinese steel mills (`PARTY_067`, `PARTY_070`, `PARTY_065`) and two Dubai dual-role stockists (`PARTY_006`, `PARTY_001`) — supply **`75.84%`** of total steel spend.
- **Bilateral Trading Opportunity (`39.64%` of Revenue):** Eight UAE traders (`PARTY_006`, `PARTY_005`, `PARTY_008`, `PARTY_009`, `PARTY_001`, `PARTY_002`, `PARTY_014`, `PARTY_003`) both buy from and sell to the company (`AED 7.84M` revenue), led by `PARTY_006` (`AED 3.30M` sales vs. `AED 3.72M` purchases)."""),

    ("md", """---
## 5. Procurement Waves, Inventory Stock Disposition & Matched Physical Unit Economics

Below we prove visually why `AED 5.82M` (`44.29%`) of imported mill steel sat in the Jan-26 physical stock snapshot (`IN STOCK JAN-26`) and a separate `AED 4.05M` (`30.81%`) sat in unreceived open June 2026 purchase orders (`OPEN_ORDER`) — preventing naive `Sales − Purchases` profit claims — and measure true physical gross trading spreads across **`32` exact-tonnage back-to-back steel lots**."""),

    ("code", """q04  = pd.read_csv(SQL_RESULTS_DIR / "q04_monthly_procurement_trends_domestic_purchases_vs_overse.csv")
q09b = pd.read_csv(SQL_RESULTS_DIR / "q09b_import_cargo_origin_inventory_disposition_breakdown.csv")
df_b2b   = pd.read_csv(EDA_TABLES_DIR / "eda_03_matched_back_to_back_physical_lots.csv")
cat_econ = pd.read_csv(EDA_TABLES_DIR / "eda_04_category_buy_vs_sell_unit_economics.csv")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.5), gridspec_kw={"width_ratios": [1.65, 1.15]})
fig.suptitle("Figure 5: Monthly Procurement Waves & Import Cargo Disposition", fontsize=13.5, fontweight="bold", y=0.98)

px = np.arange(len(q04))
ax1.bar(px, q04["net_domestic_purchases_aed"], label=f"UAE Stockists (AED {q04['net_domestic_purchases_aed'].sum()/1e6:.2f}M)", color=PALETTE["indigo"], width=0.68)
ax1.bar(px, q04["import_value_aed_peg"], bottom=q04["net_domestic_purchases_aed"], label=f"Overseas Mills (AED {q04['import_value_aed_peg'].sum()/1e6:.2f}M)", color=PALETTE["teal"], width=0.68)
ax1.set_xticks(px)
ax1.set_xticklabels(q04["procurement_month"], rotation=45, ha="right")
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax1.set_title("5A. Monthly Steel Procurement Waves")
ax1.legend(loc="upper left")

disp = q09b.sort_values("total_cif_aed_peg", ascending=True)
unsold_open_aed = disp.loc[disp["stock_disposition_tag"].isin(["IN STOCK JAN-26", "OPEN_ORDER"]), "total_cif_aed_peg"].sum()
ax2.barh(np.arange(len(disp)), disp["total_cif_aed_peg"],
         color=[PALETTE["slate"], PALETTE["emerald"], PALETTE["amber"], PALETTE["blue"]], height=0.55)
ax2.set_yticks(np.arange(len(disp)))
ax2.set_yticklabels([f"{r.stock_disposition_tag} ({r.total_tonnage_mt:,.0f} MT)" for r in disp.itertuples()], fontsize=8.5)
ax2.xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax2.set_title(f"5B. Import Cargo Disposition (AED {unsold_open_aed/1e6:.2f}M Stock + Open POs)")
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()

# Plot Figure 6: Category unit economics & 32 matched back-to-back physical lots
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.5))
fig.suptitle("Figure 6: Steel Unit Economics (AED/MT) & Matched Back-to-Back Physical Lot Spreads",
             fontsize=13.5, fontweight="bold", y=0.98)
cc = cat_econ.head(6)
cy = np.arange(len(cc))
ax1.barh(cy - 0.25, cc["imp_cif_aed_per_mt"].fillna(0), height=0.25, color=PALETTE["teal"], label="Import CIF Mill Cost")
ax1.barh(cy, cc["dom_buy_aed_per_mt"].fillna(0), height=0.25, color=PALETTE["slate"], label="UAE Stockist Buy Cost")
ax1.barh(cy + 0.25, cc["realized_sell_aed_per_mt"], height=0.25, color=PALETTE["blue"], label="Realized Sell Price")
ax1.set_yticks(cy)
ax1.set_yticklabels(cc["product_category"], fontsize=8.5)
ax1.invert_yaxis()
ax1.set_title("6A. Weighted Buy Cost vs. Sell Price (AED / MT)")
ax1.legend(loc="lower right")

sns.scatterplot(data=df_b2b, x="buy_aed_per_mt", y="sell_aed_per_mt", size="matched_mt",
                hue="product_category", sizes=(60, 280), ax=ax2, alpha=0.88)
ax2.plot([1800, 3200], [1800, 3200], ls="--", color=PALETTE["crimson"], label="Break-Even (0% Spread)")
ax2.set_title(f"6B. 32 Matched Physical Lots: Weighted Gross Spread = +AED {df_b2b['gross_spread_aed'].sum()/df_b2b['matched_mt'].sum():,.0f}/MT (+7.40%)")
ax2.legend(loc="upper left", fontsize=7.5)
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()

print(f"Matched Physical Lots Summary: Sell AED {df_b2b['sell_net_aed'].sum():,.2f} - Buy AED {df_b2b['buy_net_aed'].sum():,.2f} = +AED {df_b2b['gross_spread_aed'].sum():,.2f} (+7.40%)")
df_b2b.head(12)"""),

    ("md", """### Business Meaning of Finding 5 (Inventory Accumulation & Physical Spreads — Option B Generalized)
- **Inventory & Open Order Exposure Explains the Procurement Surplus:** `44.29%` (`AED 5.82M` / `2,603.65 MT` Option B) of overseas mill imports sat in the Jan-26 physical stock snapshot (`IN STOCK JAN-26`), while a separate `30.81%` (`AED 4.05M` / `1,790.15 MT` Option B) sat in unreceived June 2026 open purchase orders (`OPEN_ORDER`).
- **Verified `+7.40%` (`+AED 189/MT`) Gross Spread on Matched Physical Lots:** Across `32` exact-tonnage back-to-back trades (`AED 1.17M` sales vs. `AED 1.09M` purchases), processed **HR Coil & Slit** and **Chequered Sheet** generated `8.8%–13.8%` gross spreads, whereas large December 2025 GI Coil & January 2026 HR Sheet wholesale turns traded on `1.4%–3.7%` thin volume spreads."""),

    ("md", """---
## 6. Working Capital Sub-Ledgers & Unusual Transaction Forensics

Finally, we visualize sub-ledger collection/payment status (`2025 AR`, `2025 AP`, `Import Contracts`) and plot a Z-score timeline of all `206` active revenue documents to spotlight statistical outliers (`Z >= 2.5`), reused document keys, and full-invoice credit note reversals."""),

    ("code", """q11 = pd.read_csv(SQL_RESULTS_DIR / "q11_outstanding_2025_customer_receivables_collection_status.csv")
unusual_docs = pd.read_csv(EDA_TABLES_DIR / "eda_05_unusual_revenue_documents_zscores.csv")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.4))
fig.suptitle("Figure 7: Working Capital & Sub-Ledger Settlement Forensics", fontsize=13.5, fontweight="bold", y=0.98)

ar_paid = ar_2025["received_posted_aed"].sum()
ar_backlog = q11["marked_paid_unposted_aed"].sum() + q11["pdc_cheque_in_hand_aed"].sum()
ar_open = q11["open_unpaid_aed"].sum()
ap_paid = ap_2025["paid_reconciled_aed"].sum()
ap_pdc = ap_2025.loc[ap_2025["reconciled_payment_status"] == "CHEQUE_ISSUED_UNPOSTED_AMT", "invoice_balance_reconciled_aed"].sum()
ap_open = ap_2025.loc[ap_2025["reconciled_payment_status"] == "OPEN_UNPAID", "invoice_balance_reconciled_aed"].sum()
imp_tot = imp_ships["inv_value_aed_peg"].sum()
imp_paid = imp_pays["payment_aed_peg"].sum()
imp_open = imp_tot - imp_paid

ledgers = [
    f"2025 Customer AR\\n(AED {(ar_paid+ar_backlog+ar_open)/1e6:.2f}M)",
    f"2025 Domestic AP\\n(AED {(ap_paid+ap_pdc+ap_open)/1e6:.2f}M)",
    f"Import Mill Contracts\\n(AED {imp_tot/1e6:.2f}M)",
]
settled = np.array([ar_paid, ap_paid, imp_paid])
backlog = np.array([ar_backlog, ap_pdc, 0.00])
true_open = np.array([ar_open, ap_open, imp_open])
ly = np.arange(3)
ax1.barh(ly, settled, color=PALETTE["emerald"], height=0.52, label="Cash Posted / Wired")
ax1.barh(ly, backlog, left=settled, color=PALETTE["amber"], height=0.52, label="PDC in Hand / Marked Paid Backlog")
ax1.barh(ly, true_open, left=settled + backlog, color=PALETTE["crimson"], height=0.52, label="Genuinely Open Unpaid")
ax1.set_yticks(ly)
ax1.set_yticklabels(ledgers)
ax1.invert_yaxis()
ax1.xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax1.set_xlim(0, imp_tot * 1.18)
ax1.set_title("7A. Sub-Ledger Settlement Comparison (AED)")
ax1.legend(loc="upper right")

ay = np.arange(len(q11))
ax2.barh(ay, q11["marked_paid_unposted_aed"], color=PALETTE["blue"], height=0.55, label=f"Marked Paid Backlog (AED {q11['marked_paid_unposted_aed'].sum()/1e3:.1f}k)")
ax2.barh(ay, q11["pdc_cheque_in_hand_aed"], left=q11["marked_paid_unposted_aed"], color=PALETTE["amber"], height=0.55, label=f"PDC in Hand (AED {q11['pdc_cheque_in_hand_aed'].sum()/1e3:.1f}k)")
ax2.barh(ay, q11["open_unpaid_aed"], left=q11["marked_paid_unposted_aed"] + q11["pdc_cheque_in_hand_aed"], color=PALETTE["crimson"], height=0.55, label=f"True Open Unpaid (AED {q11['open_unpaid_aed'].sum()/1e3:.1f}k)")
ax2.set_yticks(ay)
ax2.set_yticklabels([f"{r.customer_party_id} ({r.uae_emirate})" for r in q11.itertuples()])
ax2.invert_yaxis()
ax2.xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax2.set_title("7B. Unposted 2025 AR by Customer (PARTY_014 Netted to 0)")
ax2.legend(loc="lower right", fontsize=8)
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()

# Plot Figure 8: Unusual revenue documents timeline
all_rev = pd.concat([
    sal_docs[["document_no", "document_type", "customer_party_id", "inv_date", "doc_net_aed", "has_suspected_duplicate_key"]].rename(columns={"doc_net_aed": "net_aed"}),
    exp_docs[["export_inv_no", "customer_party_id", "inv_date", "invoice_net_aed"]].assign(document_type="EXPORT_INVOICE", has_suspected_duplicate_key=0).rename(columns={"export_inv_no": "document_no", "invoice_net_aed": "net_aed"}),
], ignore_index=True)
all_rev["dt"] = pd.to_datetime(all_rev["inv_date"])
mu, sd = all_rev["net_aed"].mean(), all_rev["net_aed"].std(ddof=1)
all_rev["z_score"] = (all_rev["net_aed"] - mu) / sd
rev_cns = set(sal_cns["linked_sales_inv_no"].unique())
all_rev["group"] = np.select(
    [all_rev["document_no"].isin(rev_cns), all_rev["has_suspected_duplicate_key"] == 1, all_rev["z_score"] >= 2.5],
    ["100% Reversed via Jul-26 CN (n=3)", "Reused DN Key SAL_DN_034 (n=1)", "Mega-Order Outlier Z>=2.5 (n=6)"],
    default="Standard Active Document (n=196)",
)

fig, ax = plt.subplots(figsize=(13.5, 5.2))
for grp, col, sz, alp in [
    ("Standard Active Document (n=196)", PALETTE["slate"], 32, 0.45),
    ("Mega-Order Outlier Z>=2.5 (n=6)", PALETTE["indigo"], 110, 0.95),
    ("Reused DN Key SAL_DN_034 (n=1)", PALETTE["amber"], 135, 0.98),
    ("100% Reversed via Jul-26 CN (n=3)", PALETTE["crimson"], 110, 0.95),
]:
    sub = all_rev[all_rev["group"] == grp]
    ax.scatter(sub["dt"], sub["net_aed"], c=col, s=sz, alpha=alp, label=grp, edgecolors="white")
ax.axhline(mu + 2.5 * sd, color=PALETTE["indigo"], ls="--", lw=1.2, label=f"Z = +2.5 Fence (AED {(mu+2.5*sd)/1e3:,.0f}k)")
ax.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed))
ax.set_title("Figure 8: Revenue Document Anomaly Timeline — Mega-Orders (Z >= 2.5), Reused SAL_DN_034 & Full Reversals", fontweight="bold")
ax.legend(loc="upper left")
plt.tight_layout()
plt.show()

unusual_docs[["document_no", "document_type", "customer_party_id", "inv_date", "net_aed", "z_score", "anomaly_group"]]"""),

    ("md", """### Business Meaning of Finding 6 (Working Capital & Unusual Transactions — Option B Generalized)
1. **Half of Apparent Unpaid 2025 AR (`AED 807.0k` / `50.8%`) is a Bookkeeping Posting Backlog:** Updating `RECEIVED AMOUNT` for cleared `STATUS = 1` entries (`PARTY_028`, `PARTY_031`, `PARTY_024`) immediately cuts reported unpaid 2025 AR in half, isolating true credit follow-up onto **`PARTY_008` (`AED 355.5k` open)** and **`PARTY_005` (`AED 398.3k` PDCs)**.
2. **Actionable Anomaly Controls:** Management should (a) enforce unique ERP auto-numbering on Delivery Notes to prevent sequence reuse like `SAL_DN_034` (`AED 648.3k` across two dates), (b) convert all `37` Aug–Sep 2026 uninvoiced Delivery Notes (`AED 2.48M` net) into formal UAE VAT Tax Invoices, (c) investigate why two April 2026 invoices to `PARTY_037` took 3 months to be reversed via July credit notes (`SAL_CN_002` & `SAL_CN_003`), and (d) review supplier quality specs with `PARTY_003` (`8.12%` purchase return rate)."""),
]


def build_and_execute_notebook() -> None:
    nb = new_notebook()
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11", "mimetype": "text/x-python", "file_extension": ".py"},
    }

    ns: dict = {}
    exec_counter = 1

    for kind, src in CELLS_SPEC:
        if kind == "md":
            nb.cells.append(new_markdown_cell(src.strip()))
            continue

        code = src.strip()
        cell = new_code_cell(code)
        cell.execution_count = exec_counter

        stdout_buf = io.StringIO()
        captured_pngs: list[str] = []

        orig_show = plt.show

        def _capture_show(*args, **kwargs):
            fig = plt.gcf()
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
            plt.close(fig)
            captured_pngs.append(base64.b64encode(buf.getvalue()).decode("ascii"))

        plt.show = _capture_show

        lines = code.splitlines()
        last_line = lines[-1].strip()
        body_code = code
        tail_expr = None
        if (
            lines
            and not last_line.startswith(("print(", "import ", "from ", "#", "plt.", "sns.", "ax"))
            and "=" not in last_line
        ):
            body_code = "\n".join(lines[:-1])
            tail_expr = last_line

        try:
            with contextlib.redirect_stdout(stdout_buf):
                if body_code.strip():
                    exec(compile(body_code, f"<cell_{exec_counter}>", "exec"), ns)
                val = eval(compile(tail_expr, f"<cell_{exec_counter}_expr>", "eval"), ns) if tail_expr else None
        finally:
            plt.show = orig_show

        outputs = []
        out_txt = stdout_buf.getvalue()
        if out_txt:
            outputs.append(new_output("stream", name="stdout", text=out_txt))

        for b64_png in captured_pngs:
            outputs.append(
                new_output(
                    "display_data",
                    data={"image/png": b64_png, "text/plain": "<Figure size rendered inline>"},
                    metadata={},
                )
            )

        if isinstance(val, pd.DataFrame):
            outputs.append(
                new_output(
                    "execute_result",
                    execution_count=exec_counter,
                    data={"text/plain": val.to_string(index=False), "text/html": val.to_html(index=False)},
                    metadata={},
                )
            )
        elif val is not None:
            outputs.append(
                new_output(
                    "execute_result",
                    execution_count=exec_counter,
                    data={"text/plain": repr(val)},
                    metadata={},
                )
            )

        cell.outputs = outputs
        nb.cells.append(cell)
        exec_counter += 1

    nbformat.validate(nb)
    nbformat.write(nb, NB_PATH)
    print(f"[OK] Built, executed, and validated {NB_PATH} ({len(nb.cells)} total cells, {exec_counter - 1} executed code cells with inline PNG charts & HTML tables!)")


if __name__ == "__main__":
    build_and_execute_notebook()
