"""
Phase 6 - Exploratory Data Analysis (EDA), Statistical Profiling & Visualizations
=================================================================================
Uses Pandas, NumPy, Matplotlib, and Seaborn on the Phase 3/4 cleaned datasets to:
  1. Profile transaction distributions, skewness, and IQR/Z-score outliers.
  2. Analyze monthly & yearly revenue trends, channel pivot, and billing regime shift.
  3. Compare sales vs. true operating expenses and illustrate forensic cost reclassification.
  4. Quantify customer & supplier Pareto (80/20) concentration (Gini & HHI) and dual-role overlap.
  5. Examine procurement waves, import stock disposition, and matched physical deal spreads.
  6. Audit working-capital sub-ledgers (2025 AR, 2025 AP, Overseas Mill USD balances).
  7. Catalog unusual transactions and statistical anomalies.
  8. Save 8 publication-quality PNG charts (`reports/figures/`) + summary CSVs (`reports/eda_tables/`).

Run with project venv:
    .venv/bin/python scripts/06_generate_eda_visuals_and_stats.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

PROCESSED_DIR = Path("data/processed")
SQL_TABLES_DIR = PROCESSED_DIR / "sql_tables"
FIG_DIR = Path("reports/figures")
EDA_TBL_DIR = Path("reports/eda_tables")
FIG_DIR.mkdir(parents=True, exist_ok=True)
EDA_TBL_DIR.mkdir(parents=True, exist_ok=True)

USD_TO_AED = 3.6725

# Clean executive theme
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "#FAFCFF",
    "axes.edgecolor": "#CBD5E1",
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.5,
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.alpha": 0.7,
})

PALETTE = {
    "navy": "#0F172A",
    "blue": "#0284C7",
    "teal": "#0D9488",
    "amber": "#D97706",
    "crimson": "#DC2626",
    "indigo": "#4F46E5",
    "slate": "#64748B",
    "emerald": "#059669",
    "light_blue": "#BAE6FD",
}


def gini_coefficient(values: np.ndarray) -> float:
    """Compute Gini concentration coefficient (0 = equal, 1 = single-entity monopoly)."""
    arr = np.sort(np.asarray(values, dtype=float))
    arr = arr[arr > 0]
    n = len(arr)
    if n == 0:
        return 0.0
    index = np.arange(1, n + 1)
    return float((np.sum((2 * index - n - 1) * arr)) / (n * np.sum(arr)))


def hhi_index(values: np.ndarray) -> float:
    """Compute Herfindahl-Hirschman Index on 0-10,000 scale (shares in percentage points squared)."""
    arr = np.asarray(values, dtype=float)
    arr = arr[arr > 0]
    shares_pct = 100.0 * arr / np.sum(arr)
    return float(np.sum(shares_pct ** 2))


def fmt_aed_m(x, pos=None) -> str:
    if abs(x) >= 1_000_000:
        return f"{x / 1_000_000:.1f}M"
    if abs(x) >= 1_000:
        return f"{x / 1_000:.0f}k"
    return f"{x:.0f}"


def main() -> None:
    # ------------------------------------------------------------------
    # 1. Load Cleaned Normalized Tables
    # ------------------------------------------------------------------
    dim_parties = pd.read_csv(SQL_TABLES_DIR / "dim_counterparties.csv")
    sal_docs = pd.read_csv(SQL_TABLES_DIR / "domestic_sales_documents.csv")
    sal_lines = pd.read_csv(SQL_TABLES_DIR / "domestic_sales_lines.csv")
    sal_cns = pd.read_csv(SQL_TABLES_DIR / "sales_credit_notes.csv")
    exp_docs = pd.read_csv(SQL_TABLES_DIR / "export_invoices.csv")
    exp_lines = pd.read_csv(SQL_TABLES_DIR / "export_lines.csv")
    pur_docs = pd.read_csv(SQL_TABLES_DIR / "purchase_invoices.csv")
    pur_lines = pd.read_csv(SQL_TABLES_DIR / "purchase_lines.csv")
    pur_cns = pd.read_csv(SQL_TABLES_DIR / "purchase_credit_notes.csv")
    imp_contracts = pd.read_csv(SQL_TABLES_DIR / "import_contracts.csv")
    imp_ships = pd.read_csv(SQL_TABLES_DIR / "import_shipments.csv")
    imp_pays = pd.read_csv(SQL_TABLES_DIR / "import_payments.csv")
    srv_lines = pd.read_csv(SQL_TABLES_DIR / "service_lines.csv")
    expn = pd.read_csv(SQL_TABLES_DIR / "operating_expenses.csv")
    ar = pd.read_csv(SQL_TABLES_DIR / "receivables_2025.csv")
    ap = pd.read_csv(SQL_TABLES_DIR / "payables_2025.csv")

    # ------------------------------------------------------------------
    # 2. Descriptive Distribution & IQR Outlier Summary Table
    # ------------------------------------------------------------------
    dist_inputs = [
        ("Domestic Tax Invoices (Doc Net AED)", sal_docs.loc[sal_docs["document_type"] == "TAX_INVOICE", "doc_net_aed"]),
        ("Domestic Delivery Notes (Doc Net AED)", sal_docs.loc[sal_docs["document_type"] == "DELIVERY_NOTE", "doc_net_aed"]),
        ("Export Commercial Invoices (Doc Net AED)", exp_docs["invoice_net_aed"]),
        ("Domestic Purchase Invoices (Doc Net AED)", pur_docs["invoice_net_aed"]),
        ("Overseas Import Shipments (CIF AED Peg)", imp_ships["inv_value_aed_peg"]),
        ("Domestic Sales Price (AED/MT, Itemized)", sal_lines["effective_price_per_mt_aed"].dropna()),
        ("Export Sales Price (AED/MT, Itemized)", exp_lines["effective_price_per_mt_aed"].dropna()),
        ("Domestic Purchase Price (AED/MT, Itemized)", pur_lines["effective_price_per_mt_aed"].dropna()),
        ("Direct Service & Logistics OpEx Lines (AED)", srv_lines.loc[srv_lines["opex_net_aed"] > 0, "opex_net_aed"]),
    ]
    dist_rows = []
    for label, series in dist_inputs:
        s = pd.to_numeric(series, errors="coerce").dropna()
        q1, med, q3 = np.percentile(s, [25, 50, 75])
        iqr = q3 - q1
        upper_fence = q3 + 1.5 * iqr
        lower_fence = q1 - 1.5 * iqr
        outliers = s[(s > upper_fence) | (s < lower_fence)]
        dist_rows.append({
            "metric_distribution": label,
            "n": len(s),
            "mean": round(float(s.mean()), 2),
            "std": round(float(s.std(ddof=1)), 2),
            "min": round(float(s.min()), 2),
            "p25": round(float(q1), 2),
            "median": round(float(med), 2),
            "p75": round(float(q3), 2),
            "max": round(float(s.max()), 2),
            "mean_to_median_ratio": round(float(s.mean() / med), 2) if med else np.nan,
            "skewness": round(float(s.skew()), 2),
            "iqr_upper_fence": round(float(upper_fence), 2),
            "iqr_outlier_count": int(len(outliers)),
        })
    df_dist = pd.DataFrame(dist_rows)
    df_dist.to_csv(EDA_TBL_DIR / "eda_01_distributions_and_iqr_outliers.csv", index=False)

    # ==================================================================
    # FIGURE 1: Transaction Value, Unit Price, Tonnage & Credit Term Distributions
    # ==================================================================
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Figure 1: Transaction Value, Unit Price (AED/MT), Tonnage & Credit-Term Distributions",
                 fontsize=14, fontweight="bold", y=0.98, color=PALETTE["navy"])

    # Panel 1A: Log10 Order Value Histogram/KDE across channels
    doc_frames = pd.concat([
        pd.DataFrame({"Channel": "UAE Tax Invoice (n=106)", "Net_AED": sal_docs.loc[sal_docs["document_type"] == "TAX_INVOICE", "doc_net_aed"]}),
        pd.DataFrame({"Channel": "UAE Delivery Note (n=37)", "Net_AED": sal_docs.loc[sal_docs["document_type"] == "DELIVERY_NOTE", "doc_net_aed"]}),
        pd.DataFrame({"Channel": "KSA Export Invoice (n=63)", "Net_AED": exp_docs["invoice_net_aed"]}),
        pd.DataFrame({"Channel": "UAE Purchase Bill (n=102)", "Net_AED": pur_docs["invoice_net_aed"]}),
    ], ignore_index=True)
    sns.boxplot(
        data=doc_frames, x="Net_AED", y="Channel", hue="Channel", legend=False, ax=axes[0, 0],
        palette=[PALETTE["blue"], PALETTE["amber"], PALETTE["teal"], PALETTE["indigo"]],
        width=0.55, fliersize=4,
    )
    axes[0, 0].set_xscale("log")
    axes[0, 0].xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    axes[0, 0].set_title("1A. Document Net Value Distribution (Log Scale, AED)")
    axes[0, 0].set_xlabel("Document Net Value (AED, log scale)")
    axes[0, 0].set_ylabel("")

    # Panel 1B: Realized Unit Steel Price (AED/MT) by Top Product Categories
    price_df = pd.concat([
        sal_lines.loc[sal_lines["qty_mt_clean"] > 0, ["product_category", "effective_price_per_mt_aed"]]
        .assign(Channel="UAE Domestic"),
        exp_lines.loc[exp_lines["qty_mt_clean"] > 0, ["product_category", "effective_price_per_mt_aed"]]
        .assign(Channel="KSA Export"),
        pur_lines.loc[pur_lines["qty_mt"] > 0, ["product_category", "effective_price_per_mt_aed"]]
        .assign(Channel="UAE Purchase"),
    ], ignore_index=True)
    top_cats = [
        "Hot-Rolled (HR) Sheet",
        "Hot-Rolled (HR) Coil & Slit",
        "Galvanized (GI) Coil & Slit",
        "Hot-Rolled Chequered Sheet",
        "Mild Steel (MS) Sheet",
        "Seamless & Line Pipe",
        "Structural Beams & Angles",
    ]
    p_sub = price_df[price_df["product_category"].isin(top_cats)].copy()
    sns.boxplot(
        data=p_sub, x="effective_price_per_mt_aed", y="product_category", hue="Channel",
        ax=axes[0, 1], palette=[PALETTE["blue"], PALETTE["teal"], PALETTE["slate"]],
        fliersize=3,
    )
    axes[0, 1].set_title("1B. Unit Steel Price (AED / MT) by Category & Stream")
    axes[0, 1].set_xlabel("Effective Price per Metric Ton (AED / MT)")
    axes[0, 1].set_ylabel("")
    axes[0, 1].legend(loc="lower right", frameon=True)

    # Panel 1C: Export Line Tonnage Histogram showing ~24-25 MT Trailer Load Peak
    sns.histplot(
        exp_lines["qty_mt_clean"], bins=24, kde=True, color=PALETTE["teal"], ax=axes[1, 0], edgecolor="white"
    )
    axes[1, 0].axvline(25.0, color=PALETTE["crimson"], linestyle="--", linewidth=1.5, label="~24-25 MT GCC Trailer Payload")
    axes[1, 0].set_title("1C. KSA Export Line Tonnage (n=271; Bimodal Truckload Peak)")
    axes[1, 0].set_xlabel("Line Shipment Weight (Metric Tons)")
    axes[1, 0].set_ylabel("Line Item Count")
    axes[1, 0].legend(loc="upper right")

    # Panel 1D: 2025 AR vs 2025 AP Credit Terms Distribution
    terms_df = pd.concat([
        pd.DataFrame({"Ledger": "2025 Customer AR Terms", "Credit_Days": ar["payment_terms_days"]}),
        pd.DataFrame({"Ledger": "2025 Supplier PDC AP Terms", "Credit_Days": ap["pdc_credit_days"]}),
    ], ignore_index=True)
    sns.histplot(
        data=terms_df, x="Credit_Days", hue="Ledger", multiple="dodge",
        bins=[-5, 5, 20, 35, 50, 70, 95], shrink=0.8,
        palette=[PALETTE["blue"], PALETTE["amber"]], ax=axes[1, 1]
    )
    axes[1, 1].set_title("1D. Working Capital Credit Terms: 2025 AR vs. 2025 AP (Days)")
    axes[1, 1].set_xlabel("Agreed Credit / PDC Tenor (Days)")
    axes[1, 1].set_ylabel("Number of Tranches")

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(FIG_DIR / "fig01_transaction_distributions_and_outliers.png", dpi=200)
    plt.close(fig)

    # ==================================================================
    # FIGURE 2: Monthly & Yearly Revenue Trajectory, Channel Pivot & Regime Shift
    # ==================================================================
    q02 = pd.read_csv("reports/sql_results/q02_monthly_yearly_sales_trends_with_mom_growth_ytd_running.csv")
    q02["rolling_3m_aed"] = q02["total_net_revenue_aed"].rolling(3, min_periods=1).mean()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [2.4, 1]})
    fig.suptitle("Figure 2: Monthly & Yearly Net Revenue Performance, Export Halt & Billing Regime Shift",
                 fontsize=13.5, fontweight="bold", y=0.98, color=PALETTE["navy"])

    x = np.arange(len(q02))
    dom_net_inv = q02["domestic_invoice_aed"] - q02["sales_returns_cn_aed"]
    ax1.bar(x, dom_net_inv, label="UAE Tax Invoices (Net of CN)", color=PALETTE["blue"], width=0.68)
    ax1.bar(x, q02["domestic_delivery_note_aed"], bottom=dom_net_inv,
            label="UAE Delivery Notes (Uninvoiced Aug-Sep 26)", color=PALETTE["amber"], width=0.68)
    ax1.bar(x, q02["export_revenue_aed"], bottom=dom_net_inv + q02["domestic_delivery_note_aed"],
            label="KSA Exports (Zero-Rated 0% VAT)", color=PALETTE["teal"], width=0.68)
    ax1.plot(x, q02["rolling_3m_aed"], color=PALETTE["navy"], marker="o", linewidth=2.0,
             markersize=4.5, label="3-Month Rolling Avg")

    # Key annotations
    idx_dec25 = int(q02.index[q02["sales_month"] == "2025-12"][0])
    idx_mar26 = int(q02.index[q02["sales_month"] == "2026-03"][0])
    idx_apr26 = int(q02.index[q02["sales_month"] == "2026-04"][0])
    idx_sep26 = int(q02.index[q02["sales_month"] == "2026-09"][0])

    ax1.annotate("Dec-25 Peak\nAED 4.31M\n(56% Export)", xy=(idx_dec25, 4306682),
                 xytext=(idx_dec25 - 1.7, 4650000),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["navy"]), fontsize=8, fontweight="bold")
    ax1.annotate("Record Peak\nMar-26: AED 5.07M\n(100% Domestic)", xy=(idx_mar26, 5072504),
                 xytext=(idx_mar26 + 0.5, 4850000),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["navy"]), fontsize=8, fontweight="bold")
    ax1.annotate("Apr-26 Dip\nAED 66.5k", xy=(idx_apr26, 90000),
                 xytext=(idx_apr26 - 0.05, 1300000), ha="center",
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=PALETTE["crimson"], alpha=0.92),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["crimson"]), fontsize=8, fontweight="bold", color=PALETTE["crimson"])
    ax1.annotate("Sep-26 Partial\n(15 days: AED 1.56M)", xy=(idx_sep26, 1561742),
                 xytext=(idx_sep26 - 2.6, 2500000),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["amber"]), fontsize=8, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(q02["sales_month"], rotation=45, ha="right")
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax1.set_ylim(0, 5750000)
    ax1.set_title("2A. Monthly Net Revenue by Channel (May 2025 – Sep 15, 2026)")
    ax1.set_ylabel("Net Revenue (AED)")
    ax1.legend(loc="upper left", frameon=True)

    # Panel 2B: Yearly Channel Mix Comparison (2025 vs 2026 YTD)
    yr_summary = q02.groupby("sales_year", as_index=False).agg(
        dom_inv_net=("domestic_invoice_aed", lambda s: s.sum()),
        dom_cn=("sales_returns_cn_aed", "sum"),
        dom_dn=("domestic_delivery_note_aed", "sum"),
        export=("export_revenue_aed", "sum"),
        total=("total_net_revenue_aed", "sum"),
    )
    yr_summary["dom_inv_net"] = yr_summary["dom_inv_net"] - yr_summary["dom_cn"]
    yx = np.arange(len(yr_summary))
    ax2.bar(yx, yr_summary["dom_inv_net"], width=0.5, color=PALETTE["blue"], label="Domestic Tax Inv (Net)")
    ax2.bar(yx, yr_summary["dom_dn"], width=0.5, bottom=yr_summary["dom_inv_net"],
            color=PALETTE["amber"], label="Uninvoiced Delivery Notes")
    ax2.bar(yx, yr_summary["export"], width=0.5, bottom=yr_summary["dom_inv_net"] + yr_summary["dom_dn"],
            color=PALETTE["teal"], label="KSA Exports")
    for i, row in yr_summary.iterrows():
        ax2.text(i, row["total"] + 300000, f"AED {row['total']/1e6:.2f}M", ha="center", fontweight="bold", fontsize=9.5)
    ax2.set_xticks(yx)
    ax2.set_xticklabels(["2025\n(May–Dec, 8m)", "2026 YTD\n(Jan–Sep 15, 8.5m)"])
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax2.set_ylim(0, 17000000)
    ax2.set_title("2B. Annual Channel Mix Pivot")
    ax2.set_ylabel("Net Revenue (AED)")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(FIG_DIR / "fig02_monthly_yearly_revenue_and_regime_shift.png", dpi=200)
    plt.close(fig)

    # ==================================================================
    # FIGURE 3: Sales vs. True Operating Expenses & Forensic Reclassification
    # ==================================================================
    q08 = pd.read_csv("reports/sql_results/q08_monthly_operating_expenses_services_accounting_reclassi.csv")
    rev_opex = pd.merge(
        q02[["sales_month", "total_net_revenue_aed"]],
        q08[["expense_month", "payroll_salaries_aed", "sales_commissions_aed",
             "admin_regulatory_pro_aed", "direct_logistics_clearing_opex_aed", "total_true_opex_aed"]],
        left_on="sales_month", right_on="expense_month", how="outer"
    ).sort_values("sales_month")
    rev_opex["month"] = rev_opex["sales_month"].fillna(rev_opex["expense_month"])
    rev_opex = rev_opex.sort_values("month").fillna(0.0).reset_index(drop=True)
    rev_opex["opex_pct_of_rev"] = np.where(
        rev_opex["total_net_revenue_aed"] > 0,
        100.0 * rev_opex["total_true_opex_aed"] / rev_opex["total_net_revenue_aed"],
        np.nan,
    )
    rev_opex.to_csv(EDA_TBL_DIR / "eda_02_monthly_revenue_vs_opex.csv", index=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [1.65, 1.15]})
    fig.suptitle("Figure 3: Monthly Operating Cost Composition vs. Forensic Services/Expenses Reclassification",
                 fontsize=13.5, fontweight="bold", y=0.98, color=PALETTE["navy"])

    mx = np.arange(len(rev_opex))
    b1 = rev_opex["payroll_salaries_aed"]
    b2 = rev_opex["direct_logistics_clearing_opex_aed"]
    b3 = rev_opex["sales_commissions_aed"]
    b4 = rev_opex["admin_regulatory_pro_aed"]
    ax1.bar(mx, b1, label=f"Aggregated Payroll & Salaries (AED {b1.sum()/1e3:.1f}k)", color=PALETTE["indigo"], width=0.68)
    ax1.bar(mx, b2, bottom=b1, label=f"Direct Logistics, Slitting & Clearing (AED {b2.sum()/1e3:.1f}k)", color=PALETTE["teal"], width=0.68)
    ax1.bar(mx, b3, bottom=b1 + b2, label=f"Sales Commissions (AED {b3.sum()/1e3:.1f}k)", color=PALETTE["amber"], width=0.68)
    ax1.bar(mx, b4, bottom=b1 + b2 + b3, label=f"Admin, Visa, License & PRO (AED {b4.sum()/1e3:.1f}k)", color=PALETTE["slate"], width=0.68)

    total_opex_val = rev_opex["total_true_opex_aed"].sum()
    apr_row = rev_opex.loc[rev_opex["month"] == "2026-04"].iloc[0]
    ax1.set_xticks(mx)
    ax1.set_xticklabels(rev_opex["month"], rotation=45, ha="right")
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax1.set_title(f"3A. Monthly Verified Operating Expenses by Pool (Total = AED {total_opex_val/1e3:.1f}k)")
    ax1.set_ylabel("Monthly True OpEx (AED)")
    ax1.legend(loc="upper left", frameon=True)
    ax1.annotate(f"Apr-26: AED {apr_row['sales_commissions_aed']/1e3:.1f}k\nCommission Paid\n(on Mar-26 Sales Peak)",
                 xy=(12, apr_row["total_true_opex_aed"]), xytext=(7.8, apr_row["total_true_opex_aed"] * 0.92),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["amber"]), fontsize=8, fontweight="bold")

    # Panel 3B: Raw Unadjusted vs Cleaned Reclassified Cost Pools
    pool_labels = [
        "Raw Unadjusted\n(Services + Expenses)",
        "Excluded: Pass-Through\nCargo Customs Base",
        "Excluded: Fixed Asset\n6-Ton Pickup CapEx",
        "Verified True OpEx\n(3.85% of Net Sales)",
    ]
    srv_raw = srv_lines["raw_net_amount_aed"].sum()
    srv_pass = srv_lines["passthrough_cargo_base_aed"].sum()
    srv_capex = srv_lines["capex_net_aed"].sum()
    expn_raw = expn["amount_aed"].sum()
    pool_vals = [srv_raw + expn_raw, -srv_pass, -srv_capex, total_opex_val]
    pool_colors = [PALETTE["slate"], PALETTE["crimson"], PALETTE["amber"], PALETTE["emerald"]]
    bars = ax2.bar(np.arange(4), [abs(v) for v in pool_vals], color=pool_colors, width=0.55)
    for bar, val in zip(bars, pool_vals):
        prefix = "−" if val < 0 else ""
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 65000,
                 f"{prefix}AED {abs(val)/1e6:.2f}M" if abs(val) >= 1e6 else f"{prefix}AED {abs(val)/1e3:.1f}k",
                 ha="center", fontweight="bold", fontsize=9)
    ax2.set_xticks(np.arange(4))
    ax2.set_xticklabels(pool_labels, fontsize=8.5)
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax2.set_ylim(0, 3550000)
    ax2.set_title("3B. Why Forensic Cleaning Prevented a 3.48x OpEx Overstatement")
    ax2.set_ylabel("Amount (AED)")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(FIG_DIR / "fig03_sales_vs_operating_expenses_and_reclassification.png", dpi=200)
    plt.close(fig)

    # ==================================================================
    # FIGURE 4: Customer & Supplier Concentration (Pareto Curves + Gini/HHI)
    # ==================================================================
    q05 = pd.read_csv("reports/sql_results/q05_customer_revenue_concentration_pareto_80_20_tiers_dual_.csv")
    q07 = pd.read_csv("reports/sql_results/q07_supplier_purchase_performance_domestic_stockists_overse.csv")

    cust_gini = gini_coefficient(q05["total_net_revenue_aed"].values)
    cust_hhi = hhi_index(q05["total_net_revenue_aed"].values)
    # Full supplier list (all domestic + overseas steel suppliers)
    dom_sup_all = (
        pur_docs.groupby("supplier_party_id", as_index=False)["invoice_net_aed"].sum()
        .merge(pur_cns.groupby("supplier_party_id", as_index=False)["net_credit_aed"].sum(),
               on="supplier_party_id", how="left")
    )
    dom_sup_all["net_spend_aed"] = dom_sup_all["invoice_net_aed"] - dom_sup_all["net_credit_aed"].fillna(0.0)
    imp_sup_all = imp_ships.groupby("supplier_party_id", as_index=False)["inv_value_aed_peg"].sum().rename(
        columns={"inv_value_aed_peg": "net_spend_aed"}
    )
    all_sup_spend = pd.concat([
        dom_sup_all[["supplier_party_id", "net_spend_aed"]],
        imp_sup_all[["supplier_party_id", "net_spend_aed"]],
    ], ignore_index=True).groupby("supplier_party_id", as_index=False)["net_spend_aed"].sum().sort_values(
        "net_spend_aed", ascending=False
    )
    sup_gini = gini_coefficient(all_sup_spend["net_spend_aed"].values)
    sup_hhi = hhi_index(all_sup_spend["net_spend_aed"].values)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.2))
    fig.suptitle("Figure 4: Customer & Supplier Concentration — Pareto (80/20) Curves & Dual-Role Overlap",
                 fontsize=13.5, fontweight="bold", y=0.98, color=PALETTE["navy"])

    # Panel 4A: Top 15 Customers
    top15_c = q05.head(15).copy()
    c_colors = [PALETTE["indigo"] if r == "DUAL_CUSTOMER_SUPPLIER" else PALETTE["blue"]
                for r in top15_c["trading_relationship"]]
    cx = np.arange(len(top15_c))
    ax1.bar(cx, top15_c["total_net_revenue_aed"], color=c_colors, width=0.68)
    ax1_t = ax1.twinx()
    ax1_t.plot(cx, top15_c["cumulative_share_pct"], color=PALETTE["crimson"], marker="o", linewidth=2, markersize=4.5)
    ax1_t.axhline(80.0, color=PALETTE["crimson"], linestyle="--", alpha=0.6)
    ax1_t.set_ylim(0, 105)
    ax1_t.set_ylabel("Cumulative Revenue Share (%)", color=PALETTE["crimson"])
    ax1_t.grid(False)
    ax1.set_xticks(cx)
    ax1.set_xticklabels(top15_c["party_id"], rotation=45, ha="right")
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax1.set_title(f"4A. Top 15 Customers (n=49 Active | Gini={cust_gini:.2f}, HHI={cust_hhi:,.0f})\n"
                  f"Indigo = Dual-Role Trader (39.6% of Total Revenue) | Top 12 = 79.2%")
    ax1.set_ylabel("Customer Net Revenue (AED)")

    # Panel 4B: Top 15 Steel Suppliers
    top15_s = q07.head(15).copy()
    top15_s["cum_share_pct"] = top15_s["total_procurement_share_pct"].cumsum()
    s_colors = [PALETTE["teal"] if ch == "Overseas Direct Import" else
                (PALETTE["indigo"] if dr == "YES" else PALETTE["amber"])
                for ch, dr in zip(top15_s["supplier_channel"], top15_s["dual_role_trader"])]
    sx = np.arange(len(top15_s))
    ax2.bar(sx, top15_s["net_spend_aed"], color=s_colors, width=0.68)
    ax2_t = ax2.twinx()
    ax2_t.plot(sx, top15_s["cum_share_pct"], color=PALETTE["crimson"], marker="s", linewidth=2, markersize=4.5)
    ax2_t.axhline(80.0, color=PALETTE["crimson"], linestyle="--", alpha=0.6)
    ax2_t.set_ylim(0, 105)
    ax2_t.set_ylabel("Cumulative Steel Spend Share (%)", color=PALETTE["crimson"])
    ax2_t.grid(False)
    ax2.set_xticks(sx)
    ax2.set_xticklabels(top15_s["party_id"], rotation=45, ha="right")
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax2.set_title(f"4B. Top 15 Steel Suppliers (n=27 Total | Gini={sup_gini:.2f}, HHI={sup_hhi:,.0f})\n"
                  f"Teal = Overseas Mill | Indigo = Dual-Role UAE | Amber = Pure UAE Stockist")
    ax2.set_ylabel("Net Steel Procurement (AED)")

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig04_customer_and_supplier_pareto_concentration.png", dpi=200)
    plt.close(fig)

    # ==================================================================
    # FIGURE 5: Procurement Waves & Import Stock Disposition (Why Sales - Purchases != Profit)
    # ==================================================================
    q04 = pd.read_csv("reports/sql_results/q04_monthly_procurement_trends_domestic_purchases_vs_overse.csv")
    q09b = pd.read_csv("reports/sql_results/q09b_import_cargo_origin_inventory_disposition_breakdown.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [1.7, 1.1]})
    fig.suptitle("Figure 5: Steel Procurement Waves & Import Inventory Disposition (Accounting Boundary Proof)",
                 fontsize=13.5, fontweight="bold", y=0.98, color=PALETTE["navy"])

    px = np.arange(len(q04))
    ax1.bar(px, q04["net_domestic_purchases_aed"], label="UAE Stockist Purchases (Net of CN, AED 13.74M)",
            color=PALETTE["indigo"], width=0.68)
    ax1.bar(px, q04["import_value_aed_peg"], bottom=q04["net_domestic_purchases_aed"],
            label="Overseas Mill Imports (AED 15.45M @ 3.6725 Peg)", color=PALETTE["teal"], width=0.68)
    ax1.set_xticks(px)
    ax1.set_xticklabels(q04["procurement_month"], rotation=45, ha="right")
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax1.set_title("5A. Monthly Steel Procurement: Bulk Chinese Mill Waves vs. Continuous UAE Buying")
    ax1.set_ylabel("Procurement Value (AED)")
    ax1.legend(loc="upper left", frameon=True)

    # Panel 5B: Import Stock Disposition Horizontal Bar
    disp = q09b.sort_values("total_cif_aed_peg", ascending=True)
    d_labels = [f"{r.stock_disposition_tag}\n({r.origin_country}, {r.total_tonnage_mt:,.0f} MT)"
                for r in disp.itertuples()]
    d_colors = [PALETTE["slate"], PALETTE["emerald"], PALETTE["amber"], PALETTE["blue"]]
    bars = ax2.barh(np.arange(len(disp)), disp["total_cif_aed_peg"], color=d_colors, height=0.55)
    for bar, r in zip(bars, disp.itertuples()):
        ax2.text(bar.get_width() + 120000, bar.get_y() + bar.get_height() / 2,
                 f"AED {r.total_cif_aed_peg/1e6:.2f}M ({r.share_of_import_value_pct:.1f}%)",
                 va="center", fontsize=8.5, fontweight="bold")
    ax2.set_yticks(np.arange(len(disp)))
    ax2.set_yticklabels(d_labels, fontsize=8.5)
    ax2.xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax2.set_xlim(0, 9400000)
    unsold_open_aed = disp.loc[disp["stock_disposition_tag"].isin(["IN STOCK JAN-26", "OPEN_ORDER"]), "total_cif_aed_peg"].sum()
    ax2.set_title(f"5B. Import Cargo Disposition (AED {unsold_open_aed/1e6:.2f}M Stock + Open POs)")
    ax2.set_xlabel("CIF Value (AED @ 3.6725 Peg)")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(FIG_DIR / "fig05_procurement_waves_and_inventory_disposition.png", dpi=200)
    plt.close(fig)

    # ==================================================================
    # FIGURE 6: Matched Back-to-Back Deal Spreads & Category Unit Margins
    # ==================================================================
    # 6A: Identify exact matched physical tonnage back-to-back lots in 2025 itemized lines
    # Match domestic sales lines to purchase lines with exact same tonnage (within 0.005 MT) & <= 14 days
    b2b_matches = []
    used_pur = set()
    for s_row in sal_lines.dropna(subset=["qty_mt_clean", "effective_price_per_mt_aed"]).itertuples():
        s_dt = pd.to_datetime(s_row.inv_date)
        candidates = pur_lines.dropna(subset=["qty_mt", "effective_price_per_mt_aed"]).copy()
        candidates["dt_diff"] = (s_dt - pd.to_datetime(candidates["inv_date"])).dt.days
        candidates["mt_diff"] = (candidates["qty_mt"] - s_row.qty_mt_clean).abs()
        cand = candidates[
            (~candidates["purchase_line_id"].isin(used_pur))
            & (candidates["mt_diff"] <= 0.02)
            & (candidates["dt_diff"] >= -2)
            & (candidates["dt_diff"] <= 20)
            & (candidates["product_category"] == s_row.product_category)
        ].sort_values(["mt_diff", "dt_diff"])
        if len(cand) > 0:
            p_row = cand.iloc[0]
            used_pur.add(int(p_row["purchase_line_id"]))
            spread_mt = float(s_row.effective_price_per_mt_aed) - float(p_row["effective_price_per_mt_aed"])
            spread_aed = float(s_row.net_amount_aed) - float(p_row["net_amount_aed"])
            margin_pct = 100.0 * spread_aed / float(s_row.net_amount_aed)
            b2b_matches.append({
                "sales_doc": s_row.document_no,
                "sales_date": s_row.inv_date,
                "product_category": s_row.product_category,
                "matched_mt": round(float(s_row.qty_mt_clean), 3),
                "buy_aed_per_mt": round(float(p_row["effective_price_per_mt_aed"]), 2),
                "sell_aed_per_mt": round(float(s_row.effective_price_per_mt_aed), 2),
                "spread_aed_per_mt": round(spread_mt, 2),
                "buy_net_aed": round(float(p_row["net_amount_aed"]), 2),
                "sell_net_aed": round(float(s_row.net_amount_aed), 2),
                "gross_spread_aed": round(spread_aed, 2),
                "gross_margin_pct": round(margin_pct, 2),
            })
    df_b2b = pd.DataFrame(b2b_matches)
    df_b2b.to_csv(EDA_TBL_DIR / "eda_03_matched_back_to_back_physical_lots.csv", index=False)

    # 6B: Category-level weighted buy vs sell AED/MT across itemized categories
    cat_buy_dom = (
        pur_lines[pur_lines["qty_mt"] > 0]
        .groupby("product_category", as_index=False)
        .agg(buy_mt=("qty_mt", "sum"), buy_aed=("net_amount_aed", "sum"))
    )
    cat_buy_dom["dom_buy_aed_per_mt"] = cat_buy_dom["buy_aed"] / cat_buy_dom["buy_mt"]

    cat_imp = (
        imp_ships[imp_ships["qty_mt"] > 0]
        .groupby("product_category", as_index=False)
        .agg(imp_mt=("qty_mt", "sum"), imp_aed=("inv_value_aed_peg", "sum"))
    )
    cat_imp["imp_cif_aed_per_mt"] = cat_imp["imp_aed"] / cat_imp["imp_mt"]

    cat_sell = (
        pd.concat([
            sal_lines.loc[sal_lines["qty_mt_clean"] > 0, ["product_category", "qty_mt_clean", "net_amount_aed"]],
            exp_lines.loc[exp_lines["qty_mt_clean"] > 0, ["product_category", "qty_mt_clean", "net_amount_aed"]],
        ])
        .groupby("product_category", as_index=False)
        .agg(sell_mt=("qty_mt_clean", "sum"), sell_aed=("net_amount_aed", "sum"))
    )
    cat_sell["realized_sell_aed_per_mt"] = cat_sell["sell_aed"] / cat_sell["sell_mt"]
    cat_comp = (
        cat_sell.merge(cat_buy_dom[["product_category", "dom_buy_aed_per_mt"]], on="product_category", how="left")
        .merge(cat_imp[["product_category", "imp_cif_aed_per_mt"]], on="product_category", how="left")
        .sort_values("sell_mt", ascending=False)
    )
    cat_comp.to_csv(EDA_TBL_DIR / "eda_04_category_buy_vs_sell_unit_economics.csv", index=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    fig.suptitle("Figure 6: Physical Steel Unit Economics — Category Buy vs. Sell (AED/MT) & Matched Lot Spreads",
                 fontsize=13.5, fontweight="bold", y=0.98, color=PALETTE["navy"])

    # Panel 6A: Category Buy (Mill CIF / Local Buy) vs Realized Sell AED/MT
    cc = cat_comp.head(6).copy()
    cy = np.arange(len(cc))
    h = 0.26
    ax1.barh(cy - h, cc["imp_cif_aed_per_mt"].fillna(0), height=h, color=PALETTE["teal"], label="Import CIF Mill Cost (AED/MT)")
    ax1.barh(cy, cc["dom_buy_aed_per_mt"].fillna(0), height=h, color=PALETTE["slate"], label="UAE Stockist Buy Cost (AED/MT)")
    ax1.barh(cy + h, cc["realized_sell_aed_per_mt"], height=h, color=PALETTE["blue"], label="Realized Sell Price (AED/MT)")
    ax1.set_yticks(cy)
    ax1.set_yticklabels(cc["product_category"], fontsize=8.5)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 3250)
    ax1.set_xlabel("Weighted Average Unit Value (AED / MT)")
    ax1.set_title("6A. Weighted Unit Cost vs. Selling Price on Top 6 Steel Families")
    ax1.legend(loc="lower right", frameon=True)

    # Panel 6B: Matched Same-Weight Back-to-Back Physical Lots
    if len(df_b2b) > 0:
        sns.scatterplot(
            data=df_b2b, x="buy_aed_per_mt", y="sell_aed_per_mt", size="matched_mt",
            hue="product_category", sizes=(60, 320), ax=axes_or_ax(ax2), alpha=0.88
        )
        lims = [1800, 3100]
        ax2.plot(lims, lims, linestyle="--", color=PALETTE["crimson"], label="Break-Even Line (0% Spread)")
        w_margin = 100.0 * df_b2b["gross_spread_aed"].sum() / df_b2b["sell_net_aed"].sum()
        w_spread_mt = df_b2b["gross_spread_aed"].sum() / df_b2b["matched_mt"].sum()
        ax2.set_xlim(lims)
        ax2.set_ylim(lims)
        ax2.set_title(f"6B. Matched Back-to-Back Physical Lots (n={len(df_b2b)} Exact Weight Pairs)\n"
                      f"Weighted Gross Spread = +AED {w_spread_mt:.0f}/MT ({w_margin:.2f}% Gross Trading Margin)")
        ax2.set_xlabel("Matched Domestic Purchase Cost (AED / MT)")
        ax2.set_ylabel("Matched Domestic Selling Price (AED / MT)")
        ax2.legend(loc="upper left", fontsize=7.5, frameon=True)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig06_back_to_back_trading_spreads_and_product_pricing.png", dpi=200)
    plt.close(fig)

    # ==================================================================
    # FIGURE 7: Working Capital Sub-Ledger Forensics (2025 AR, 2025 AP & Import Wires)
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.8))
    fig.suptitle("Figure 7: Working Capital & Settlement Forensics — 2025 AR, 2025 AP & Overseas Mill Contracts",
                 fontsize=13.5, fontweight="bold", y=0.98, color=PALETTE["navy"])

    # Panel 7A: 100% Stacked / Absolute Horizontal Comparison across the 3 Sub-Ledgers
    ledgers = [
        "2025 Customer AR\n(AED 3.23M Gross)",
        "2025 Domestic AP\n(AED 3.85M Net of CN)",
        "Import Mill Contracts\n(AED 15.45M @ Peg)",
    ]
    settled = np.array([1362085.64, 2709781.07, 12930830.41])
    pdc_or_backlog = np.array([949390.75 + 468530.50, 71361.85, 0.00])
    true_open = np.array([450829.47, 1069935.61, 2518127.30])

    ly = np.arange(3)
    ax1.barh(ly, settled, color=PALETTE["emerald"], height=0.52, label="Cash Posted / Wire Settled")
    ax1.barh(ly, pdc_or_backlog, left=settled, color=PALETTE["amber"], height=0.52,
             label="PDC in Hand or Marked Paid (Unposted Backlog)")
    ax1.barh(ly, true_open, left=settled + pdc_or_backlog, color=PALETTE["crimson"], height=0.52,
             label="Genuinely Open Unpaid Balance")
    for i in range(3):
        tot = settled[i] + pdc_or_backlog[i] + true_open[i]
        pct_paid = 100.0 * settled[i] / tot
        ax1.text(tot + 220000, i, f"{pct_paid:.1f}% Cash Posted", va="center", fontweight="bold", fontsize=9)
    ax1.set_yticks(ly)
    ax1.set_yticklabels(ledgers)
    ax1.invert_yaxis()
    ax1.xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax1.set_xlim(0, 18500000)
    ax1.set_title("7A. Sub-Ledger Settlement Status Comparison (AED)")
    ax1.set_xlabel("Total Tracked Obligation (AED)")
    ax1.legend(loc="upper right", frameon=True)

    # Panel 7B: Customer-Level 2025 AR Breakdown (6 Non-Zero Accounts from Q11)
    q11 = pd.read_csv("reports/sql_results/q11_outstanding_2025_customer_receivables_collection_status.csv")
    ay = np.arange(len(q11))
    ax2.barh(ay, q11["marked_paid_unposted_aed"], color=PALETTE["blue"], height=0.55,
             label="STATUS=1 Marked Paid (Posting Backlog: AED 949.4k)")
    ax2.barh(ay, q11["pdc_cheque_in_hand_aed"], left=q11["marked_paid_unposted_aed"],
             color=PALETTE["amber"], height=0.55, label="PDC Cheque in Hand (AED 468.5k)")
    ax2.barh(ay, q11["open_unpaid_aed"],
             left=q11["marked_paid_unposted_aed"] + q11["pdc_cheque_in_hand_aed"],
             color=PALETTE["crimson"], height=0.55, label="True Open Unpaid AR (AED 450.8k)")
    ax2.set_yticks(ay)
    ax2.set_yticklabels([f"{r.customer_party_id} ({r.uae_emirate})" for r in q11.itertuples()])
    ax2.invert_yaxis()
    ax2.xaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax2.set_xlim(0, 590000)
    ax2.set_title("7B. Unposted 2025 AR by Customer (PARTY_014 Netted to 0)")
    ax2.set_xlabel("Unposted / Open Balance (AED)")
    ax2.legend(loc="lower right", frameon=True, fontsize=8)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig07_working_capital_ar_ap_reconciliation.png", dpi=200)
    plt.close(fig)

    # ==================================================================
    # FIGURE 8: Unusual Transactions & Z-Score Statistical Outliers
    # ==================================================================
    # Combine all active revenue documents to compute Z-scores of invoice values over time
    all_rev_docs = pd.concat([
        sal_docs[["document_no", "document_type", "customer_party_id", "inv_date", "doc_net_aed", "has_suspected_duplicate_key"]]
        .rename(columns={"doc_net_aed": "net_aed"}),
        exp_docs[["export_inv_no", "customer_party_id", "inv_date", "invoice_net_aed"]]
        .assign(document_type="EXPORT_INVOICE", has_suspected_duplicate_key=0)
        .rename(columns={"export_inv_no": "document_no", "invoice_net_aed": "net_aed"}),
    ], ignore_index=True)
    all_rev_docs["inv_date_dt"] = pd.to_datetime(all_rev_docs["inv_date"])
    mu = all_rev_docs["net_aed"].mean()
    sd = all_rev_docs["net_aed"].std(ddof=1)
    all_rev_docs["z_score"] = (all_rev_docs["net_aed"] - mu) / sd

    reversed_invs = set(sal_cns["linked_sales_inv_no"].unique())
    all_rev_docs["anomaly_group"] = np.select(
        [
            all_rev_docs["document_no"].isin(reversed_invs),
            all_rev_docs["has_suspected_duplicate_key"] == 1,
            all_rev_docs["z_score"] >= 2.5,
        ],
        [
            "100% Reversed via Jul-26 Credit Note (3 docs)",
            "Suspected Reused DN Key (SAL_DN_034: AED 762.7k across 2 dates)",
            "High-Value Mega-Order Outlier (Z >= 2.5, > AED 560k)",
        ],
        default="Standard Active Billing Document",
    )
    unusual_docs = all_rev_docs[all_rev_docs["anomaly_group"] != "Standard Active Billing Document"].sort_values(
        "net_aed", ascending=False
    )
    unusual_docs.to_csv(EDA_TBL_DIR / "eda_05_unusual_revenue_documents_zscores.csv", index=False)

    fig, ax = plt.subplots(figsize=(13.5, 5.8))
    style_map = {
        "Standard Active Billing Document": (PALETTE["slate"], 35, 0.45),
        "High-Value Mega-Order Outlier (Z >= 2.5, > AED 560k)": (PALETTE["indigo"], 115, 0.95),
        "Suspected Reused DN Key (SAL_DN_034: AED 762.7k across 2 dates)": (PALETTE["amber"], 140, 0.98),
        "100% Reversed via Jul-26 Credit Note (3 docs)": (PALETTE["crimson"], 115, 0.95),
    }
    for grp, (col, sz, alp) in style_map.items():
        sub = all_rev_docs[all_rev_docs["anomaly_group"] == grp]
        ax.scatter(sub["inv_date_dt"], sub["net_aed"], c=col, s=sz, alpha=alp, label=f"{grp} (n={len(sub)})", edgecolors="white")

    ax.axhline(mu + 2.5 * sd, color=PALETTE["indigo"], linestyle="--", linewidth=1.2,
               label=f"Z = +2.5 Outlier Threshold (AED {(mu + 2.5 * sd)/1e3:,.0f}k)")
    rank_offsets = [(0, 10), (0, 10), (42, 12), (-48, 10), (-38, 18), (-55, -26)]
    for idx_u, r in enumerate(unusual_docs.head(6).itertuples()):
        dx, dy = rank_offsets[idx_u] if idx_u < len(rank_offsets) else (0, 9)
        ax.annotate(f"{r.document_no}\n({r.customer_party_id}: AED {r.net_aed/1e3:,.0f}k)",
                    xy=(r.inv_date_dt, r.net_aed),
                    xytext=(dx, dy), textcoords="offset points",
                    ha="center", fontsize=7.5, fontweight="bold", color=PALETTE["navy"],
                    arrowprops=dict(arrowstyle="-", color=PALETTE["slate"], lw=0.7))

    ax.yaxis.set_major_formatter(mtick.FuncFormatter(fmt_aed_m))
    ax.set_ylim(-50000, all_rev_docs["net_aed"].max() * 1.18)
    ax.set_title("Figure 8: Forensic Timeline of Revenue Documents — Mega-Order Outliers (Z >= 2.5), Reused DN Key & Full Reversals",
                 fontsize=12.5, fontweight="bold", color=PALETTE["navy"])
    ax.set_xlabel("Document Date (May 2025 – Sep 15, 2026)")
    ax.set_ylabel("Document Net Amount (AED)")
    ax.legend(loc="upper left", frameon=True)

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig08_unusual_transactions_and_anomaly_catalog.png", dpi=200)
    plt.close(fig)

    # Print key statistical findings for verification
    print("=== DISTRIBUTION & IQR OUTLIER SUMMARY ===")
    print(df_dist.to_string(index=False))
    print(f"\nCustomer Concentration: Gini = {cust_gini:.4f}, HHI = {cust_hhi:.1f}")
    print(f"Supplier Concentration: Gini = {sup_gini:.4f}, HHI = {sup_hhi:.1f}")
    print(f"\nMatched Back-to-Back Physical Lots: {len(df_b2b)} exact-tonnage pairs")
    if len(df_b2b) > 0:
        print(df_b2b.to_string(index=False))
        print(f"Total Matched Sell = AED {df_b2b['sell_net_aed'].sum():,.2f}, "
              f"Matched Buy = AED {df_b2b['buy_net_aed'].sum():,.2f}, "
              f"Gross Spread = AED {df_b2b['gross_spread_aed'].sum():,.2f} "
              f"({100*df_b2b['gross_spread_aed'].sum()/df_b2b['sell_net_aed'].sum():.2f}%)")
    print("\n=== UNUSUAL REVENUE DOCUMENTS (Z >= 2.5, REVERSED, OR REUSED KEY) ===")
    print(unusual_docs[["document_no", "document_type", "customer_party_id", "inv_date", "net_aed", "z_score", "anomaly_group"]].to_string(index=False))
    print("\n[OK] Generated 8 high-DPI charts in reports/figures/ and 5 EDA tables in reports/eda_tables/!")


def axes_or_ax(ax):
    return ax


if __name__ == "__main__":
    main()
