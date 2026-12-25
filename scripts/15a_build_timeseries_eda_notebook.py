"""
Phase 3 — Build & Execute Advanced Time-Series EDA & Structural-Break Notebook
==============================================================================
Generates and executes `notebooks/02_time_series_eda_and_structural_breaks.ipynb`,
exports `reports/figures/fig09_timeseries_structural_breaks_and_acf.png` and
`reports/eda_tables/phase3_timeseries_diagnostics.csv`, and writes the
comprehensive EDA & Forecasting Feasibility Report to
`docs/24_time_series_eda_and_forecasting_feasibility.md`.

Preserves existing `00_data_cleaning_and_preparation.ipynb` and
`01_exploratory_data_analysis.ipynb` 100% untouched.

Usage:
    .venv/bin/python scripts/15a_build_timeseries_eda_notebook.py
"""

from __future__ import annotations

import base64
import contextlib
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nbformat
import numpy as np
import pandas as pd
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook, new_output
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TS_CSV = PROJECT_ROOT / "reports" / "sql_results" / "vw_monthly_financial_timeseries.csv"
NB_PATH = PROJECT_ROOT / "notebooks" / "02_time_series_eda_and_structural_breaks.ipynb"
FIG_OUT = PROJECT_ROOT / "reports" / "figures" / "fig09_timeseries_structural_breaks_and_acf.png"
DIAG_CSV = PROJECT_ROOT / "reports" / "eda_tables" / "phase3_timeseries_diagnostics.csv"
REPORT_MD = PROJECT_ROOT / "docs" / "24_time_series_eda_and_forecasting_feasibility.md"


CELLS_SPEC: list[tuple[str, str]] = [
    ("md", """# Phase 3 — Advanced Time-Series Exploratory Data Analysis & Structural-Break Diagnostics
## Preparing the Financial Time Series (`vw_monthly_financial_timeseries`) for Predictive Modeling

**Objective:** Examine monthly financial dynamics across revenue channels, steel procurement waves, and verified operating expenses (`2025-04` through `2026-09*`, Option B public-safe generalized portfolio edition) before selecting or fitting any forecasting models.

### Core Analytical Questions
1. **Period Completeness & Continuity:** Are there missing calendar months between `2025-04` and `2026-09`, and how must the partial 15-day `2026-09` month (`is_complete_month = 0`) be handled to prevent downward training bias?
2. **Structural Breaks vs. Outliers:** How do the **February 2026 KSA Export Halt** and the **August–September 2026 Uninvoiced Delivery Note Billing Shift** alter series stationarity and channel composition?
3. **Volatility, Autocorrelation & Cross-Lags:** Which series exhibit smooth persistence versus lumpy deal clustering (e.g., March 2026 wholesale spike -> April 2026 air-pocket & lagged commission payout)?
4. **Forecasting Feasibility Gate:** Given `16` complete active revenue months (`2025-05`–`2026-08`), which statistical models are mathematically defensible, and why must 12-month annual seasonality (`m = 12`) and Net Profit / Full Cash Flow forecasting be explicitly ruled out?"""),

    ("code", """from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from scipy import stats

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
ts = pd.read_csv(PROJECT_ROOT / "reports" / "sql_results" / "vw_monthly_financial_timeseries.csv")

# Verify continuous monthly calendar spine (zero missing calendar months)
expected_spine = pd.period_range(ts["reporting_month"].min(), ts["reporting_month"].max(), freq="M").astype(str).tolist()
missing_months = sorted(set(expected_spine) - set(ts["reporting_month"]))
print(f"Loaded {len(ts)} monthly rows ({ts['reporting_month'].min()} -> {ts['reporting_month'].max()})")
print(f"Missing calendar months in spine: {len(missing_months)} {missing_months}")

# Separate complete revenue months (2025-05 .. 2026-08, n=16) from pre-revenue setup (2025-04) & partial cutoff (2026-09)
rev_complete = ts[(ts["reporting_month"] >= "2025-05") & (ts["is_complete_month"] == 1)].copy().reset_index(drop=True)
proc_complete = ts[(ts["reporting_month"] >= "2025-05") & (ts["is_complete_month"] == 1)].copy().reset_index(drop=True)
opex_complete = ts[ts["is_complete_month"] == 1].copy().reset_index(drop=True)

print(f"Complete active revenue months (2025-05..2026-08): n = {len(rev_complete)}")
ts[["reporting_month", "is_complete_month", "business_regime", "net_domestic_revenue_aed", "export_revenue_aed", "total_net_revenue_aed", "total_procurement_aed", "total_verified_opex_aed"]]"""),

    ("md", """---
## 1. Statistical Diagnostics: Volatility (CV), Skewness, Autocorrelation (ACF) & Trend Tests

Below we compute summary diagnostics across all **5 candidate forecasting series** strictly on complete calendar months (`is_complete_month = 1`) so partial September 2026 (`15` days) never distorts variance, autocorrelation, or slope estimates."""),

    ("code", """def acf_lag(series: pd.Series, lag: int) -> float:
    s = pd.Series(series).dropna().astype(float)
    if len(s) <= lag + 2 or s.std(ddof=1) == 0:
        return np.nan
    return float(s.autocorr(lag=lag))

series_map = [
    ("Total Net Sales Revenue", rev_complete["total_net_revenue_aed"], "2025-05..2026-08"),
    ("UAE Domestic Net Sales", rev_complete["net_domestic_revenue_aed"], "2025-05..2026-08"),
    ("KSA Export Sales (Zero-Rated)", rev_complete["export_revenue_aed"], "2025-05..2026-08"),
    ("Total Steel Procurement", proc_complete["total_procurement_aed"], "2025-05..2026-08"),
    ("Verified Operating Expenses", opex_complete["total_verified_opex_aed"], "2025-04..2026-08"),
]

diag_rows = []
for name, s, window in series_map:
    arr = s.astype(float).values
    t_idx = np.arange(len(arr))
    slope, _, _, p_val, _ = stats.linregress(t_idx, arr)
    spearman_r, spearman_p = stats.spearmanr(t_idx, arr)
    q1, med, q3 = np.percentile(arr, [25, 50, 75])
    iqr = q3 - q1
    iqr_outliers = int(((arr > q3 + 1.5 * iqr) | (arr < q1 - 1.5 * iqr)).sum())
    diag_rows.append({
        "series_name": name,
        "complete_window": window,
        "n_months": len(arr),
        "mean_aed": round(float(arr.mean()), 2),
        "median_aed": round(float(med), 2),
        "std_aed": round(float(arr.std(ddof=1)), 2),
        "cv_ratio": round(float(arr.std(ddof=1) / max(arr.mean(), 1e-9)), 2),
        "skewness": round(float(pd.Series(arr).skew()), 2),
        "acf_lag1": round(acf_lag(pd.Series(arr), 1), 3),
        "acf_lag3": round(acf_lag(pd.Series(arr), 3), 3),
        "ols_monthly_slope_aed": round(float(slope), 2),
        "trend_p_value": round(float(p_val), 4),
        "spearman_trend_rho": round(float(spearman_r), 3),
        "iqr_high_months": iqr_outliers,
        "zero_months": int((arr == 0).sum()),
    })

diag_df = pd.DataFrame(diag_rows)
diag_df"""),

    ("md", """---
## 2. Structural-Break & Cross-Correlation Analysis

Rather than blindly treating sharp jumps or drops as data errors, we test the **three documented operational regime changes** in the dataset:
1. **Structural Break A — February 2026 KSA Export Halt:** Active export regime (`2025-05`–`2026-01`, `9` months) vs. post-halt regime (`2026-02`–`2026-08`, `7` complete months + `2026-09*` = `AED 0.00`).
2. **Structural Break B — UAE Domestic Pivot & Aug–Sep 2026 Delivery Note Shift:** UAE domestic sales scaled from `AED 372.6k/month` (`2025-05`–`2026-01`) to `AED 1,376.4k/month` (`2026-02`–`2026-08`, **`3.69x` expansion**), with `100%` of August–September 2026 domestic volume billed on Delivery Notes (`SAL_DN`).
3. **Lagged Revenue -> Commission Expense Relationship:** Testing lag-0 vs. lag-1 correlation between monthly Net Sales and monthly Sales Commissions (`March 2026` record sales -> `April 2026` commission payout)."""),

    ("code", """pre_halt = rev_complete[rev_complete["reporting_month"] <= "2026-01"]
post_halt = rev_complete[rev_complete["reporting_month"] >= "2026-02"]

t_dom, p_dom = stats.ttest_ind(post_halt["net_domestic_revenue_aed"], pre_halt["net_domestic_revenue_aed"], equal_var=False)
u_dom, pu_dom = stats.mannwhitneyu(post_halt["net_domestic_revenue_aed"], pre_halt["net_domestic_revenue_aed"], alternative="two-sided")

# Lag-0 vs Lag-1 correlation between Monthly Net Revenue and Sales Commissions
lag0_r, lag0_p = stats.pearsonr(rev_complete["total_net_revenue_aed"], rev_complete["commission_opex_aed"])
lag1_r, lag1_p = stats.pearsonr(rev_complete["total_net_revenue_aed"].iloc[:-1], rev_complete["commission_opex_aed"].iloc[1:])

print(f"Regime Shift 1 (KSA Exports): May25-Jan26 Mean = AED {pre_halt['export_revenue_aed'].mean():,.2f}/mo -> Feb26-Aug26 Mean = AED {post_halt['export_revenue_aed'].mean():,.2f}/mo (100% halt)")
print(f"Regime Shift 2 (UAE Domestic): May25-Jan26 Mean = AED {pre_halt['net_domestic_revenue_aed'].mean():,.2f}/mo -> Feb26-Aug26 Mean = AED {post_halt['net_domestic_revenue_aed'].mean():,.2f}/mo (Welch t={t_dom:.2f}, p={p_dom:.4f}; Mann-Whitney p={pu_dom:.4f})")
print(f"Revenue -> Commission OpEx Correlation: Same-Month Lag-0 r = {lag0_r:.3f} (p={lag0_p:.4f}) vs. 1-Month Lag-1 r = {lag1_r:.3f} (p={lag1_p:.4f})")"""),

    ("md", """---
## 3. Four-Panel Time-Series & Structural-Break Visualization

We plot:
- **Panel A:** Monthly Net Sales by Regime & Channel (`Tax Invoices`, `Uninvoiced Delivery Notes`, `KSA Exports`) with vertical structural-break markers and partial `2026-09*` 30-day pace projection.
- **Panel B:** Procurement Waves vs. Revenue (`3-Month Rolling Averages` smoothing bulk Chinese mill shipment arrivals).
- **Panel C:** Autocorrelation (`Lags 1..5`) across Total Net Revenue, Domestic Sales, Procurement, and Verified OpEx.
- **Panel D:** Lag-1 Revenue (`Month t-1`) vs. Verified OpEx (`Month t`) confirming the 1-month commission settlement lag."""),

    ("code", """sns.set_theme(style="whitegrid", context="notebook")
PAL = {"blue": "#0284C7", "teal": "#0D9488", "amber": "#D97706", "indigo": "#4F46E5", "crimson": "#DC2626", "navy": "#0F172A", "slate": "#64748B"}
fmt_m = mtick.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M" if abs(x) >= 1e6 else f"{x/1e3:.0f}k")

rev_all = ts[ts["reporting_month"] >= "2025-05"].copy().reset_index(drop=True)
fig, axes = plt.subplots(2, 2, figsize=(15, 9.8))
fig.suptitle("Phase 3 Time-Series Diagnostics: Structural Breaks, Rolling Procurement Waves & Lagged Dynamics (Option B)",
             fontsize=13.5, fontweight="bold", y=0.98)

# Panel A: Revenue Channels + Structural Breaks
ax = axes[0, 0]
x = np.arange(len(rev_all))
dom_inv_net = rev_all["dom_tax_invoice_net_aed"] - rev_all["sales_return_cn_net_aed"]
ax.bar(x, dom_inv_net, color=PAL["blue"], width=0.66, label="UAE Tax Invoices (Net of CN)")
ax.bar(x, rev_all["dom_delivery_note_net_aed"], bottom=dom_inv_net, color=PAL["amber"], width=0.66, label="UAE Uninvoiced DNs (Aug-Sep 26)")
ax.bar(x, rev_all["export_revenue_aed"], bottom=dom_inv_net + rev_all["dom_delivery_note_net_aed"], color=PAL["teal"], width=0.66, label="KSA Exports (Halted Feb-26)")
ax.plot(x[:-1], rev_all["total_net_revenue_aed"].iloc[:-1].rolling(3, min_periods=1).mean(), color=PAL["navy"], marker="o", lw=2, markersize=4, label="3M Rolling Avg (Complete Months)")
ax.axvline(8.5, color=PAL["crimson"], ls="--", lw=1.4, label="Break 1: Export Halt (Feb-26)")
ax.axvline(14.5, color=PAL["amber"], ls=":", lw=1.6, label="Break 2: DN Regime (Aug-26)")
ax.set_xticks(x)
ax.set_xticklabels([m + ("*" if m == "2026-09" else "") for m in rev_all["reporting_month"]], rotation=45, ha="right", fontsize=8.5)
ax.yaxis.set_major_formatter(fmt_m)
ax.set_title("A. Monthly Net Sales & Documented Structural Breaks")
ax.legend(loc="upper left", fontsize=7.6)

# Panel B: Rolling 3M Revenue vs Steel Procurement Waves
ax = axes[0, 1]
ax.plot(x[:-1], rev_complete["total_net_revenue_aed"], color=PAL["blue"], alpha=0.35, ls="--", label="Monthly Net Sales (Complete)")
ax.plot(x[:-1], rev_complete["total_net_revenue_aed"].rolling(3, min_periods=1).mean(), color=PAL["blue"], lw=2.3, marker="o", markersize=4, label="3M Rolling Net Sales")
ax.plot(x[:-1], proc_complete["total_procurement_aed"].rolling(3, min_periods=1).mean(), color=PAL["indigo"], lw=2.3, marker="s", markersize=4, label="3M Rolling Steel Procurement")
ax.set_xticks(x[:-1])
ax.set_xticklabels(rev_complete["reporting_month"], rotation=45, ha="right", fontsize=8.5)
ax.yaxis.set_major_formatter(fmt_m)
ax.set_title("B. 3-Month Rolling Revenue vs. Lumpy Mill Procurement Waves")
ax.legend(loc="upper left", fontsize=8)

# Panel C: Sample Autocorrelation (Lags 1..5)
ax = axes[1, 0]
lags = np.arange(1, 6)
w = 0.2
for idx_s, (lbl, ser, col) in enumerate([
    ("Total Net Sales", rev_complete["total_net_revenue_aed"], PAL["blue"]),
    ("UAE Domestic Sales", rev_complete["net_domestic_revenue_aed"], PAL["teal"]),
    ("Steel Procurement", proc_complete["total_procurement_aed"], PAL["indigo"]),
    ("Verified OpEx", opex_complete["total_verified_opex_aed"], PAL["amber"]),
]):
    acfs = [acf_lag(ser, int(L)) for L in lags]
    ax.bar(lags + (idx_s - 1.5) * w, acfs, width=w, color=col, label=lbl)
conf = 1.96 / np.sqrt(len(rev_complete))
ax.axhline(conf, color=PAL["slate"], ls="--", lw=1, label=f"95% White-Noise Band (+/-{conf:.2f})")
ax.axhline(-conf, color=PAL["slate"], ls="--", lw=1)
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(lags)
ax.set_xticklabels([f"Lag {L}m" for L in lags])
ax.set_ylim(-0.75, 0.85)
ax.set_title("C. Sample Autocorrelation Function (ACF, Complete Months)")
ax.legend(loc="upper right", fontsize=7.8)

# Panel D: Lag-1 Net Sales (t-1) vs Next-Month Commission & Total OpEx (t)
ax = axes[1, 1]
prev_rev = rev_complete["total_net_revenue_aed"].iloc[:-1].values
next_comm = rev_complete["commission_opex_aed"].iloc[1:].values
next_months = rev_complete["reporting_month"].iloc[1:].values
ax.scatter(prev_rev, next_comm, color=PAL["crimson"], s=65, alpha=0.88, edgecolors="white", zorder=3)
m_fit, b_fit = np.polyfit(prev_rev, next_comm, 1)
xs = np.linspace(prev_rev.min(), prev_rev.max(), 50)
ax.plot(xs, m_fit * xs + b_fit, color=PAL["navy"], ls="--", lw=1.6, label=f"Lag-1 OLS Fit (r = {lag1_r:.2f}, p = {lag1_p:.4f})")
for rx, cy, ym_lbl in zip(prev_rev, next_comm, next_months):
    if cy > 20000 or rx > 3000000:
        ax.annotate(ym_lbl, (rx, cy), xytext=(5, 5), textcoords="offset points", fontsize=8, fontweight="bold")
ax.xaxis.set_major_formatter(fmt_m)
ax.yaxis.set_major_formatter(fmt_m)
ax.set_xlabel("Prior Month Net Sales Revenue (Month t-1, AED)")
ax.set_ylabel("Current Month Sales Commission Paid (Month t, AED)")
ax.set_title("D. Lag-1 Revenue -> Next-Month Commission Settlement Proof")
ax.legend(loc="upper left", fontsize=8.5)

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.show()"""),

    ("md", """---
## 4. Forecasting Feasibility & Model Selection Governance

| Candidate Target | Complete Sample (`n`) | Volatility (`CV`) | Feasibility Verdict | Modeling Rules & Guardrails |
| :--- | :---: | :---: | :---: | :--- |
| **1. Monthly Net Sales Revenue** | `16` (`2025-05`–`2026-08`) | `1.09` | **SUPPORTED (3M–6M Primary)** | Exclude partial `2026-09` from fitting; benchmark Naive, Lag-3 Seasonal Naive, 3M Moving Average, SES, Holt Linear & Damped Holt via rolling-origin backtesting; report 80%/95% intervals |
| **2. UAE Domestic Net Sales** | `16` (`2025-05`–`2026-08`) | `1.37` | **SUPPORTED (3M–6M Primary)** | Captures the `2026` domestic wholesale pivot (`Spearman rho = +0.624`); evaluate smoothing & damped trend models against Naive baseline |
| **3. KSA Export Revenue** | `16` (`7` active + `9` zero) | `1.85` | **STRUCTURAL-BREAK REGIME** | `AED 0` across all months from `2026-02` to `2026-09*`; active status-quo baseline is `AED 0/month` unless export operations explicitly resume |
| **4. Steel Procurement Spend** | `16` (`2025-05`–`2026-08`) | `0.92` | **SUPPORTED (Wide Intervals)** | Lumpy bulk Chinese mill arrivals create high variance; lag-3 / moving-average baselines outperform aggressive linear extrapolation |
| **5. Verified Operating Expenses** | `17` (`2025-04`–`2026-08`) | `0.74` | **SUPPORTED (3M–6M Primary)** | Highly persistent (`ACF(1) = +0.769`, `p = 0.0339`); exclude `2026-09` where expenses had not yet been posted |
| **6. Annual Seasonality (`m = 12`)** | `< 24` months | — | **NOT DEFENSIBLE YET** | `16–17` months is below the `24`-month (`2`-cycle) minimum required for `m = 12` Seasonal Naive or `m = 12` Holt-Winters |
| **7. Net Profit & Complete Cash Flow** | Missing COGS/Cash | — | **UNSUPPORTED (PROHIBITED)** | Missing closing physical stock, 2026 AR/AP cash ledgers, rent & depreciation; never forecast fabricated profit |"""),
]


def build_and_run_phase3() -> None:
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    FIG_OUT.parent.mkdir(parents=True, exist_ok=True)
    DIAG_CSV.parent.mkdir(parents=True, exist_ok=True)

    nb = new_notebook()
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11", "mimetype": "text/x-python", "file_extension": ".py"},
    }

    ns: dict = {}
    exec_idx = 1
    saved_fig = False

    for kind, src in CELLS_SPEC:
        if kind == "md":
            nb.cells.append(new_markdown_cell(src.strip()))
            continue

        code = src.strip()
        cell = new_code_cell(code)
        cell.execution_count = exec_idx
        stdout_buf = io.StringIO()
        pngs: list[str] = []
        orig_show = plt.show

        def _hook_show(*args, **kwargs):
            nonlocal saved_fig
            fig = plt.gcf()
            if not saved_fig:
                fig.savefig(FIG_OUT, dpi=180, bbox_inches="tight")
                saved_fig = True
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=145, bbox_inches="tight")
            plt.close(fig)
            pngs.append(base64.b64encode(buf.getvalue()).decode("ascii"))

        plt.show = _hook_show
        lines = code.splitlines()
        last_line = lines[-1].strip()
        body = code
        tail = None
        if lines and not last_line.startswith(("print(", "import ", "from ", "#", "plt.", "sns.", "ax")) and "=" not in last_line:
            body = "\n".join(lines[:-1])
            tail = last_line

        try:
            with contextlib.redirect_stdout(stdout_buf):
                if body.strip():
                    exec(compile(body, f"<p3_cell_{exec_idx}>", "exec"), ns)
                val = eval(compile(tail, f"<p3_expr_{exec_idx}>", "eval"), ns) if tail else None
        finally:
            plt.show = orig_show

        outputs = []
        if stdout_buf.getvalue():
            outputs.append(new_output("stream", name="stdout", text=stdout_buf.getvalue()))
        for b64 in pngs:
            outputs.append(new_output("display_data", data={"image/png": b64, "text/plain": "<Figure>"}, metadata={}))
        if isinstance(val, pd.DataFrame):
            outputs.append(
                new_output(
                    "execute_result",
                    execution_count=exec_idx,
                    data={"text/plain": val.to_string(index=False), "text/html": val.to_html(index=False)},
                    metadata={},
                )
            )
        cell.outputs = outputs
        nb.cells.append(cell)
        exec_idx += 1

    nbformat.validate(nb)
    nbformat.write(nb, NB_PATH)

    diag_df: pd.DataFrame = ns["diag_df"]
    diag_df.to_csv(DIAG_CSV, index=False)

    # Write Markdown report
    md = [
        "# Phase 3 — Advanced Time-Series EDA, Structural Breaks & Forecasting Feasibility Report",
        "",
        "> **Executed Notebook:** [`notebooks/02_time_series_eda_and_structural_breaks.ipynb`](../notebooks/02_time_series_eda_and_structural_breaks.ipynb)  ",
        "> **Diagnostic Figure:** [`reports/figures/fig09_timeseries_structural_breaks_and_acf.png`](../reports/figures/fig09_timeseries_structural_breaks_and_acf.png)  ",
        "> **Diagnostic Table:** [`reports/eda_tables/phase3_timeseries_diagnostics.csv`](../reports/eda_tables/phase3_timeseries_diagnostics.csv)",
        "",
        "## 1. Time-Series Continuity & Period Completeness",
        "",
        "- **Zero Missing Months:** Across the `18`-month analytical spine (`2025-04` through `2026-09`) in `vw_monthly_financial_timeseries`, **`0` calendar months are missing**.",
        "- **Pre-Revenue Setup (`2025-04`):** Records initial administrative/setup OpEx (`AED 6,745.60` Option B) prior to first commercial steel billing in `2025-05`.",
        "- **Partial Cutoff Month (`2026-09`, 15 days only):** Flagged `is_complete_month = 0`. Although 15-day September sales (`AED 1,327,480.83` Option B) already exceeded full-month August (`AED 1,157,334.83`), September expenses had not yet been posted (`AED 0.00`) and half-month totals cannot be mixed with 30-day months during statistical model fitting. **Rule:** All forecasting models train exclusively on complete calendar months (`is_complete_month = 1`, through `2026-08`), using `2026-09*` strictly as an out-of-sample 15-day run-rate check.",
        "",
        "## 2. Summary Statistical Diagnostics (Complete Months Only)",
        "",
        "| Series | Window | `n` | Mean (AED) | Median (AED) | Std Dev (AED) | CV | Skew | ACF(1) | OLS Slope/Mo | Trend `p` |",
        "| :--- | :---: | --: | ---: | ---: | ---: | --: | ---: | ---: | ---: | ---: |",
    ]
    for r in diag_df.itertuples():
        md.append(
            f"| **{r.series_name}** | `{r.complete_window}` | {r.n_months} | {r.mean_aed:,.2f} | {r.median_aed:,.2f} | "
            f"{r.std_aed:,.2f} | {r.cv_ratio:.2f} | {r.skewness:.2f} | {r.acf_lag1:.3f} | {r.ols_monthly_slope_aed:+,.2f} | {r.trend_p_value:.4f} |"
        )

    md.extend([
        "",
        "## 3. Documented Structural Breaks & Operational Dynamics",
        "",
        "1. **February 2026 KSA Overland Export Halt (Permanent Regime Shift):** Zero-rated exports to Riyadh averaged `AED 643,458.77/month` across `2025-05`–`2026-01` (`9` active months), then dropped to **`AED 0.00`** across every subsequent month (`2026-02`–`2026-09*`). Any forecasting model that ignores this regime break and extrapolates 2025 export levels into late 2026 would severely overstate export revenue.",
        "2. **UAE Domestic Wholesale Expansion & Aug–Sep 2026 Delivery Note Shift:** Complete-month UAE domestic net sales rose **`3.69x`** from `AED 372,621.84/month` (`May 2025–Jan 2026`) to `AED 1,376,400.51/month` (`Feb–Aug 2026`). In `2026-08` and `2026-09*`, `100%` of domestic dispatches (`37` documents, `AED 2.48M` Option B net) were recorded on uninvoiced Delivery Notes (`SAL_DN`); including `SAL_DN` inside `vw_monthly_financial_timeseries` preserves true operational revenue continuity while surfacing the VAT billing control gap.",
        f"3. **March 2026 Mega-Deal Spike & Lag-1 Commission Proof:** March 2026 (`AED 4.31M` Option B) represents a genuine wholesale deal cluster (not a data error), followed by an April 2026 order air-pocket (`AED 56.5k`) and a 1-month lagged commission payout (`Lag-1 Pearson r = {ns['lag1_r']:.3f}, p = {ns['lag1_p']:.4f}` vs. same-month `Lag-0 r = {ns['lag0_r']:.3f}`).",
        "",
        "## 4. Forecasting Feasibility Matrix & Methodological Guardrails",
        "",
        "- **Supported Primary Horizons:** **3-Month and 6-Month forecasts** across `Total Net Sales Revenue`, `UAE Domestic Net Sales`, `KSA Export Sales` (regime-aware baseline), `Total Steel Procurement`, and `Verified Operating Expenses`. A **12-Month horizon** is reported only as a wide-interval illustrative planning projection with explicit sample-size warnings (`n = 16` complete revenue months).",
        "- **Seasonality Gate (`m = 12` Excluded):** Standard annual seasonal models (`Seasonal Naive m=12`, `Holt-Winters m=12`) mathematically require at least `24` complete monthly observations (`2` full seasonal cycles) to initialize seasonal indices. With `16–17` complete months, forcing `m = 12` causes severe overfitting; we evaluate `Quarterly Lag-3 Naive (m=3)` and `Holt-Winters (m=4)` only as empirical benchmarks in backtesting and verify whether simpler level/damped-smoothing models dominate.",
        "- **Accounting Prohibitions Enforced:** Net Profit, Gross Profit, and Complete Cash Flow are **not forecast** because opening/closing physical stock counts, post-Jan-2026 line-level COGS, 2026 AR/AP cash sub-ledgers, rent, and depreciation are absent from the source workbook.",
    ])
    REPORT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[OK] Built & executed {NB_PATH.relative_to(PROJECT_ROOT)} ({len(nb.cells)} cells)")
    print(f"[OK] Saved diagnostic chart -> {FIG_OUT.relative_to(PROJECT_ROOT)}")
    print(f"[OK] Wrote feasibility report -> {REPORT_MD.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    build_and_run_phase3()
