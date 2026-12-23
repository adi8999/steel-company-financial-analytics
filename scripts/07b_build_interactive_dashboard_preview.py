"""
Phase 7B (Enhanced) - Generate 11-Page Interactive Power BI Dashboard Preview
=============================================================================
Outputs: `dashboard/interactive_powerbi_preview.html` (100% offline, zero CDN deps)

Preserves all 6 original pages intact, upgrades Pages 2-5 with safe MoM & matched-window
YoY growth analytics (`May-Aug`), adds custom floating hover tooltips, From/To date-range
filtering, searchable transaction-level drill-down tables, and adds 5 new analytical pages:
  Page 7:  Inventory & Order Analysis (Import Stock Snapshot, Open vs Completed Orders, Missing-Data Disclosures)
  Page 8:  Receivables & Payables (Due-Date Aging 0-30 / 31-60 / 61-90 / >90d + As-Of Date Toggle)
  Page 9:  Customer & Supplier Concentration (Top 10, Top 5 Risk Banners, Monthly Trends, Declining/Dormant Accounts)
  Page 10: Cash Flow Analysis (Recorded Payment Movements Only + Explicit Accounting Boundary)
  Page 11: Business Insights & Recommendations (Dynamic 4-Part Insight Cards + Unavailable KPIs Matrix)

Run from project root:
    python3 scripts/07b_build_interactive_dashboard_preview.py
"""

import json
from pathlib import Path
import pandas as pd

PBI_DIR = Path("dashboard/powerbi_model")
SQL_DIR = Path("data/processed/sql_tables")
EDA_DIR = Path("reports/eda_tables")
OUT_HTML = Path("dashboard/interactive_powerbi_preview.html")


def df_to_records(path: Path) -> list[dict]:
    df = pd.read_csv(path)
    return json.loads(df.to_json(orient="records"))


def main() -> None:
    voided = pd.read_csv(SQL_DIR / "voided_sales_invoices.csv")
    # Aggregate matchedLots to category level (zero individual lot fingerprints in public HTML!)
    lots_df = pd.read_csv(EDA_DIR / "eda_03_matched_back_to_back_physical_lots.csv")
    lots_cat = (
        lots_df.groupby("product_category", as_index=False)
        .agg(
            lots=("matched_mt", "count"),
            matched_mt=("matched_mt", "sum"),
            buy_net_aed=("buy_net_aed", "sum"),
            sell_net_aed=("sell_net_aed", "sum"),
            gross_spread_aed=("gross_spread_aed", "sum"),
        )
    )
    lots_cat["gross_margin_pct"] = (100.0 * lots_cat["gross_spread_aed"] / lots_cat["sell_net_aed"]).round(2)
    payload = {
        "parties": df_to_records(PBI_DIR / "dim_counterparty.csv"),
        "products": df_to_records(PBI_DIR / "dim_product_category.csv"),
        "sales": df_to_records(PBI_DIR / "fact_sales_unified.csv"),
        "proc": df_to_records(PBI_DIR / "fact_procurement_unified.csv"),
        "exp": df_to_records(PBI_DIR / "fact_expenses_unified.csv"),
        "pay": df_to_records(PBI_DIR / "fact_payments_and_balances.csv"),
        "matchedLots": json.loads(lots_cat.to_json(orient="records")),
        "bilateral": df_to_records(EDA_DIR / "eda_06_bilateral_dual_role_netting_simulation.csv"),
        "meta": {
            "cutoffDate": "2026-09-15",
            "cutoffMonth": "2026-09",
            "voidedInvoiceCount": int(len(voided)),
            "usdPeg": 3.6725,
            "edition": "Option B — Public-Safe Generalized Portfolio Edition",
        },
    }
    json_str = json.dumps(payload, separators=(",", ":"))

    html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Steel Company Financial &amp; Operational Analytics — 11-Page Interactive BI Dashboard</title>
<style>
  :root {
    --bg: #F1F5F9; --card: #FFFFFF; --surface: #F8FAFC; --navy: #0F172A; --ink: #1E293B; --slate: #475569;
    --muted: #94A3B8; --border: #E2E8F0; --gridline: #E2E8F0; --track: #EEF2F6; --row-hover: #F8FAFC;
    --sales: #0284C7; --export: #0D9488; --purchase: #4F46E5; --expense: #0F766E;
    --inflow: #059669; --warn: #D97706; --alert: #DC2626;
    --shadow-sm: 0 1px 3px rgba(15,23,42,0.05), 0 1px 2px rgba(15,23,42,0.03);
    --shadow-md: 0 6px 18px rgba(15,23,42,0.09);
  }
  [data-theme="dark"] {
    --bg: #0B1120; --card: #111827; --surface: #1E293B; --navy: #F8FAFC; --ink: #E2E8F0; --slate: #94A3B8;
    --muted: #64748B; --border: #1F2937; --gridline: #1F2937; --track: #1E293B; --row-hover: rgba(56,189,248,0.08);
    --shadow-sm: 0 1px 4px rgba(0,0,0,0.35);
    --shadow-md: 0 8px 24px rgba(0,0,0,0.45);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { max-width: 100%; overflow-x: hidden; }
  body { font-family: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif; background: var(--bg); color: var(--navy); line-height: 1.45; transition: background 0.2s, color 0.2s; -webkit-font-smoothing: antialiased; }
  header { background: linear-gradient(135deg, #090F1E 0%, #152238 55%, #1E293B 100%); color: #fff; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; border-bottom: 1px solid rgba(56,189,248,0.22); }
  header h1 { font-size: 17.5px; font-weight: 700; letter-spacing: -0.15px; }
  header .sub { font-size: 11.8px; color: #CBD5E1; margin-top: 2px; }
  .hdr-right { display: flex; flex-direction: column; align-items: flex-end; gap: 7px; }
  .hdr-badges { display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end; }
  .hdr-tools { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
  .tool-btn { background: rgba(255,255,255,0.09); border: 1px solid rgba(255,255,255,0.22); color: #F1F5F9; padding: 5px 10px; border-radius: 6px; font-size: 11.2px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; transition: background 0.15s, border-color 0.15s, transform 0.12s; }
  .tool-btn:hover { background: rgba(56,189,248,0.24); border-color: #38BDF8; transform: translateY(-1px); }
  .tool-btn:active { transform: translateY(0); }
  header, .guardrail, .slicers, .preset-bar, .chip-bar, main, .gov-footer { width: 100%; max-width: 100%; }
  .badge { background: rgba(14,165,233,0.18); border: 1px solid #38BDF8; color: #E0F2FE; padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 600; max-width: 100%; white-space: normal; }
  .badge-ok { background: rgba(5,150,105,0.2); border-color: #34D399; color: #D1FAE5; }

  nav.tabs { position: sticky; top: 0; z-index: 40; background: #111827; display: flex; overflow-x: auto; max-width: 100%; padding: 0 16px; gap: 2px; border-bottom: 2px solid var(--sales); scrollbar-width: thin; box-shadow: 0 2px 10px rgba(0,0,0,0.14); }
  nav.tabs button { background: transparent; color: #CBD5E1; border: none; padding: 10px 12px; font-size: 12px; font-weight: 600; cursor: pointer; border-bottom: 3px solid transparent; white-space: nowrap; transition: 0.15s; flex-shrink: 0; }
  nav.tabs button:hover { color: #fff; background: rgba(255,255,255,0.07); }
  nav.tabs button.active { color: #fff; border-bottom-color: #38BDF8; background: rgba(2,132,199,0.28); }
  nav.tabs .tag-new { font-size: 9px; background: #0D9488; color: #fff; padding: 1px 5px; border-radius: 4px; margin-left: 4px; vertical-align: middle; }

  .slicers { background: var(--card); border-bottom: 1px solid var(--border); padding: 10px 22px; display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 10px; align-items: end; }
  .slicer { display: flex; flex-direction: column; gap: 3px; }
  .slicer label { font-size: 10px; font-weight: 700; text-transform: uppercase; color: var(--slate); letter-spacing: 0.45px; }
  .slicer select { padding: 6px 8px; border: 1px solid var(--border); border-radius: 6px; font-size: 12px; color: var(--navy); background: var(--surface); width: 100%; transition: border-color 0.15s; }
  .slicer select:focus { outline: none; border-color: var(--sales); }
  .slicer-actions { display: flex; gap: 8px; align-items: center; }
  .btn-reset { padding: 7px 12px; background: #0F172A; color: #fff; border: 1px solid rgba(255,255,255,0.12); border-radius: 6px; font-size: 11.8px; font-weight: 600; cursor: pointer; width: 100%; transition: background 0.15s; }
  [data-theme="dark"] .btn-reset { background: var(--sales); }
  .btn-reset:hover { background: var(--sales); }

  .preset-bar { background: var(--surface); border-bottom: 1px solid var(--border); padding: 7px 22px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; }
  .preset-group { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .preset-lbl { font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.4px; color: var(--slate); margin-right: 2px; }
  .preset-btn { background: var(--card); border: 1px solid var(--border); color: var(--ink); padding: 4px 10px; border-radius: 999px; font-size: 11.2px; font-weight: 600; cursor: pointer; transition: all 0.15s; }
  .preset-btn:hover { border-color: var(--sales); color: var(--sales); }
  .preset-btn.active { background: var(--sales); border-color: var(--sales); color: #fff; }
  .filter-hint { font-size: 11px; color: var(--slate); display: flex; align-items: center; gap: 6px; }
  .filter-hint kbd { background: var(--card); border: 1px solid var(--border); border-radius: 4px; padding: 1px 5px; font-size: 10px; font-family: ui-monospace, monospace; color: var(--ink); }

  .chip-bar { background: rgba(2,132,199,0.08); border-bottom: 1px solid rgba(2,132,199,0.22); padding: 6px 22px; display: none; align-items: center; flex-wrap: wrap; gap: 7px; font-size: 11.3px; }
  .chip-bar.visible { display: flex; }
  .f-chip { display: inline-flex; align-items: center; gap: 6px; background: var(--card); border: 1px solid var(--sales); color: var(--navy); padding: 3px 9px; border-radius: 999px; font-weight: 600; font-size: 11px; }
  .f-chip button { background: none; border: none; color: var(--alert); font-weight: 800; cursor: pointer; font-size: 13px; line-height: 1; padding: 0 2px; }
  .chip-clear { background: transparent; border: none; color: var(--sales); font-weight: 700; font-size: 11.2px; cursor: pointer; text-decoration: underline; margin-left: 4px; }

  .guardrail { background: #FFFBEB; border-bottom: 1px solid #FDE68A; color: #92400E; padding: 7px 22px; font-size: 11.3px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }
  [data-theme="dark"] .guardrail { background: rgba(217,119,6,0.13); border-bottom-color: rgba(245,158,11,0.3); color: #FDE68A; }
  .alert-banner { border-radius: 8px; padding: 11px 14px; margin-bottom: 14px; font-size: 12px; display: flex; gap: 10px; align-items: flex-start; border: 1px solid; }
  .alert-warn { background: #FFFBEB; border-color: #FCD34D; color: #92400E; }
  .alert-danger { background: #FEF2F2; border-color: #FCA5A5; color: #991B1B; }
  .alert-info { background: #EFF6FF; border-color: #93C5FD; color: #1E40AF; }
  [data-theme="dark"] .alert-warn { background: rgba(217,119,6,0.14); border-color: rgba(245,158,11,0.35); color: #FDE68A; }
  [data-theme="dark"] .alert-danger { background: rgba(220,38,38,0.14); border-color: rgba(248,113,113,0.35); color: #FECACA; }
  [data-theme="dark"] .alert-info { background: rgba(2,132,199,0.15); border-color: rgba(56,189,248,0.35); color: #BAE6FD; }

  @keyframes fadeSlideIn { from { opacity: 0; transform: translateY(5px); } to { opacity: 1; transform: translateY(0); } }
  main { padding: 16px 22px 34px; max-width: 1520px; margin: 0 auto; }
  .view-anim { animation: fadeSlideIn 0.22s ease-out; }
  .section-hdr { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 12px; }
  .section-hdr h2 { font-size: 16px; font-weight: 700; color: var(--navy); }
  .section-hdr .sub { font-size: 12px; color: var(--slate); }

  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 12px; margin-bottom: 15px; }
  .kpi-grid-exec { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 15px; }
  @media (max-width: 1120px) { .kpi-grid-exec { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  .kpi { background: var(--card); border: 1px solid var(--border); border-left: 4px solid var(--sales); border-radius: 10px; padding: 12px 14px; box-shadow: var(--shadow-sm); transition: box-shadow 0.16s, transform 0.16s, border-color 0.16s; position: relative; }
  .kpi:hover { box-shadow: var(--shadow-md); transform: translateY(-1px); }
  .kpi[data-tip] { cursor: help; }
  .kpi.teal { border-left-color: var(--export); }
  .kpi.indigo { border-left-color: var(--purchase); }
  .kpi.amber { border-left-color: var(--warn); }
  .kpi.crimson { border-left-color: var(--alert); }
  .kpi.emerald { border-left-color: var(--inflow); }
  .kpi.muted { border-left-color: var(--muted); background: var(--surface); }
  .kpi .lbl { font-size: 10.5px; font-weight: 700; color: var(--slate); text-transform: uppercase; letter-spacing: 0.3px; display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .kpi .val-row { display: flex; justify-content: space-between; align-items: flex-end; gap: 8px; }
  .kpi .val { font-size: 20px; font-weight: 700; margin: 4px 0 3px; color: var(--navy); font-variant-numeric: tabular-nums; }
  .kpi .spark { flex-shrink: 0; opacity: 0.92; }
  .kpi .note { font-size: 11px; color: var(--slate); line-height: 1.38; }

  .mgmt-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 12px; margin-top: 8px; }
  .mgmt-card { background: var(--surface); border: 1px solid var(--border); border-left: 4px solid var(--sales); border-radius: 8px; padding: 11px 13px; display: flex; flex-direction: column; gap: 5px; transition: border-color 0.15s, box-shadow 0.15s; }
  .mgmt-card:hover { box-shadow: var(--shadow-sm); }
  .mgmt-card.warn { border-left-color: var(--warn); }
  .mgmt-card.alert { border-left-color: var(--alert); }
  .mgmt-card.indigo { border-left-color: var(--purchase); }
  .mgmt-card h4 { font-size: 12.5px; color: var(--navy); display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .mgmt-line { font-size: 11.4px; color: var(--ink); line-height: 1.42; }
  .mgmt-line strong { color: var(--navy); }

  .growth-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-bottom: 15px; }
  .growth-card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 11px 14px; display: flex; justify-content: space-between; align-items: center; gap: 10px; box-shadow: var(--shadow-sm); }
  .growth-card .g-title { font-size: 10.8px; font-weight: 700; text-transform: uppercase; color: var(--slate); }
  .growth-card .g-detail { font-size: 11.2px; color: var(--slate); margin-top: 2px; }
  .growth-pill { font-size: 13.5px; font-weight: 700; padding: 4px 10px; border-radius: 6px; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .gp-up { background: #D1FAE5; color: #065F46; }
  .gp-down { background: #FEE2E2; color: #991B1B; }
  .gp-flat { background: var(--track); color: var(--slate); }

  .grid-2 { display: grid; grid-template-columns: 1.35fr 1fr; gap: 14px; margin-bottom: 14px; }
  .grid-2-eq { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 14px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 14px; }
  @media (max-width: 1024px) { .grid-2, .grid-2-eq, .grid-3 { grid-template-columns: 1fr; } }

  .panel { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; overflow: hidden; margin-bottom: 14px; min-width: 0; box-shadow: var(--shadow-sm); }
  .grid-2 .panel, .grid-2-eq .panel, .grid-3 .panel { margin-bottom: 0; }
  .panel h3 { font-size: 13.2px; font-weight: 700; color: var(--navy); margin-bottom: 4px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; }
  .panel h3 span { font-size: 11px; font-weight: 500; color: var(--slate); }
  .panel .p-desc { font-size: 11.2px; color: var(--slate); margin-bottom: 10px; }

  .bar-row { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 11.5px; padding: 3px 5px; border-radius: 6px; transition: background 0.14s, transform 0.12s; }
  .bar-row[data-xfilter] { cursor: pointer; }
  .bar-row[data-xfilter]:hover { background: var(--row-hover); }
  .bar-row.xf-active { background: rgba(2,132,199,0.14); outline: 1px solid rgba(2,132,199,0.45); }
  .bar-lbl { width: 195px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--navy); font-weight: 500; }
  .bar-track { flex: 1; background: var(--track); height: 15px; border-radius: 4px; overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 4px; transition: width 0.25s ease; }
  .bar-val { width: 145px; text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; color: var(--navy); font-size: 11.2px; }

  .tbl-toolbar { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 7px; }
  .tbl-filter-input { padding: 5px 10px; border: 1px solid var(--border); border-radius: 6px; font-size: 11.5px; background: var(--surface); color: var(--navy); min-width: 210px; }
  .tbl-filter-input:focus { outline: none; border-color: var(--sales); }
  .tbl-count { font-size: 11px; color: var(--slate); font-weight: 600; }

  .tbl-wrap { width: 100%; overflow-x: auto; }
  table.tbl { width: 100%; border-collapse: collapse; font-size: 11.6px; }
  table.tbl th { text-align: left; background: var(--surface); color: var(--slate); padding: 7px 8px; border-bottom: 2px solid var(--border); font-weight: 700; white-space: nowrap; user-select: none; }
  table.tbl th.sortable { cursor: pointer; transition: color 0.12s, background 0.12s; }
  table.tbl th.sortable:hover { color: var(--sales); background: var(--row-hover); }
  table.tbl th.sort-asc::after { content: " ▲"; font-size: 9px; color: var(--sales); }
  table.tbl th.sort-desc::after { content: " ▼"; font-size: 9px; color: var(--sales); }
  table.tbl td { padding: 6px 8px; border-bottom: 1px solid var(--border); color: var(--ink); }
  table.tbl tr:hover td { background: var(--row-hover); }
  table.tbl td.num, table.tbl th.num { text-align: right; font-variant-numeric: tabular-nums; }

  .pill { display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 10px; font-weight: 700; white-space: nowrap; }
  .pill-dual { background: #EEF2FF; color: #4338CA; }
  .pill-warn { background: #FEF3C7; color: #B45309; }
  .pill-ok { background: #D1FAE5; color: #047857; }
  .pill-bad { background: #FEE2E2; color: #991B1B; }
  .pill-info { background: #E0F2FE; color: #0369A1; }

  .drill-bar { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }
  .drill-search { padding: 5px 10px; border: 1px solid var(--border); border-radius: 6px; font-size: 11.8px; min-width: 230px; background: var(--surface); color: var(--navy); }
  .toggle-group { display: inline-flex; background: var(--track); padding: 3px; border-radius: 6px; gap: 3px; }
  .toggle-btn { border: none; background: transparent; padding: 5px 10px; font-size: 11.3px; font-weight: 600; color: var(--slate); border-radius: 5px; cursor: pointer; transition: 0.14s; }
  .toggle-btn.active { background: #0F172A; color: #fff; }
  [data-theme="dark"] .toggle-btn.active { background: var(--sales); color: #fff; }

  .sim-panel { background: var(--card); border: 1px solid var(--sales); border-top: 4px solid var(--sales); border-radius: 10px; padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow-sm); }
  .sim-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; margin: 12px 0 14px; }
  .sim-ctrl { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }
  .sim-ctrl-top { display: flex; justify-content: space-between; align-items: center; font-size: 11.5px; font-weight: 700; color: var(--navy); margin-bottom: 6px; }
  .sim-ctrl-top span { color: var(--sales); font-variant-numeric: tabular-nums; }
  .sim-ctrl input[type="range"] { width: 100%; accent-color: var(--sales); cursor: pointer; }
  .sim-ctrl .sim-sub { font-size: 10.6px; color: var(--slate); margin-top: 4px; }
  .sim-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; }
  .sim-kpi { background: var(--surface); border: 1px solid var(--border); border-left: 4px solid var(--inflow); border-radius: 8px; padding: 10px 12px; }
  .sim-kpi.warn { border-left-color: var(--warn); }
  .sim-kpi.indigo { border-left-color: var(--purchase); }
  .sim-kpi.sales { border-left-color: var(--sales); }
  .sim-kpi .sk-lbl { font-size: 10.2px; font-weight: 700; text-transform: uppercase; color: var(--slate); }
  .sim-kpi .sk-val { font-size: 17px; font-weight: 800; color: var(--navy); margin: 3px 0 2px; font-variant-numeric: tabular-nums; }
  .sim-kpi .sk-sub { font-size: 10.7px; color: var(--slate); }

  .insight-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 14px; margin-bottom: 16px; }
  .insight-card { background: var(--card); border: 1px solid var(--border); border-top: 4px solid var(--sales); border-radius: 10px; padding: 14px 16px; display: flex; flex-direction: column; gap: 7px; box-shadow: var(--shadow-sm); }
  .insight-card.p0 { border-top-color: var(--alert); }
  .insight-card.p1 { border-top-color: var(--warn); }
  .insight-card.p2 { border-top-color: var(--purchase); }
  .insight-card h4 { font-size: 13.5px; color: var(--navy); display: flex; justify-content: space-between; gap: 8px; align-items: center; flex-wrap: wrap; }
  .insight-row { font-size: 11.9px; color: var(--ink); line-height: 1.44; }
  .insight-row strong { color: var(--navy); }
  .insight-fig { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; font-size: 11.7px; font-weight: 600; color: var(--navy); }
  .insight-lim { background: #FFFBEB; border: 1px solid #FDE68A; border-radius: 6px; padding: 6px 10px; font-size: 11.2px; color: #92400E; }
  [data-theme="dark"] .insight-lim { background: rgba(217,119,6,0.14); border-color: rgba(245,158,11,0.35); color: #FDE68A; }

  .gov-footer { max-width: 1520px; margin: 0 auto 24px; padding: 12px 22px; }
  .gov-box { background: var(--card); border: 1px solid var(--border); border-left: 4px solid var(--slate); border-radius: 8px; padding: 11px 15px; font-size: 11.2px; color: var(--slate); line-height: 1.5; }
  .gov-box strong { color: var(--navy); }

  svg rect[data-tip], svg circle[data-tip] { transition: opacity 0.14s, filter 0.14s; }
  svg rect[data-tip]:hover, svg circle[data-tip]:hover { opacity: 0.85; filter: brightness(1.08); }
  svg rect[data-xmonth] { cursor: pointer; }

  @media (max-width: 768px) {
    header { padding: 12px 14px; }
    header h1 { font-size: 15px; }
    .hdr-right { align-items: flex-start; width: 100%; }
    .hdr-badges { justify-content: flex-start; }
    .slicers, .preset-bar, .chip-bar { padding: 9px 14px; }
    .slicers { grid-template-columns: 1fr; }
    .guardrail { padding: 8px 14px; font-size: 10.8px; }
    main { padding: 12px 14px 24px; }
    .kpi-grid, .kpi-grid-exec { grid-template-columns: 1fr; gap: 9px; }
    .kpi .val { font-size: 18px; }
    .mgmt-grid, .insight-grid { grid-template-columns: 1fr; }
    .bar-lbl { width: 110px; font-size: 10.8px; }
    .bar-val { width: 100px; font-size: 10.6px; }
    .drill-search, .tbl-filter-input { min-width: 100%; }
    .gov-footer { padding: 10px 14px; }
  }

  @media print {
    nav.tabs, .slicers, .preset-bar, .chip-bar, .hdr-tools, .tbl-toolbar, .sim-ctrl input, #chartTooltip { display: none !important; }
    body { background: #fff !important; color: #000 !important; }
    .panel, .kpi, .insight-card, .sim-panel { box-shadow: none !important; break-inside: avoid; }
    header { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  }

  .svg-wrap { width: 100%; overflow-x: auto; }
  .legend-row { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 6px; font-size: 11px; color: var(--slate); }
  .legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: middle; }

  #chartTooltip { position: fixed; pointer-events: none; z-index: 9999; background: rgba(15,23,42,0.96); color: #F8FAFC; padding: 8px 11px; border-radius: 7px; font-size: 11.5px; line-height: 1.45; box-shadow: 0 8px 24px rgba(0,0,0,0.3); max-width: 300px; display: none; border: 1px solid #38BDF8; }
</style>
</head>
<body>
<div id="chartTooltip"></div>

<header>
  <div>
    <h1>Steel Company Financial &amp; Operational Analytics Dashboard</h1>
    <div class="sub">11-Page Interactive BI Suite &bull; Option B Public-Safe Portfolio Edition (2025-03 &ndash; 2026-09* &bull; Generalized Scaled Figures)</div>
  </div>
  <div class="hdr-right">
    <div class="hdr-badges">
      <span class="badge">Public-Safe Scaled Edition &bull; YYYY-MM Dates &bull; No Fabricated Profit</span>
      <span class="badge badge-ok">Direct Identifiers Removed &mdash; Privacy Checks Completed</span>
    </div>
    <div class="hdr-tools">
      <button type="button" class="tool-btn" id="btnTheme" title="Toggle Light / Dark Theme (Shortcut: D)">🌙 Dark Mode</button>
      <button type="button" class="tool-btn" id="btnExportPageCsv" title="Export visible tables on this page to CSV">📥 Export CSV</button>
      <button type="button" class="tool-btn" id="btnPrint" title="Print or Save Executive PDF Report">🖨️ Print / PDF</button>
    </div>
  </div>
</header>

<nav class="tabs" id="pageTabs" role="tablist">
  <button class="active" data-page="1">1. Executive Overview</button>
  <button data-page="2">2. Sales Analysis</button>
  <button data-page="3">3. Purchase &amp; Supplier</button>
  <button data-page="4">4. Expense Analysis</button>
  <button data-page="5">5. Import &amp; Export</button>
  <button data-page="6">6. Payment Analysis</button>
  <button data-page="7">7. Inventory &amp; Orders <span class="tag-new">NEW</span></button>
  <button data-page="8">8. Receivables &amp; Payables <span class="tag-new">NEW</span></button>
  <button data-page="9">9. Concentration <span class="tag-new">NEW</span></button>
  <button data-page="10">10. Cash Flow Analysis <span class="tag-new">NEW</span></button>
  <button data-page="11">11. Business Insights <span class="tag-new">NEW</span></button>
</nav>

<section class="slicers" aria-label="Global Dashboard Filters">
  <div class="slicer">
    <label for="slYear">Year</label>
    <select id="slYear">
      <option value="ALL">All Years (2025–2026)</option>
      <option value="2025">2025 (May–Dec)</option>
      <option value="2026">2026 YTD (Jan–Sep 15)</option>
    </select>
  </div>
  <div class="slicer">
    <label for="slFrom">From Month</label>
    <select id="slFrom"><option value="ALL">Earliest (2025-03)</option></select>
  </div>
  <div class="slicer">
    <label for="slTo">To Month</label>
    <select id="slTo"><option value="ALL">Latest (2026-09*)</option></select>
  </div>
  <div class="slicer">
    <label for="slProd">Product Category</label>
    <select id="slProd"><option value="ALL">All Steel Categories</option></select>
  </div>
  <div class="slicer">
    <label for="slParty">Counterparty</label>
    <select id="slParty"><option value="ALL">All Counterparties (PARTY_xxx)</option></select>
  </div>
  <div class="slicer">
    <label for="slStream">Channel / Stream</label>
    <select id="slStream">
      <option value="ALL">All Transaction Streams</option>
      <option value="UAE Domestic">UAE Domestic (Sales/Purchases)</option>
      <option value="KSA Export">KSA Overland Export (0% VAT)</option>
      <option value="Overseas Direct Import">Overseas Direct Mill Import (USD)</option>
      <option value="Domestic Delivery Note (Uninvoiced)">Uninvoiced Delivery Notes Only</option>
    </select>
  </div>
  <div class="slicer-actions">
    <button class="btn-reset" id="btnReset">Reset Filters</button>
  </div>
</section>

<div class="preset-bar" aria-label="Quick Period Presets">
  <div class="preset-group" id="presetGroup">
    <span class="preset-lbl">Quick Periods:</span>
    <button type="button" class="preset-btn active" data-preset="ALL">All Periods</button>
    <button type="button" class="preset-btn" data-preset="2025">2025 Full</button>
    <button type="button" class="preset-btn" data-preset="2026">2026 YTD</button>
    <button type="button" class="preset-btn" data-preset="YOY26">May–Aug 2026 (Matched YoY)</button>
    <button type="button" class="preset-btn" data-preset="LAST3">Last 3 Full Months</button>
    <button type="button" class="preset-btn" data-preset="SEP26">Sep-26 Partial (15d)</button>
  </div>
  <div class="filter-hint">
    <span>Click any <strong>bar</strong> or <strong>month</strong> to cross-filter</span>
    <span>&bull;</span>
    <span><kbd>D</kbd> Theme</span>
    <span><kbd>R</kbd> Reset</span>
    <span><kbd>&larr;</kbd><kbd>&rarr;</kbd> Pages</span>
  </div>
</div>

<div class="chip-bar" id="activeChips" aria-label="Active Filters"></div>

<div class="guardrail">
  <span><strong>Public-Safe Portfolio Disclosure (Option B):</strong> All AED, USD &amp; MT figures are <strong>uniformly scaled generalized portfolio values</strong> (not exact company financials), daily dates are generalized to <code>YYYY-MM</code>, and transaction-level drill-downs are omitted to prevent indirect re-identification. All percentage shares, YoY/MoM growth rates, Gini/HHI indices &amp; matched-lot margins match the verified source analysis.</span>
  <span><strong>Financial Guardrails:</strong> Sales &minus; Purchases is NEVER Net Profit &bull; Open POs are NOT physical stock &bull; *<code>2026-09</code> is a partial reporting month &bull; AR/AP aging covers 2025 domestic invoices only.</span>
</div>

<main id="viewRoot"></main>

<footer class="gov-footer">
  <div class="gov-box">
    <strong>Data Transparency, Privacy &amp; Option B Governance:</strong> This public portfolio edition applies <strong>Option B commercial confidentiality protection</strong>: direct identifiers (company/customer/supplier names, original invoice/contract prefixes, cheque numbers, tax IDs, and individual payroll lines) are removed, all monetary (AED/USD) and weight (MT) values are uniformly scaled by a confidential factor, daily transaction dates are generalized to <code>YYYY-MM</code>, and transaction-level drill-down tables are omitted. Automated pattern checks have been completed, though no automated check can guarantee absolute immunity against indirect inference. Original raw workbooks, private mapping tables, and exact unscaled local audit data are kept strictly private and excluded from public publication.
  </div>
</footer>

<script>
const DATA = """ + json_str + r""";

const partyMap = {};
DATA.parties.forEach(p => { partyMap[p.party_id] = p; });

let activePage = 1;
const urlPage = Number(new URLSearchParams(window.location.search).get("page"));
if (urlPage >= 1 && urlPage <= 11) { activePage = urlPage; }
let agingAsOf = "2026-09-15"; // User-selectable on Page 8: '2026-09-15' | '2026-03-31' | '2025-12-31'
let salesTaxMode = "NET";     // User-selectable on Page 2: 'NET' (Without Tax) | 'GROSS' (With 5% UAE VAT Included)
let drillQuery = "";

const COLORS = {
  sales: "#0284C7", export: "#0D9488", purchase: "#4F46E5", expense: "#0F766E",
  inflow: "#059669", warn: "#D97706", alert: "#DC2626", slate: "#64748B", navy: "#0F172A",
};

const fmtAED = v => {
  const n = Number(v || 0);
  const sign = n < 0 ? "-" : "";
  return sign + "AED " + Math.abs(n).toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
};
const fmtShort = v => {
  const n = Number(v || 0), a = Math.abs(n), s = n < 0 ? "-" : "";
  if (a >= 1e6) return s + "AED " + (a/1e6).toFixed(2) + "M";
  if (a >= 1e3) return s + "AED " + (a/1e3).toFixed(1) + "k";
  return s + "AED " + a.toFixed(0);
};
const fmtUSD = v => "$" + Number(v || 0).toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const fmtMT = v => Number(v || 0).toLocaleString("en-US", {minimumFractionDigits: 1, maximumFractionDigits: 1}) + " MT";
const fmtPct = v => (v === null || v === undefined || Number.isNaN(v)) ? "N/A" : ((v > 0 ? "+" : "") + Number(v).toFixed(1) + "%");
const fmtShare = v => Number(v || 0).toFixed(1) + "%";
const ymOf = d => (d || "").slice(0, 7);
const yrOf = d => (d || "").slice(0, 4);
const escHtml = s => String(s == null ? "" : s).replace(/[&<>"']/g, m => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[m]));

function daysBetween(laterISO, earlierISO) {
  if (!laterISO || !earlierISO) return null;
  const a = new Date(laterISO + "T00:00:00Z");
  const b = new Date(earlierISO + "T00:00:00Z");
  return Math.round((a - b) / 86400000);
}

function agingBucket(daysPastDue) {
  if (daysPastDue === null || daysPastDue <= 0) return "Current / Not Due";
  if (daysPastDue <= 30) return "0–30 Days";
  if (daysPastDue <= 60) return "31–60 Days";
  if (daysPastDue <= 90) return "61–90 Days";
  return "Above 90 Days";
}

function calcGini(values) {
  const arr = values.map(Number).filter(v => v > 0).sort((a, b) => a - b);
  const n = arr.length;
  if (!n) return 0;
  const tot = arr.reduce((a, b) => a + b, 0);
  let num = 0;
  arr.forEach((v, i) => { num += (2 * (i + 1) - n - 1) * v; });
  return num / (n * tot);
}

function calcHHI(values) {
  const arr = values.map(Number).filter(v => v > 0);
  const tot = arr.reduce((a, b) => a + b, 0);
  if (!tot) return 0;
  return arr.reduce((acc, v) => acc + Math.pow((100 * v) / tot, 2), 0);
}

function sumBy(arr, key) { return arr.reduce((acc, r) => acc + (Number(r[key]) || 0), 0); }
function groupSum(arr, keyFn, valKey) {
  const m = {};
  arr.forEach(r => { const k = keyFn(r); m[k] = (m[k] || 0) + (Number(r[valKey]) || 0); });
  return Object.entries(m).sort((a, b) => b[1] - a[1]);
}
function monthsOf(...arrs) {
  return [...new Set(arrs.flat().map(r => ymOf(r.txn_date)).filter(Boolean))].sort();
}

// Compute MoM (latest full month vs prior full month + partial Sep-26 note) and Equivalent YoY (May-Aug 2025 vs May-Aug 2026)
function computeGrowthStats(rows, valKey, eqMonths = ["05","06","07","08"], eqLabel = "May–Aug") {
  const byM = {};
  rows.forEach(r => { const m = ymOf(r.txn_date); if (m) byM[m] = (byM[m] || 0) + (Number(r[valKey]) || 0); });
  const allM = Object.keys(byM).sort();
  const fullM = allM.filter(m => m !== "2026-09");
  const curM = fullM.length ? fullM[fullM.length - 1] : null;
  const prevM = fullM.length >= 2 ? fullM[fullM.length - 2] : null;
  const curV = curM ? byM[curM] : 0;
  const prevV = prevM ? byM[prevM] : 0;
  const momPct = (prevM && prevV > 0) ? ((curV - prevV) / prevV) * 100 : null;

  const hasPartialSep = byM["2026-09"] !== undefined;
  const sepVal = byM["2026-09"] || 0;
  const augVal = byM["2026-08"] || 0;
  const sepVsAugPct = (hasPartialSep && augVal > 0) ? ((sepVal - augVal) / augVal) * 100 : null;

  // Equivalent YoY calendar window (same months in 2025 vs 2026)
  const pySum = eqMonths.reduce((s, mm) => s + (byM["2025-" + mm] || 0), 0);
  const cySum = eqMonths.reduce((s, mm) => s + (byM["2026-" + mm] || 0), 0);
  const yoyPct = pySum > 0 ? ((cySum - pySum) / pySum) * 100 : null;

  const y25All = allM.filter(m => m.startsWith("2025")).reduce((s, m) => s + byM[m], 0);
  const y26All = allM.filter(m => m.startsWith("2026")).reduce((s, m) => s + byM[m], 0);

  return { curM, prevM, curV, prevV, momPct, hasPartialSep, sepVal, augVal, sepVsAugPct, pySum, cySum, yoyPct, eqLabel, y25All, y26All };
}

function renderGrowthStrip(metricName, stats) {
  const pillCls = v => v === null ? "gp-flat" : (v > 0 ? "gp-up" : (v < 0 ? "gp-down" : "gp-flat"));
  const sepCard = stats.hasPartialSep ? `
    <div class="growth-card" style="border-left:3px solid ${COLORS.warn};">
      <div>
        <div class="g-title">Partial Sep-2026 (15d) vs. Full Aug-2026</div>
        <div class="g-detail">${fmtShort(stats.sepVal)} vs. ${fmtShort(stats.augVal)} &bull; <strong>Partial month warning</strong></div>
      </div>
      <div class="growth-pill ${pillCls(stats.sepVsAugPct)}">${fmtPct(stats.sepVsAugPct)}</div>
    </div>` : "";
  return `<div class="growth-strip">
    <div class="growth-card">
      <div>
        <div class="g-title">Latest Full-Month MoM (${escHtml(stats.curM || "N/A")} vs. ${escHtml(stats.prevM || "N/A")})</div>
        <div class="g-detail">${escHtml(metricName)}: ${fmtShort(stats.curV)} vs. ${fmtShort(stats.prevV)}</div>
      </div>
      <div class="growth-pill ${pillCls(stats.momPct)}">${fmtPct(stats.momPct)}</div>
    </div>
    <div class="growth-card">
      <div>
        <div class="g-title">Matched-Window YoY (${escHtml(stats.eqLabel)} 2026 vs. 2025)</div>
        <div class="g-detail">${fmtShort(stats.cySum)} vs. ${fmtShort(stats.pySum)} (equivalent full months)</div>
      </div>
      <div class="growth-pill ${pillCls(stats.yoyPct)}">${fmtPct(stats.yoyPct)}</div>
    </div>
    ${sepCard}
  </div>`;
}

const prodSet = new Set(DATA.products.map(p => p.product_category));

function renderSparklineSvg(values, color) {
  const arr = (values || []).map(v => Number(v) || 0);
  if (arr.length < 2) return "";
  const W = 74, H = 26, pad = 2.5;
  const maxV = Math.max(...arr, 1), minV = Math.min(...arr, 0);
  const span = Math.max(maxV - minV, 1);
  const pts = arr.map((v, i) => {
    const x = pad + (i / (arr.length - 1)) * (W - 2 * pad);
    const y = H - pad - ((v - minV) / span) * (H - 2 * pad);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });
  const area = `${pad},${H - pad} ${pts.join(" ")} ${(W - pad).toFixed(1)},${H - pad}`;
  const lastPt = pts[pts.length - 1].split(",");
  return `<svg class="spark" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true">
    <polygon points="${area}" fill="${color}" fill-opacity="0.14"/>
    <polyline fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" points="${pts.join(" ")}"/>
    <circle cx="${lastPt[0]}" cy="${lastPt[1]}" r="2.3" fill="${color}"/>
  </svg>`;
}

// Reusable chart components with custom floating tooltips & click-to-cross-filter
function renderHBarList(entries, color, maxItems = 10, fmtFn = fmtShort, denomForPct = null) {
  const slice = entries.slice(0, maxItems);
  if (!slice.length) return "<div style='color:var(--slate);font-size:12px;padding:12px 0;'>No matching records for active filter selection.</div>";
  const maxV = Math.max(...slice.map(e => Math.abs(e[1])), 1);
  const tot = denomForPct !== null ? denomForPct : entries.reduce((s, e) => s + Math.max(0, e[1]), 0);
  const curF = getFilters();
  return slice.map(([lbl, val]) => {
    const w = Math.max(2, Math.round(100 * Math.abs(val) / maxV));
    const c = val < 0 ? COLORS.alert : color;
    const pctTxt = tot > 0 ? ` (${(100 * val / tot).toFixed(1)}%)` : "";
    let xfType = "", xfVal = "", isAct = false;
    const partyMatch = String(lbl).match(/^(PARTY_\d+)/);
    if (partyMatch) {
      xfType = "party"; xfVal = partyMatch[1]; isAct = (curF.party === xfVal);
    } else if (prodSet.has(lbl)) {
      xfType = "prod"; xfVal = lbl; isAct = (curF.prod === xfVal);
    }
    const xfAttr = xfType ? ` data-xfilter="${xfType}" data-xval="${escHtml(xfVal)}"` : "";
    const xfHint = xfType ? `<br><span style="color:#38BDF8;font-size:10.5px;">${isAct ? "Click to clear filter" : "Click bar to cross-filter"}</span>` : "";
    const tip = escHtml(`${lbl}<br><strong>${fmtFn(val)}</strong>${pctTxt}${xfHint}`);
    return `<div class="bar-row${isAct ? " xf-active" : ""}" data-tip="${tip}"${xfAttr}>
      <div class="bar-lbl">${escHtml(lbl)}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${w}%;background:${c};"></div></div>
      <div class="bar-val">${fmtFn(val)}${tot > 0 ? `<span style="color:var(--slate);font-weight:500;">${pctTxt}</span>` : ""}</div>
    </div>`;
  }).join("");
}

function renderStackedMonthlySvg(monthKeys, seriesList, height = 228) {
  if (!monthKeys.length) return "<div style='color:var(--slate);font-size:12px;padding:10px 0;'>No monthly trend data for current filters.</div>";
  const W = Math.max(580, monthKeys.length * 42 + 72), H = height, padL = 58, padB = 48, padT = 16, padR = 16;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const totals = monthKeys.map((_, idx) => seriesList.reduce((s, sr) => s + Math.max(0, sr.values[idx] || 0), 0));
  const maxY = Math.max(...totals, 1);
  const bw = Math.min(28, Math.max(10, (plotW / monthKeys.length) * 0.66));

  let svg = `<div class="svg-wrap"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
  for (let g = 0; g <= 4; g++) {
    const y = padT + plotH - (g / 4) * plotH;
    const v = (g / 4) * maxY;
    svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="var(--gridline)" stroke-dasharray="3,3"/>`;
    svg += `<text x="${padL - 6}" y="${y + 3}" text-anchor="end" font-size="9.5" fill="var(--slate)">${fmtShort(v).replace("AED ","")}</text>`;
  }
  monthKeys.forEach((m, idx) => {
    const cx = padL + (idx + 0.5) * (plotW / monthKeys.length);
    let yCursor = padT + plotH;
    const mTot = totals[idx];
    const prevTot = idx > 0 ? totals[idx - 1] : null;
    const momTxt = (prevTot && prevTot > 0) ? ` &bull; MoM: ${fmtPct(((mTot - prevTot) / prevTot) * 100)}` : "";
    seriesList.forEach(sr => {
      const val = Math.max(0, sr.values[idx] || 0);
      const bh = (val / maxY) * plotH;
      if (bh > 0.4) {
        const tip = escHtml(`<strong>${m}${m==="2026-09"?" (15d Partial)":""}</strong><br>${sr.label}: <strong>${fmtAED(val)}</strong><br>Month Total: ${fmtAED(mTot)}${momTxt}<br><span style="color:#38BDF8;font-size:10.5px;">Click bar to filter month</span>`);
        svg += `<rect data-tip="${tip}" data-xmonth="${escHtml(m)}" x="${cx - bw/2}" y="${yCursor - bh}" width="${bw}" height="${bh}" fill="${sr.color}" rx="2"/>`;
        yCursor -= bh;
      }
    });
    const lbl = m === "2026-09" ? "2026-09*" : m;
    svg += `<text x="${cx}" y="${padT + plotH + 13}" transform="rotate(-35 ${cx} ${padT + plotH + 13})" text-anchor="end" font-size="9.5" fill="${m==="2026-09"?"#D97706":"var(--slate)"}">${lbl}</text>`;
  });
  svg += `</svg></div><div class="legend-row">` +
    seriesList.map(sr => `<span><span class="legend-dot" style="background:${sr.color};"></span>${escHtml(sr.label)}</span>`).join("") +
    `<span>(*2026-09 = 15-day partial month)</span></div>`;
  return svg;
}

function renderGroupedMonthlySvg(monthKeys, seriesList, height = 228) {
  if (!monthKeys.length) return "<div style='color:var(--slate);font-size:12px;padding:10px 0;'>No period comparison data for current filters.</div>";
  const W = Math.max(580, monthKeys.length * 46 + 72), H = height, padL = 58, padB = 48, padT = 16, padR = 16;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const maxY = Math.max(...seriesList.flatMap(s => s.values.map(v => Math.max(0, v || 0))), 1);
  const groupW = Math.min(34, (plotW / monthKeys.length) * 0.72);
  const bw = Math.max(5, groupW / seriesList.length - 1.5);

  let svg = `<div class="svg-wrap"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
  for (let g = 0; g <= 4; g++) {
    const y = padT + plotH - (g / 4) * plotH;
    svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="var(--gridline)" stroke-dasharray="3,3"/>`;
    svg += `<text x="${padL - 6}" y="${y + 3}" text-anchor="end" font-size="9.5" fill="var(--slate)">${fmtShort((g/4)*maxY).replace("AED ","")}</text>`;
  }
  monthKeys.forEach((m, idx) => {
    const gx = padL + (idx + 0.5) * (plotW / monthKeys.length) - groupW / 2;
    seriesList.forEach((sr, sIdx) => {
      const val = Math.max(0, sr.values[idx] || 0);
      const bh = (val / maxY) * plotH;
      const tip = escHtml(`<strong>${m}</strong><br>${sr.label}: <strong>${fmtAED(val)}</strong><br><span style="color:#38BDF8;font-size:10.5px;">Click bar to filter month</span>`);
      if (bh > 0.4) {
        svg += `<rect data-tip="${tip}" data-xmonth="${escHtml(m)}" x="${gx + sIdx * (bw + 1.5)}" y="${padT + plotH - bh}" width="${bw}" height="${bh}" fill="${sr.color}" rx="2"/>`;
      }
    });
    const cx = padL + (idx + 0.5) * (plotW / monthKeys.length);
    const lbl = m === "2026-09" ? "2026-09*" : m;
    svg += `<text x="${cx}" y="${padT + plotH + 13}" transform="rotate(-35 ${cx} ${padT + plotH + 13})" text-anchor="end" font-size="9.5" fill="var(--slate)">${lbl}</text>`;
  });
  svg += `</svg></div><div class="legend-row">` +
    seriesList.map(sr => `<span><span class="legend-dot" style="background:${sr.color};"></span>${escHtml(sr.label)}</span>`).join("") + `</div>`;
  return svg;
}

function renderMultiLineSvg(monthKeys, lines, height = 232) {
  if (!monthKeys.length || !lines.length) return "<div style='color:var(--slate);font-size:12px;padding:10px 0;'>No multi-month trend data available.</div>";
  const W = Math.max(580, monthKeys.length * 42 + 72), H = height, padL = 58, padB = 48, padT = 18, padR = 18;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const maxY = Math.max(...lines.flatMap(l => l.values), 1);
  const xAt = idx => padL + (monthKeys.length === 1 ? plotW / 2 : (idx / (monthKeys.length - 1)) * plotW);
  const yAt = v => padT + plotH - (Math.max(0, v || 0) / maxY) * plotH;

  let svg = `<div class="svg-wrap"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
  for (let g = 0; g <= 4; g++) {
    const y = padT + plotH - (g / 4) * plotH;
    svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="var(--gridline)" stroke-dasharray="3,3"/>`;
    svg += `<text x="${padL - 6}" y="${y + 3}" text-anchor="end" font-size="9.5" fill="var(--slate)">${fmtShort((g/4)*maxY).replace("AED ","")}</text>`;
  }
  lines.forEach(ln => {
    const pts = monthKeys.map((_, i) => `${xAt(i).toFixed(1)},${yAt(ln.values[i]).toFixed(1)}`).join(" ");
    svg += `<polyline fill="none" stroke="${ln.color}" stroke-width="2.2" points="${pts}"/>`;
    monthKeys.forEach((m, i) => {
      const v = ln.values[i] || 0;
      if (v > 0) {
        const tip = escHtml(`<strong>${ln.label}</strong><br>${m}: <strong>${fmtAED(v)}</strong>`);
        svg += `<circle data-tip="${tip}" cx="${xAt(i).toFixed(1)}" cy="${yAt(v).toFixed(1)}" r="3.8" fill="${ln.color}" stroke="#fff" stroke-width="1"/>`;
      }
    });
  });
  monthKeys.forEach((m, i) => {
    const x = xAt(i);
    svg += `<text x="${x}" y="${padT + plotH + 13}" transform="rotate(-35 ${x} ${padT + plotH + 13})" text-anchor="end" font-size="9.5" fill="var(--slate)">${m==="2026-09"?"2026-09*":m}</text>`;
  });
  svg += `</svg></div><div class="legend-row">` +
    lines.map(l => `<span><span class="legend-dot" style="background:${l.color};"></span>${escHtml(l.label)}</span>`).join("") + `</div>`;
  return svg;
}

function renderOptionBPrivacyNote(sectionTitle) {
  return `<div class="panel" style="background:#F8FAFC;border-style:dashed;">
    <h3>${escHtml(sectionTitle)} — Aggregated View Only <span>Option B Public-Safe Governance</span></h3>
    <div class="p-desc" style="margin-bottom:0;">Transaction-level drill-down rows and exact daily dates are intentionally omitted in this <strong>Option B Public-Safe Portfolio Edition</strong> to prevent indirect transaction re-identification. All charts, monthly trends, KPIs, and category/account summaries above are computed dynamically from uniformly scaled month-level (<code>YYYY-MM</code>) data.</div>
  </div>`;
}

function initSlicers() {
  const months = [...new Set([...DATA.sales, ...DATA.proc, ...DATA.exp, ...DATA.pay].map(r => ymOf(r.txn_date)).filter(Boolean))].sort();
  const slFrom = document.getElementById("slFrom");
  const slTo = document.getElementById("slTo");
  months.forEach(m => {
    const lbl = m === "2026-09" ? "2026-09 (15d Partial)" : m;
    const o1 = document.createElement("option"); o1.value = m; o1.textContent = lbl; slFrom.appendChild(o1);
    const o2 = document.createElement("option"); o2.value = m; o2.textContent = lbl; slTo.appendChild(o2);
  });
  const slPr = document.getElementById("slProd");
  DATA.products.forEach(p => {
    const o = document.createElement("option"); o.value = p.product_category; o.textContent = p.product_category; slPr.appendChild(o);
  });
  const slPa = document.getElementById("slParty");
  DATA.parties.filter(p => p.party_id.startsWith("PARTY_")).forEach(p => {
    const o = document.createElement("option");
    o.value = p.party_id;
    o.textContent = p.party_id + " (" + p.country + (p.is_dual_role_trader ? " • Dual-Role" : "") + ")";
    slPa.appendChild(o);
  });
}

function getFilters() {
  return {
    yr: document.getElementById("slYear").value,
    fromM: document.getElementById("slFrom").value,
    toM: document.getElementById("slTo").value,
    prod: document.getElementById("slProd").value,
    party: document.getElementById("slParty").value,
    stream: document.getElementById("slStream").value,
  };
}

function filterRows() {
  const f = getFilters();
  const matchDateParty = r => {
    const ym = ymOf(r.txn_date);
    return (f.yr === "ALL" || yrOf(r.txn_date) === f.yr) &&
      (f.fromM === "ALL" || ym >= f.fromM) &&
      (f.toM === "ALL" || ym <= f.toM) &&
      (f.party === "ALL" || r.party_id === f.party);
  };
  const sales = DATA.sales.filter(r =>
    matchDateParty(r) &&
    (f.prod === "ALL" || r.product_category === f.prod) &&
    (f.stream === "ALL" || r.sales_channel === f.stream || r.transaction_type === f.stream)
  );
  const proc = DATA.proc.filter(r =>
    matchDateParty(r) &&
    (f.prod === "ALL" || r.product_category === f.prod) &&
    (f.stream === "ALL" ||
      (f.stream === "UAE Domestic" && r.procurement_channel === "Domestic Stockist (UAE)") ||
      r.procurement_channel === f.stream)
  );
  const exp = DATA.exp.filter(r => matchDateParty(r) && f.prod === "ALL" && (f.stream === "ALL" || f.stream === "UAE Domestic"));
  const pay = DATA.pay.filter(r => matchDateParty(r) && f.prod === "ALL");
  return { sales, proc, exp, pay, f };
}

// Compute net true open unpaid 2025 AR (automatically netting PARTY_014 to AED 0!)
function computeCustomerArSummary(payRows, asOfDate) {
  const arRows = payRows.filter(r => r.subledger === "2025 Domestic AR");
  const byCust = {};
  arRows.forEach(r => {
    const pid = r.party_id;
    if (!byCust[pid]) byCust[pid] = { party_id: pid, billed: 0, received: 0, unposted: 0, openRows: 0, backlog: 0, pdc: 0, maxDaysOverdue: 0 };
    const b = byCust[pid];
    b.billed += Number(r.billed_obligation_aed) || 0;
    b.received += Number(r.payments_received_aed) || 0;
    const rem = Number(r.outstanding_receivable_aed) || 0;
    b.unposted += rem;
    if (r.settlement_status === "OPEN_UNPAID") b.openRows += rem;
    if (r.settlement_status === "MARKED_PAID_UNPOSTED_AMOUNT") b.backlog += rem;
    if (r.settlement_status === "PDC_CHEQUE_IN_HAND") b.pdc += rem;
    if (rem > 0.01 && r.due_date) {
      const d = daysBetween(asOfDate, r.due_date);
      if (d > b.maxDaysOverdue) b.maxDaysOverdue = d;
    }
  });
  Object.values(byCust).forEach(b => {
    b.trueOpen = b.unposted > 0.5 ? Math.min(b.unposted, b.openRows) : 0;
  });
  return byCust;
}

function render() {
  const { sales, proc, exp, pay, f } = filterRows();
  const root = document.getElementById("viewRoot");

  const totSales = sumBy(sales, "net_revenue_aed");
  const totSalesVat = sumBy(sales, "vat_aed");
  const totSalesGross = sumBy(sales, "gross_revenue_aed");
  const domInvSales = sumBy(sales.filter(r => r.transaction_type === "Domestic Tax Invoice"), "net_revenue_aed");
  const domDnSales = sumBy(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "net_revenue_aed");
  const domCnSales = sumBy(sales.filter(r => r.is_return_cn === 1), "net_revenue_aed");
  const expSales = sumBy(sales.filter(r => r.sales_channel === "KSA Export"), "net_revenue_aed");

  const totProc = sumBy(proc, "net_purchases_aed");
  const domProc = sumBy(proc.filter(r => r.procurement_channel === "Domestic Stockist (UAE)"), "net_purchases_aed");
  const impProcAED = sumBy(proc.filter(r => r.procurement_channel === "Overseas Direct Import"), "net_purchases_aed");
  const impProcUSD = sumBy(proc, "import_usd_amount");

  const totOpex = sumBy(exp, "verified_opex_aed");
  const payrollOpex = sumBy(exp.filter(r => r.expense_category === "Payroll & Salaries"), "verified_opex_aed");
  const directLogOpex = sumBy(exp.filter(r => r.cost_pool === "Direct Logistics, Slitting & Clearing"), "verified_opex_aed");
  const commOpex = sumBy(exp.filter(r => r.expense_category === "Sales Commissions"), "verified_opex_aed");

  const payRecv = sumBy(pay, "payments_received_aed");
  const payMade = sumBy(pay, "payments_made_aed");
  const outAR = sumBy(pay, "outstanding_receivable_aed");
  const outAP = sumBy(pay, "outstanding_payable_aed");

  // Strictly separated Physical Inventory (Jan-26 source snapshot) vs. Open Purchase Orders (ordered, not received)
  const impAllRows = proc.filter(r => r.procurement_channel === "Overseas Direct Import");
  const physInvRows = impAllRows.filter(r => r.stock_disposition === "IN STOCK JAN-26");
  const openPoRows  = impAllRows.filter(r => r.stock_disposition === "OPEN_ORDER");
  const physInvVal  = sumBy(physInvRows, "net_purchases_aed");
  const physInvMT   = sumBy(physInvRows, "qty_mt");
  const physInvLots = physInvRows.length;
  const openPoVal   = sumBy(openPoRows, "net_purchases_aed");
  const openPoMT    = sumBy(openPoRows, "qty_mt");
  const openPoCount = openPoRows.length;
  const domApOpen   = sumBy(pay.filter(r => r.flow_type === "Supplier Payable (2025 Domestic AP)"), "outstanding_payable_aed");
  const impApOpen   = sumBy(pay.filter(r => r.flow_type === "Supplier Payable (Open Import Contract)"), "outstanding_payable_aed");

  // =========================================================================
  // PAGE 1: EXECUTIVE OVERVIEW (7 Core KPIs + Dynamic Management Highlights)
  // =========================================================================
  if (activePage === 1) {
    const mKeys = monthsOf(sales);
    const sInv = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "UAE Domestic" && r.transaction_type !== "Domestic Delivery Note (Uninvoiced)"), "net_revenue_aed"));
    const sDn  = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "net_revenue_aed"));
    const sExp = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "KSA Export"), "net_revenue_aed"));
    const salesGrowth = computeGrowthStats(sales, "net_revenue_aed", ["05","06","07","08"], "May–Aug");
    const procGrowth  = computeGrowthStats(proc, "net_purchases_aed", ["05","06","07","08"], "May–Aug");
    const arExecMap   = computeCustomerArSummary(pay, DATA.meta.cutoffDate);
    const arExecList  = Object.values(arExecMap).filter(c => Math.abs(c.unposted) > 0.5);
    const arExecTrueOpen = arExecList.reduce((s, c) => s + c.trueOpen, 0);
    const arExecBacklog  = arExecList.reduce((s, c) => s + c.backlog, 0);
    const arExecPdc      = arExecList.reduce((s, c) => s + c.pdc, 0);
    const custExec = groupSum(sales, r => r.party_id, "net_revenue_aed").filter(e => e[1] > 0);
    const supExec  = groupSum(proc, r => r.party_id, "net_purchases_aed").filter(e => e[1] > 0);
    const top5CustExecPct = totSales > 0 ? (100 * custExec.slice(0, 5).reduce((s, e) => s + e[1], 0) / totSales) : 0;
    const top5SupExecPct  = totProc > 0 ? (100 * supExec.slice(0, 5).reduce((s, e) => s + e[1], 0) / totProc) : 0;
    const dnDocsExec = new Set(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)").map(r => r.document_no)).size;

    const mgmtHighlights = [
      {
        tone: top5CustExecPct >= 50 ? "alert" : "",
        tag: "Customer Risk",
        title: "Customer Revenue Concentration",
        what: `Top 5 customers (${custExec.slice(0, 3).map(e => e[0]).join(", ")}…) represent ${fmtShare(top5CustExecPct)} of active Net Sales (${fmtShort(custExec.slice(0, 5).reduce((s, e) => s + e[1], 0))} of ${fmtShort(totSales)}).`,
        why: "Indicates potential revenue volatility if any Tier-A buyer reduces volume or shifts to competing UAE stockists.",
        consider: "Monitor account retention monthly, set per-buyer credit limits, and evaluate expanding mid-tier fabrication accounts.",
      },
      {
        tone: top5SupExecPct >= 60 ? "alert" : "indigo",
        tag: "Supply Risk",
        title: "Supplier Procurement Concentration",
        what: `Top 5 suppliers (${supExec.slice(0, 3).map(e => e[0]).join(", ")}…) account for ${fmtShare(top5SupExecPct)} of tracked steel procurement (${fmtShort(supExec.slice(0, 5).reduce((s, e) => s + e[1], 0))}).`,
        why: "High supplier dependency creates potential supply-chain disruption risk during mill lead-time delays or credit tightening.",
        consider: "Review secondary mill quotes per core steel grade and track supplier credit-note return rates.",
      },
      {
        tone: "warn",
        tag: "Working Capital",
        title: "2025 Receivables Posting Backlog vs. Open Exposure",
        what: `Recorded 2025 AR shows ${fmtShort(outAR)} unposted: ${fmtShort(arExecBacklog)} marked STATUS=1 without posted cash, ${fmtShort(arExecPdc)} in PDCs, and ${fmtShort(arExecTrueOpen)} true open unpaid.`,
        why: "Unposted cash receipts obscure true collection risk, while 2026 sales collections are not yet tracked in the AR ledger.",
        consider: "Reconcile STATUS=1 entries against bank statements first, prioritize follow-up on true open accounts, and extend AR tracking to 2026.",
      },
      {
        tone: "indigo",
        tag: "Inventory & POs",
        title: "Separate Physical Stock Snapshot vs. Open Mill Orders",
        what: `Received imported stock tagged Jan-26 totals ${fmtShort(physInvVal)} (${fmtMT(physInvMT)}, ${physInvLots} lots), separate from ${fmtShort(openPoVal)} (${fmtMT(openPoMT)}, ${openPoCount} open orders) in unreceived mill POs.`,
        why: "Open purchase orders are future commitments rather than available yard stock; post-Jan 2026 physical drawdowns are unrecorded.",
        consider: "Conduct a physical coil count to update the Jan-26 snapshot and track arrival dates and wire schedules for open contracts.",
      },
      {
        tone: "",
        tag: "Revenue & Cutoff",
        title: "Revenue Growth vs. Partial Month & Uninvoiced DNs",
        what: `Matched May–Aug sales grew ${fmtPct(salesGrowth.yoyPct)} YoY (latest full-month MoM ${salesGrowth.curM || "N/A"}: ${fmtPct(salesGrowth.momPct)}); ${dnDocsExec} Aug–Sep Delivery Notes (${fmtShort(domDnSales)}) remain uninvoiced.`,
        why: "Sep 2026 covers only 15 days (not directly comparable to full months), and delayed DN-to-Invoice conversion indicates potential VAT cutoff and collection risk.",
        consider: "Investigate invoicing workflow delays on Aug–Sep dispatches and compare monthly revenue strictly across complete calendar months.",
      },
    ];

    const mProcSpark = monthsOf(proc).map(m => sumBy(proc.filter(r => ymOf(r.txn_date) === m), "net_purchases_aed"));
    const mOpexSpark = monthsOf(exp).map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m), "verified_opex_aed"));
    const mSalesSpark = mKeys.map((_, i) => (sInv[i] || 0) + (sDn[i] || 0) + (sExp[i] || 0));

    root.innerHTML = `
      <div class="kpi-grid-exec">
        <div class="kpi" data-tip="<strong>Sales Revenue — Without Tax vs. With Tax</strong><br>Without Tax (Net): ${fmtAED(totSales)}<br>5% UAE Output VAT: ${fmtAED(totSalesVat)} (KSA Exports 0% VAT)<br>With Tax (Gross): ${fmtAED(totSalesGross)}">
          <div class="lbl">Sales Revenue (Excl. / Incl. Tax)</div>
          <div class="val-row"><div class="val">${fmtShort(totSales)} <span style="font-size:12px;font-weight:600;color:var(--slate);">Net</span></div>${renderSparklineSvg(mSalesSpark, COLORS.sales)}</div>
          <div class="note">Incl. 5% Tax: <strong>${fmtShort(totSalesGross)}</strong> (VAT ${fmtShort(totSalesVat)})${salesGrowth.yoyPct !== null ? ` &bull; May–Aug YoY: <strong>${fmtPct(salesGrowth.yoyPct)}</strong>` : ""}</div>
        </div>
        <div class="kpi indigo" data-tip="<strong>Steel Procurement (AED)</strong><br>Net UAE domestic stockist purchases + Overseas mill CIF imports converted at 1 USD = 3.6725 AED. Not COGS.">
          <div class="lbl">Steel Procurement (AED)</div>
          <div class="val-row"><div class="val">${fmtShort(totProc)}</div>${renderSparklineSvg(mProcSpark, COLORS.purchase)}</div>
          <div class="note">UAE ${fmtShort(domProc)} + Imports ${fmtShort(impProcAED)}${procGrowth.yoyPct !== null ? ` &bull; May–Aug YoY: <strong>${fmtPct(procGrowth.yoyPct)}</strong>` : ""}</div>
        </div>
        <div class="kpi teal" data-tip="<strong>Verified Operating Expenses (AED)</strong><br>Direct logistics/slitting/duty + SG&amp;A &amp; aggregated PAYROLL_POOL. Excludes cargo customs valuation base &amp; truck CapEx; rent/depreciation not fully captured.">
          <div class="lbl">Verified Operating Expenses (AED)</div>
          <div class="val-row"><div class="val">${fmtShort(totOpex)}</div>${renderSparklineSvg(mOpexSpark, COLORS.expense)}</div>
          <div class="note">${totSales > 0 ? (100*totOpex/totSales).toFixed(2) : "0.00"}% of Net Sales &bull; Excl. cargo base, CapEx &amp; unrecorded rent/depr.</div>
        </div>
        <div class="kpi amber" data-tip="<strong>Accounts Receivable — 2025 AR (AED)</strong><br>Unposted 2025 domestic invoice balances only (2026 sales AR not in workbook). Breaks down into STATUS=1 backlog, PDCs, and True Open.">
          <div class="lbl">Accounts Receivable (2025 AR)</div>
          <div class="val">${fmtShort(outAR)}</div>
          <div class="note">True Open ${fmtShort(arExecTrueOpen)} &bull; Backlog ${fmtShort(arExecBacklog)} &bull; 2025 AR only</div>
        </div>
        <div class="kpi crimson" data-tip="<strong>Accounts Payable — Combined (AED)</strong><br>2025 domestic supplier payables + open overseas mill contract balances (converted at 3.6725 AED/USD).">
          <div class="lbl">Accounts Payable (AED)</div>
          <div class="val">${fmtShort(outAP)}</div>
          <div class="note">2025 Local AP ${fmtShort(domApOpen)} + Open Mill ${fmtShort(impApOpen)}</div>
        </div>
        <div class="kpi emerald" data-tip="<strong>Physical Inventory Value — Jan-26 Snapshot (AED)</strong><br>Available source-data snapshot of received imported lots tagged IN STOCK JAN-26. Excludes Open POs and unrecorded post-Jan drawdowns.">
          <div class="lbl">Physical Inventory (Jan-26 Snapshot)</div>
          <div class="val">${fmtShort(physInvVal)}</div>
          <div class="note">${fmtMT(physInvMT)} &bull; ${physInvLots} lots &bull; Source snapshot (not live count)</div>
        </div>
        <div class="kpi amber" data-tip="<strong>Open Purchase Orders (AED)</strong><br>Ordered overseas mill contracts tagged OPEN_ORDER. Represents ordered material NOT yet received as physical inventory.">
          <div class="lbl">Open Purchase Orders (AED)</div>
          <div class="val">${fmtShort(openPoVal)}</div>
          <div class="note">${fmtMT(openPoMT)} &bull; ${openPoCount} open orders &bull; Ordered, NOT physical stock</div>
        </div>
      </div>

      <div class="panel">
        <h3>Management Highlights <span>Auto-Generated From Active Filtered Data &bull; Analytical Signals Requiring Investigation</span></h3>
        <div class="p-desc">Key risks and operational signals derived directly from verified metrics. Sales minus procurement is intentionally omitted as profit because closing yard stock and full overhead accounts are unavailable.</div>
        <div class="mgmt-grid">
          ${mgmtHighlights.map(h => `
            <div class="mgmt-card ${h.tone}">
              <h4><span>${escHtml(h.title)}</span><span class="pill ${h.tone==="alert"?"pill-bad":(h.tone==="warn"?"pill-warn":"pill-info")}">${escHtml(h.tag)}</span></h4>
              <div class="mgmt-line"><strong>1. What happened:</strong> ${escHtml(h.what)}</div>
              <div class="mgmt-line"><strong>2. Why it matters:</strong> ${escHtml(h.why)}</div>
              <div class="mgmt-line"><strong>3. Investigate / consider:</strong> ${escHtml(h.consider)}</div>
            </div>`).join("")}
        </div>
      </div>

      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Net Revenue Trend by Billing Stream (AED) <span>Hover bars for AED &amp; MoM %</span></h3>
          <div class="p-desc">Combines formal UAE Tax Invoices (net of credit notes), Aug–Sep 2026 uninvoiced Delivery Notes, and zero-rated KSA Exports. *2026-09 is a 15-day partial month.</div>
          ${renderStackedMonthlySvg(mKeys, [
            {label: "UAE Tax Invoices (Net of CN)", color: COLORS.sales, values: sInv},
            {label: "UAE Delivery Notes (Uninvoiced)", color: COLORS.warn, values: sDn},
            {label: "KSA Overland Exports (0% VAT)", color: COLORS.export, values: sExp},
          ])}
        </div>
        <div class="panel">
          <h3>Top 8 Revenue Customers (AED) <span>Share of Total Net Sales</span></h3>
          <div class="p-desc">Anonymized portfolio accounts (<code>PARTY_xxx</code>); hover any bar for exact AED contribution.</div>
          ${renderHBarList(groupSum(sales, r => r.party_id, "net_revenue_aed"), COLORS.sales, 8, fmtShort, totSales)}
        </div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Top 8 Steel Suppliers (AED) <span>UAE Stockists &amp; Overseas Mills</span></h3>
          ${renderHBarList(groupSum(proc, r => r.party_id, "net_purchases_aed"), COLORS.purchase, 8, fmtShort, totProc)}
        </div>
        <div class="panel">
          <h3>Verified Operating Expenses by Category (AED) <span>Total = ${fmtShort(totOpex)}</span></h3>
          ${renderHBarList(groupSum(exp.filter(r => r.verified_opex_aed > 0), r => r.expense_category, "verified_opex_aed"), COLORS.expense, 8, fmtShort, totOpex)}
        </div>
      </div>`;

  // =========================================================================
  // PAGE 2: SALES ANALYSIS (With Tax vs. Without Tax Toggle & Full Breakdown)
  // =========================================================================
  } else if (activePage === 2) {
    const valKey = salesTaxMode === "GROSS" ? "gross_revenue_aed" : "net_revenue_aed";
    const modeLabel = salesTaxMode === "GROSS" ? "With Tax Included (Gross AED)" : "Without Tax (Net AED Excl. VAT)";
    const activeTot = sumBy(sales, valKey);
    const activeDomInv = sumBy(sales.filter(r => r.transaction_type === "Domestic Tax Invoice"), valKey);
    const activeDomDn  = sumBy(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), valKey);
    const activeDomCn  = sumBy(sales.filter(r => r.is_return_cn === 1), valKey);
    const activeExp    = sumBy(sales.filter(r => r.sales_channel === "KSA Export"), valKey);

    const mKeys = monthsOf(sales);
    const sDom = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "UAE Domestic"), valKey));
    const sExp = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "KSA Export"), valKey));
    const wtRows = sales.filter(r => (Number(r.qty_mt) || 0) > 0);
    const avgPriceMT = sumBy(wtRows, "qty_mt") > 0 ? sumBy(wtRows, valKey) / sumBy(wtRows, "qty_mt") : 0;
    const custEntries = groupSum(sales, r => r.party_id, valKey).filter(e => e[1] > 0);
    const growth = computeGrowthStats(sales, valKey, ["05","06","07","08"], "May–Aug");

    const taxStreams = [
      { name: "UAE Domestic Tax Invoices", rate: "5% UAE VAT", rows: sales.filter(r => r.transaction_type === "Domestic Tax Invoice") },
      { name: "UAE Uninvoiced Delivery Notes", rate: "5% Output VAT (Unbilled)", rows: sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)") },
      { name: "UAE Customer Credit Notes (Returns)", rate: "-5% VAT Reversal", rows: sales.filter(r => r.is_return_cn === 1) },
      { name: "KSA Overland Exports", rate: "0% Zero-Rated VAT", rows: sales.filter(r => r.sales_channel === "KSA Export") },
    ];
    const taxRowsHtml = taxStreams.map(st => {
      const n = sumBy(st.rows, "net_revenue_aed");
      const v = sumBy(st.rows, "vat_aed");
      const g = sumBy(st.rows, "gross_revenue_aed");
      const sh = totSales > 0 ? (100 * n / totSales).toFixed(2) + "%" : "0.00%";
      return `<tr>
        <td><strong>${escHtml(st.name)}</strong></td>
        <td><span class="pill ${st.rate.startsWith("0%")?"pill-ok":(st.rate.startsWith("-5%")?"pill-bad":"pill-info")}">${escHtml(st.rate)}</span></td>
        <td class="num">${fmtAED(n)}</td>
        <td class="num">${fmtAED(v)}</td>
        <td class="num"><strong>${fmtAED(g)}</strong></td>
        <td class="num">${sh}</td>
      </tr>`;
    }).join("") + `<tr style="background:#F8FAFC;font-weight:700;border-top:2px solid #CBD5E1;">
      <td>Total Sales Revenue</td>
      <td>Blended ${totSales > 0 ? (100 * totSalesVat / totSales).toFixed(2) : "0.00"}% VAT</td>
      <td class="num">${fmtAED(totSales)}</td>
      <td class="num">${fmtAED(totSalesVat)}</td>
      <td class="num">${fmtAED(totSalesGross)}</td>
      <td class="num">100.00%</td>
    </tr>`;

    let cum = 0;
    const custRowsHtml = custEntries.slice(0, 12).map(([pid, val], i) => {
      cum += val;
      const cRows = sales.filter(r => r.party_id === pid);
      const cNet = sumBy(cRows, "net_revenue_aed");
      const cVat = sumBy(cRows, "vat_aed");
      const cGross = sumBy(cRows, "gross_revenue_aed");
      const p = partyMap[pid] || {};
      const sh = activeTot > 0 ? (100 * val / activeTot).toFixed(2) : "0.00";
      const csh = activeTot > 0 ? (100 * cum / activeTot).toFixed(2) : "0.00";
      return `<tr><td>#${i+1}</td><td><strong>${pid}</strong></td><td>${escHtml(p.uae_emirate || p.country || "")}</td>
        <td>${p.is_dual_role_trader ? '<span class="pill pill-dual">Dual-Role</span>' : 'Customer'}</td>
        <td class="num">${fmtAED(cNet)}</td><td class="num">${fmtAED(cVat)}</td><td class="num"><strong>${fmtAED(cGross)}</strong></td>
        <td class="num">${sh}%</td><td class="num">${csh}%</td></tr>`;
    }).join("");

    root.innerHTML = `
      <div class="section-hdr">
        <div>
          <h2>Sales &amp; Revenue Analysis — With Tax vs. Without Tax</h2>
          <div class="sub">Active chart basis: <strong>${modeLabel}</strong> &bull; UAE domestic sales carry 5% VAT; KSA exports are 0% zero-rated.</div>
        </div>
        <div>
          <span style="font-size:11px;font-weight:700;color:#475569;margin-right:6px;">TAX BASIS:</span>
          <div class="toggle-group" id="salesTaxToggle">
            <button class="toggle-btn ${salesTaxMode==="NET"?"active":""}" data-taxmode="NET">Without Tax (Excl. VAT)</button>
            <button class="toggle-btn ${salesTaxMode==="GROSS"?"active":""}" data-taxmode="GROSS">With Tax (Incl. 5% VAT)</button>
          </div>
        </div>
      </div>
      ${renderGrowthStrip(salesTaxMode === "GROSS" ? "Gross Sales (Incl. Tax)" : "Net Sales (Excl. Tax)", growth)}
      <div class="kpi-grid">
        <div class="kpi" data-tip="Total Sales Without Tax (Net Revenue excluding 5% UAE VAT)."><div class="lbl">Sales Without Tax (Excl. VAT)</div><div class="val">${fmtShort(totSales)}</div><div class="note">${fmtAED(totSales)}</div></div>
        <div class="kpi amber" data-tip="5% UAE Output VAT across domestic tax invoices &amp; uninvoiced DNs, net of credit notes (KSA exports = 0% VAT)."><div class="lbl">Output Tax (5% UAE VAT)</div><div class="val">${fmtShort(totSalesVat)}</div><div class="note">${totSales > 0 ? (100*totSalesVat/totSales).toFixed(2) : "0.00"}% effective blended VAT</div></div>
        <div class="kpi indigo" data-tip="Total Sales With Tax Included (Net Revenue + 5% UAE Output VAT)."><div class="lbl">Sales With Tax (Incl. VAT)</div><div class="val">${fmtShort(totSalesGross)}</div><div class="note">${fmtAED(totSalesGross)}</div></div>
        <div class="kpi"><div class="lbl">UAE Tax Invoices (${salesTaxMode==="GROSS"?"Incl. Tax":"Excl. Tax"})</div><div class="val">${fmtShort(activeDomInv)}</div><div class="note">Formal 5% VAT Tax Invoices</div></div>
        <div class="kpi amber"><div class="lbl">Uninvoiced DNs (${salesTaxMode==="GROSS"?"Incl. Tax":"Excl. Tax"})</div><div class="val">${fmtShort(activeDomDn)}</div><div class="note">Aug–Sep 2026 awaiting Tax Invoices</div></div>
        <div class="kpi teal"><div class="lbl">KSA Export Revenue (0% VAT)</div><div class="val">${fmtShort(activeExp)}</div><div class="note">Zero-rated: Net = Gross (${fmtShort(activeDomCn)} CNs)</div></div>
      </div>
      <div class="panel">
        <h3>Sales With Tax vs. Without Tax Breakdown by Billing Stream (AED) <span>Exact Net + 5% VAT = Gross</span></h3>
        <div class="p-desc">Side-by-side reconciliation of Sales Without Tax (Net), 5% UAE Output VAT, and Sales With Tax Included (Gross) across all revenue streams.</div>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Billing Stream</th><th>VAT Treatment</th><th class="num">Without Tax (Net AED)</th><th class="num">5% UAE VAT (AED)</th><th class="num">With Tax (Gross AED)</th><th class="num">Net Share %</th></tr></thead>
          <tbody>${taxRowsHtml}</tbody>
        </table></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Sales by Month — ${salesTaxMode==="GROSS"?"With Tax (Gross)":"Without Tax (Net)"} <span>2025-05 – 2026-09*</span></h3>
          ${renderStackedMonthlySvg(mKeys, [
            {label: "UAE Domestic (" + (salesTaxMode==="GROSS"?"Incl. 5% VAT":"Excl. VAT") + ")", color: COLORS.sales, values: sDom},
            {label: "KSA Overland Exports (0% VAT)", color: COLORS.export, values: sExp},
          ])}
        </div>
        <div class="panel">
          <h3>Sales by Product Category (${salesTaxMode==="GROSS"?"Incl. Tax":"Excl. Tax"}) <span>Realized Avg: AED ${avgPriceMT.toFixed(0)}/MT</span></h3>
          ${renderHBarList(groupSum(sales, r => r.product_category, valKey), COLORS.sales, 10, fmtShort, activeTot)}
        </div>
      </div>
      <div class="panel">
        <h3>Top-Performing Customers — Without Tax, 5% VAT &amp; With Tax Included <span>Top 12 = 79.21% Unfiltered</span></h3>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Rank</th><th>Customer ID</th><th>Region</th><th>Role</th><th class="num">Without Tax (Net)</th><th class="num">5% VAT</th><th class="num">With Tax (Gross)</th><th class="num">Share %</th><th class="num">Cum. %</th></tr></thead>
          <tbody>${custRowsHtml}</tbody>
        </table></div>
      </div>
      ${renderOptionBPrivacyNote("Sales Transaction Detail")}`;

  // =========================================================================
  // PAGE 3: PURCHASE & SUPPLIER ANALYSIS (Enhanced with MoM/YoY + Drill-Down)
  // =========================================================================
  } else if (activePage === 3) {
    const mKeys = monthsOf(proc);
    const pDom = mKeys.map(m => sumBy(proc.filter(r => ymOf(r.txn_date) === m && r.procurement_channel === "Domestic Stockist (UAE)"), "net_purchases_aed"));
    const pImp = mKeys.map(m => sumBy(proc.filter(r => ymOf(r.txn_date) === m && r.procurement_channel === "Overseas Direct Import"), "net_purchases_aed"));
    const growth = computeGrowthStats(proc, "net_purchases_aed", ["05","06","07","08"], "May–Aug");
    const supEntries = groupSum(proc, r => r.party_id, "net_purchases_aed");
    const supTable = supEntries.slice(0, 12).map(([pid, netV], i) => {
      const pRows = proc.filter(r => r.party_id === pid);
      const cnV = Math.abs(sumBy(pRows.filter(r => r.net_purchases_aed < 0), "net_purchases_aed"));
      const docs = new Set(pRows.filter(r => r.net_purchases_aed > 0).map(r => r.document_no)).size;
      const mt = sumBy(pRows, "qty_mt");
      const p = partyMap[pid] || {};
      const ch = pRows[0] ? pRows[0].procurement_channel : "";
      const sh = totProc > 0 ? (100 * netV / totProc).toFixed(1) + "%" : "0.0%";
      return `<tr><td>#${i+1}</td><td><strong>${pid}</strong></td><td>${escHtml(ch)}</td><td>${escHtml(p.uae_emirate || p.country || "")}</td>
        <td class="num">${docs}</td><td class="num">${fmtMT(mt)}</td><td class="num">${fmtAED(cnV)}</td><td class="num">${fmtAED(netV)}</td><td class="num">${sh}</td></tr>`;
    }).join("");

    root.innerHTML = `
      ${renderGrowthStrip("Steel Procurement", growth)}
      <div class="kpi-grid">
        <div class="kpi indigo"><div class="lbl">Total Steel Procurement</div><div class="val">${fmtShort(totProc)}</div><div class="note">UAE + Overseas Mill (@ 3.6725 peg)</div></div>
        <div class="kpi"><div class="lbl">Net UAE Stockist Purchases</div><div class="val">${fmtShort(domProc)}</div><div class="note">Net of ${fmtShort(Math.abs(sumBy(proc.filter(r => r.net_purchases_aed < 0), "net_purchases_aed")))} supplier CN returns</div></div>
        <div class="kpi teal"><div class="lbl">Overseas Mill Imports</div><div class="val">$${(impProcUSD/1e6).toFixed(2)}M</div><div class="note">${fmtShort(impProcAED)} across ${fmtMT(sumBy(proc.filter(r => r.procurement_channel === "Overseas Direct Import"), "qty_mt"))}</div></div>
        <div class="kpi amber"><div class="lbl">Known Procured Weight</div><div class="val">${fmtMT(sumBy(proc, "qty_mt"))}</div><div class="note">Feb–Sep 2026 local bills omit weight</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Purchase Trends: UAE Stockists vs. Overseas Mills <span>AED</span></h3>
          ${renderStackedMonthlySvg(mKeys, [
            {label: "UAE Domestic Stockists (Net)", color: COLORS.purchase, values: pDom},
            {label: "Overseas Mill Shipments (AED Peg)", color: COLORS.export, values: pImp},
          ])}
        </div>
        <div class="panel">
          <h3>Purchases by Steel Product Category <span>AED</span></h3>
          ${renderHBarList(groupSum(proc, r => r.product_category, "net_purchases_aed"), COLORS.purchase, 10, fmtShort, totProc)}
        </div>
      </div>
      <div class="panel">
        <h3>Supplier Performance Scorecard (Top 12 Steel Suppliers)</h3>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Rank</th><th>Supplier ID</th><th>Channel</th><th>Origin</th><th class="num">Bills/Ships</th><th class="num">Known MT</th><th class="num">CN Returns</th><th class="num">Net Spend (AED)</th><th class="num">Share %</th></tr></thead>
          <tbody>${supTable}</tbody>
        </table></div>
      </div>
      ${renderOptionBPrivacyNote("Procurement & Mill Shipment Detail")}`;

  // =========================================================================
  // PAGE 4: EXPENSE ANALYSIS (Enhanced with MoM/YoY + Option A Payroll + Drill-Down)
  // =========================================================================
  } else if (activePage === 4) {
    const mKeys = monthsOf(exp);
    const ePay = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.expense_category === "Payroll & Salaries"), "verified_opex_aed"));
    const eLog = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.cost_pool === "Direct Logistics, Slitting & Clearing"), "verified_opex_aed"));
    const eCom = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.expense_category === "Sales Commissions"), "verified_opex_aed"));
    const eAdm = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.cost_pool === "SG&A, Payroll & Commissions" && !["Payroll & Salaries","Sales Commissions"].includes(r.expense_category)), "verified_opex_aed"));
    const exclCargo = sumBy(exp, "passthrough_cargo_base_aed");
    const exclCapex = sumBy(exp, "capex_fixed_asset_aed");
    const growth = computeGrowthStats(exp, "verified_opex_aed", ["04","05","06","07","08"], "Apr–Aug");

    root.innerHTML = `
      ${renderGrowthStrip("Verified OpEx", growth)}
      <div class="kpi-grid">
        <div class="kpi teal"><div class="lbl">Total Verified OpEx</div><div class="val">${fmtShort(totOpex)}</div><div class="note">${totSales > 0 ? (100*totOpex/totSales).toFixed(2) : "0.00"}% of Net Sales (Tracked OpEx)</div></div>
        <div class="kpi indigo"><div class="lbl">Aggregated Payroll Pool</div><div class="val">${fmtShort(payrollOpex)}</div><div class="note">Option A: Individual salaries protected</div></div>
        <div class="kpi"><div class="lbl">Direct Logistics &amp; Slitting</div><div class="val">${fmtShort(directLogOpex)}</div><div class="note">Freight, slitting, duty &amp; ~1.72% clearing fee</div></div>
        <div class="kpi amber"><div class="lbl">Sales Commissions</div><div class="val">${fmtShort(commOpex)}</div><div class="note">Paid Apr &amp; Aug 2026 (1-mo cash lag)</div></div>
        <div class="kpi crimson"><div class="lbl">Excluded Non-OpEx Items</div><div class="val">${fmtShort(exclCargo + exclCapex)}</div><div class="note">Cargo Base ${fmtShort(exclCargo)} + Truck CapEx ${fmtShort(exclCapex)}</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Operating Expense &amp; Aggregated Salary Trend <span>Privacy-Safe Option A</span></h3>
          ${renderStackedMonthlySvg(mKeys, [
            {label: "Aggregated Payroll & Salaries", color: COLORS.purchase, values: ePay},
            {label: "Direct Logistics, Slitting & Clearing", color: COLORS.expense, values: eLog},
            {label: "Sales Commissions", color: COLORS.warn, values: eCom},
            {label: "Admin, Visa, License & PRO", color: COLORS.slate, values: eAdm},
          ])}
        </div>
        <div class="panel">
          <h3>Verified Operating Expenses by Category <span>Excludes Pass-Through &amp; CapEx</span></h3>
          ${renderHBarList(groupSum(exp.filter(r => r.verified_opex_aed > 0), r => r.expense_category, "verified_opex_aed"), COLORS.expense, 10, fmtShort, totOpex)}
        </div>
      </div>
      ${renderOptionBPrivacyNote("Expense & Direct Services Detail")}`;

  // =========================================================================
  // PAGE 5: IMPORT & EXPORT ANALYSIS (Enhanced with MoM/YoY + Drill-Down)
  // =========================================================================
  } else if (activePage === 5) {
    const impRows = proc.filter(r => r.procurement_channel === "Overseas Direct Import");
    const expRows = sales.filter(r => r.sales_channel === "KSA Export");
    const mKeys = monthsOf(impRows, expRows);
    const mImp = mKeys.map(m => sumBy(impRows.filter(r => ymOf(r.txn_date) === m), "net_purchases_aed"));
    const mExp = mKeys.map(m => sumBy(expRows.filter(r => ymOf(r.txn_date) === m), "net_revenue_aed"));
    const impGrowth = computeGrowthStats(impRows, "net_purchases_aed", ["05","06","07","08"], "May–Aug");
    const expGrowth = computeGrowthStats(expRows, "net_revenue_aed", ["06","07","08"], "Jun–Aug");

    root.innerHTML = `
      <div class="alert-banner alert-info">
        <div><strong>Currency &amp; Inventory Classification Note:</strong> Overseas mill imports are contracted in <strong>USD</strong> and converted at the official <strong>1 USD = 3.6725 AED peg</strong> for chart comparison against <strong>AED</strong> KSA exports — never compare raw USD import values directly against AED export values without currency conversion. Received stock (<code>IN STOCK JAN-26</code>) and unreceived <code>OPEN_ORDER</code> contracts are shown separately below.</div>
      </div>
      <div class="growth-strip">
        <div class="growth-card">
          <div><div class="g-title">Imports Matched YoY (May–Aug 2026 vs. 2025)</div><div class="g-detail">${fmtShort(impGrowth.cySum)} vs. ${fmtShort(impGrowth.pySum)} (AED @ 3.6725 peg)</div></div>
          <div class="growth-pill ${impGrowth.yoyPct > 0 ? "gp-up" : "gp-flat"}">${fmtPct(impGrowth.yoyPct)}</div>
        </div>
        <div class="growth-card">
          <div><div class="g-title">KSA Exports Matched YoY (Jun–Aug 2026 vs. 2025)</div><div class="g-detail">${fmtShort(expGrowth.cySum)} vs. ${fmtShort(expGrowth.pySum)} (Exports halted post Jan-26)</div></div>
          <div class="growth-pill ${expGrowth.yoyPct < 0 ? "gp-down" : "gp-flat"}">${fmtPct(expGrowth.yoyPct)}</div>
        </div>
      </div>
      <div class="kpi-grid">
        <div class="kpi indigo" data-tip="Contracted CIF value in USD converted at 1 USD = 3.6725 AED peg."><div class="lbl">Overseas Import CIF Value</div><div class="val">$${(impProcUSD/1e6).toFixed(2)}M</div><div class="note">${fmtAED(impProcAED)} &bull; ${fmtMT(sumBy(impRows, "qty_mt"))}</div></div>
        <div class="kpi teal" data-tip="Zero-rated overland steel exports billed in AED to Riyadh buyers."><div class="lbl">KSA Overland Export Value</div><div class="val">${fmtShort(expSales)}</div><div class="note">${fmtAED(expSales)} &bull; ${fmtMT(sumBy(expRows, "qty_mt"))}</div></div>
        <div class="kpi emerald" data-tip="Received imported lots tagged IN STOCK JAN-26. Source snapshot only; separate from Open Purchase Orders."><div class="lbl">Physical Imported Stock (Jan-26)</div><div class="val">${fmtShort(physInvVal)}</div><div class="note">${fmtMT(physInvMT)} &bull; ${physInvLots} lots &bull; Source snapshot</div></div>
        <div class="kpi amber" data-tip="Ordered mill contracts tagged OPEN_ORDER. Ordered material, NOT received physical stock."><div class="lbl">Open Mill Purchase Orders</div><div class="val">${fmtShort(openPoVal)}</div><div class="note">${fmtMT(openPoMT)} &bull; ${openPoCount} open orders &bull; Not received</div></div>
        <div class="kpi"><div class="lbl">Trade Corridors</div><div class="val">China/India &rarr; KSA</div><div class="note">16 China + 1 India ships | 63 Riyadh invoices</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Cross-Border Trade: Mill Imports (AED Peg) vs. Riyadh Exports (AED)</h3>
          <div class="p-desc">Both series are converted to AED (Imports @ 3.6725 AED/USD peg) for valid side-by-side comparison.</div>
          ${renderGroupedMonthlySvg(mKeys, [
            {label: "Overseas Mill Imports (AED @ 3.6725)", color: COLORS.purchase, values: mImp},
            {label: "KSA Overland Exports (AED, 0% VAT)", color: COLORS.export, values: mExp},
          ])}
        </div>
        <div class="panel">
          <h3>Import Disposition &amp; Origin Breakdown (Separated by Status)</h3>
          ${renderHBarList(groupSum(impRows, r => r.origin_country + " • " + r.stock_disposition, "net_purchases_aed"), COLORS.purchase, 8, fmtShort, impProcAED)}
          <h3 style="margin-top:14px;">Export Revenue by Riyadh Customer (KSA, AED)</h3>
          ${renderHBarList(groupSum(expRows, r => r.party_id + " (" + r.destination_region + ")", "net_revenue_aed"), COLORS.export, 6, fmtShort, expSales)}
        </div>
      </div>`;

  // =========================================================================
  // PAGE 6: PAYMENT ANALYSIS (Preserved + Upgraded Hover Tooltips)
  // =========================================================================
  } else if (activePage === 6) {
    const mKeys = monthsOf(pay);
    const mIn  = mKeys.map(m => sumBy(pay.filter(r => ymOf(r.txn_date) === m), "payments_received_aed"));
    const mOut = mKeys.map(m => sumBy(pay.filter(r => ymOf(r.txn_date) === m), "payments_made_aed"));
    const arOpenByCust = groupSum(pay.filter(r => r.subledger === "2025 Domestic AR"), r => r.party_id, "outstanding_receivable_aed").filter(e => Math.abs(e[1]) > 0.5);
    const apOpenBySup  = groupSum(pay.filter(r => r.outstanding_payable_aed !== 0), r => r.party_id + " (" + r.subledger + ")", "outstanding_payable_aed").filter(e => Math.abs(e[1]) > 5);

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi emerald"><div class="lbl">Payments Received (2025 AR)</div><div class="val">${fmtShort(payRecv)}</div><div class="note">${fmtAED(payRecv)} cash-posted</div></div>
        <div class="kpi indigo"><div class="lbl">Verified Payments Made</div><div class="val">${fmtShort(payMade)}</div><div class="note">2025 AP + USD Import Wires + Paid SG&amp;A</div></div>
        <div class="kpi amber"><div class="lbl">Unposted 2025 AR Balance</div><div class="val">${fmtShort(outAR)}</div><div class="note">Includes STATUS=1 backlog, PDCs &amp; True Open (see Page 8)</div></div>
        <div class="kpi crimson"><div class="lbl">Outstanding Payables</div><div class="val">${fmtShort(outAP)}</div><div class="note">2025 Local AP ${fmtShort(domApOpen)} + Open Mill ${fmtShort(impApOpen)}</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Cash Settlement Timeline: Receipts vs. Disbursements</h3>
          ${renderGroupedMonthlySvg(mKeys, [
            {label: "Customer Payments Received (2025 AR)", color: COLORS.inflow, values: mIn},
            {label: "Payments Made (AP + Mill USD Wires + SG&A)", color: COLORS.purchase, values: mOut},
          ])}
        </div>
        <div class="panel">
          <h3>Payments Made by Settlement Method <span>AED</span></h3>
          ${renderHBarList(groupSum(pay.filter(r => r.payments_made_aed > 0), r => r.payment_method, "payments_made_aed"), COLORS.purchase, 8, fmtShort, payMade)}
        </div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Unposted 2025 Customer Receivables (PARTY_014 Netted to AED 0)</h3>
          ${renderHBarList(arOpenByCust, COLORS.warn, 8, fmtShort, outAR)}
        </div>
        <div class="panel">
          <h3>Outstanding Supplier Payables (2025 AP + Open Mill Contracts)</h3>
          ${renderHBarList(apOpenBySup, COLORS.alert, 8, fmtShort, outAP)}
        </div>
      </div>`;

  // =========================================================================
  // PAGE 7: INVENTORY & ORDER ANALYSIS (Strictly Separated Stock vs. Open POs)
  // =========================================================================
  } else if (activePage === 7) {
    const impRows = proc.filter(r => r.procurement_channel === "Overseas Direct Import");
    const inStockRows = impRows.filter(r => r.stock_disposition === "IN STOCK JAN-26");
    const openImpRows = impRows.filter(r => r.stock_disposition === "OPEN_ORDER");
    const compImpRows = impRows.filter(r => ["SOLD", "RECEIVED_UNSPECIFIED"].includes(r.stock_disposition));

    const inStockVal = sumBy(inStockRows, "net_purchases_aed");
    const inStockMT  = sumBy(inStockRows, "qty_mt");
    const openImpVal = sumBy(openImpRows, "net_purchases_aed");
    const openImpMT  = sumBy(openImpRows, "qty_mt");
    const openImpUSD = sumBy(openImpRows, "import_usd_amount");
    const compImpVal = sumBy(compImpRows, "net_purchases_aed");
    const compImpMT  = sumBy(compImpRows, "qty_mt");

    const domTaxDocs = new Set(sales.filter(r => r.transaction_type === "Domestic Tax Invoice").map(r => r.document_no)).size;
    const domDnDocs  = new Set(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)").map(r => r.document_no)).size;
    const expDocCnt  = new Set(sales.filter(r => r.sales_channel === "KSA Export").map(r => r.document_no)).size;

    const mAlign = monthsOf(sales, proc);
    const mProcAed = mAlign.map(m => sumBy(proc.filter(r => ymOf(r.txn_date) === m), "net_purchases_aed"));
    const mSaleAed = mAlign.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m), "net_revenue_aed"));

    const slowRows = inStockRows.map(r => {
      const refStart = r.received_date || r.txn_date;
      const ageDays = daysBetween(DATA.meta.cutoffDate, refStart);
      return { ...r, age_days: ageDays };
    }).sort((a, b) => (b.age_days || 0) - (a.age_days || 0));

    root.innerHTML = `
      <div class="alert-banner alert-warn">
        <div><strong>Inventory Scope &amp; Separation Standard:</strong> <strong>Physical Inventory</strong> (received material tagged <code>IN STOCK JAN-26</code>) and <strong>Open Purchase Orders</strong> (ordered material tagged <code>OPEN_ORDER</code>, not yet received) are reported strictly separately below. Because the source workbook contains no post-Jan 2026 physical domestic warehouse count (and 77.5% of post-Jan local sales omit MT weights), the physical inventory cards represent the <strong>available Jan-2026 source-data snapshot</strong> — not verified live Sep-2026 yard stock.</div>
      </div>

      <div class="section-hdr">
        <div>
          <h2>Physical Inventory (Source-Data Snapshot) vs. Open Purchase Orders</h2>
          <div class="sub">Distinct operational KPIs: received material on hand (Jan-26 tag) is never merged with unreceived mill purchase orders.</div>
        </div>
      </div>

      <div class="kpi-grid">
        <div class="kpi emerald" data-tip="<strong>Physical Inventory Value (Jan-26 Snapshot)</strong><br>Received imported mill lots tagged IN STOCK JAN-26. Valuation Date: Jan-2026 source snapshot (does not reflect unrecorded post-Jan drawdowns).">
          <div class="lbl">Physical Inventory Value (AED)</div>
          <div class="val">${fmtShort(inStockVal)}</div>
          <div class="note">${fmtAED(inStockVal)} &bull; Valuation Date: <strong>Jan-2026 snapshot</strong></div>
        </div>
        <div class="kpi teal" data-tip="Physical weight and lot count of received imported steel tagged IN STOCK JAN-26.">
          <div class="lbl">Physical Stock Quantity &amp; Lots</div>
          <div class="val">${fmtMT(inStockMT)}</div>
          <div class="note"><strong>${inStockRows.length} stock lots</strong> (received China mill cargo; snapshot only)</div>
        </div>
        <div class="kpi amber" data-tip="<strong>Open Purchase Orders (AED)</strong><br>Ordered overseas mill contracts tagged OPEN_ORDER. Ordered material — NOT received physical inventory.">
          <div class="lbl">Open Purchase Orders (AED)</div>
          <div class="val">${fmtShort(openImpVal)}</div>
          <div class="note">${fmtUSD(openImpUSD)} @ 3.6725 &bull; Ordered, NOT received stock</div>
        </div>
        <div class="kpi amber" data-tip="Tonnage and contract count of unreceived overseas mill orders.">
          <div class="lbl">Open Order Quantity &amp; Count</div>
          <div class="val">${fmtMT(openImpMT)}</div>
          <div class="note"><strong>${openImpRows.length} open orders</strong> (Jun-2026 HR Coil mill contracts)</div>
        </div>
        <div class="kpi" data-tip="Completed / sold mill shipments vs. domestic/export billing pipeline.">
          <div class="lbl">Completed Shipments &amp; Sales Pipeline</div>
          <div class="val">${compImpRows.length} Mill / ${domDnDocs} Open DN</div>
          <div class="note">Mill Sold: ${fmtShort(compImpVal)} (${fmtMT(compImpMT)}) &bull; Sales: ${domTaxDocs + expDocCnt} invoiced</div>
        </div>
        <div class="kpi muted" data-tip="Company-wide Sep-2026 physical yard stock across domestic + import lots is unavailable in the source workbook.">
          <div class="lbl">Total Live Yard Stock (All Yards)</div>
          <div class="val">Unavailable</div>
          <div class="note">Missing: Sep-2026 physical count &amp; 2026 local MT weights</div>
        </div>
      </div>

      <div class="grid-2-eq">
        <div class="panel">
          <h3>Physical Inventory Snapshot by Product (AED &amp; MT) <span>Received &bull; Jan-2026 Tag Only</span></h3>
          <div class="p-desc">Strictly received lots tagged <code>IN STOCK JAN-26</code> (${inStockRows.length} lots &bull; ${fmtMT(inStockMT)} &bull; ${fmtAED(inStockVal)}). Excludes Open Purchase Orders.</div>
          ${renderHBarList(groupSum(inStockRows, r => r.product_category, "net_purchases_aed"), COLORS.inflow, 8, fmtShort, inStockVal)}
          <div style="margin-top:12px;padding-top:10px;border-top:1px solid #F1F5F9;">
            <div style="font-size:11px;font-weight:700;color:#475569;margin-bottom:6px;text-transform:uppercase;">Physical Stock Tonnage by Product (MT)</div>
            ${renderHBarList(groupSum(inStockRows, r => r.product_category, "qty_mt"), COLORS.export, 8, fmtMT, inStockMT)}
          </div>
        </div>
        <div class="panel">
          <h3>Open Purchase Orders — Ordered, Not Received <span>${openImpRows.length} Active Orders &bull; ${fmtMT(openImpMT)}</span></h3>
          <div class="p-desc">Strictly unreceived mill purchase orders (<code>OPEN_ORDER</code>, ${fmtAED(openImpVal)} generalized). Excluded from physical inventory KPIs until warehouse receipt. Individual contract details omitted under Option B.</div>
          ${renderHBarList(groupSum(openImpRows, r => r.product_category + " (" + r.party_id + " • " + ymOf(r.txn_date) + ")", "net_purchases_aed"), COLORS.warn, 8, fmtShort, openImpVal)}
          <div class="tbl-wrap" style="margin-top:10px;"><table class="tbl">
            <thead><tr><th>Supplier</th><th>Product Category</th><th>Order Month</th><th class="num">Open Orders</th><th class="num">Weight (MT)</th><th class="num">Order Value (AED)</th></tr></thead>
            <tbody>${openImpRows.length ? `<tr>
              <td><strong>${escHtml(openImpRows[0].party_id)}</strong></td>
              <td>${escHtml(openImpRows[0].product_category)}</td>
              <td>${escHtml(ymOf(openImpRows[0].txn_date))}</td>
              <td class="num">${openImpRows.length}</td>
              <td class="num">${fmtMT(openImpMT)}</td>
              <td class="num">${fmtAED(openImpVal)}</td>
            </tr>` : "<tr><td colspan='6' style='text-align:center;color:#64748B;'>No open mill orders match active filters.</td></tr>"}</tbody>
          </table></div>
        </div>
      </div>

      <div class="grid-2">
        <div class="panel">
          <h3>Procurement vs. Sales Demand Alignment Over Time (AED)</h3>
          <div class="p-desc">Compares monthly procurement waves against net sales revenue to assess replenishment timing.</div>
          ${renderGroupedMonthlySvg(mAlign, [
            {label: "Steel Procurement (UAE + Mill Imports)", color: COLORS.purchase, values: mProcAed},
            {label: "Net Sales Revenue (Domestic + Export)", color: COLORS.sales, values: mSaleAed},
          ])}
        </div>
        <div class="panel">
          <h3>Order Fulfillment Status Breakdown (AED) <span>Separated by Operational Stage</span></h3>
          <div class="p-desc">Clearly separates received stock snapshot from open unreceived orders and completed sales/mill flows. Analytical reference: <em>Physical Stock + Open Orders</em> = ${fmtShort(inStockVal + openImpVal)} (combines received Jan-26 snapshot with unreceived POs — do not treat as on-hand stock).</div>
          ${renderHBarList([
            ["Completed Sales: UAE Tax Invoices (" + domTaxDocs + " docs)", domInvSales],
            ["Completed Sales: KSA Exports (" + expDocCnt + " docs)", expSales],
            ["Open Billing: Uninvoiced Delivery Notes (" + domDnDocs + " docs)", domDnSales],
            ["Physical Stock Snapshot: IN STOCK JAN-26 (" + inStockRows.length + " lots)", inStockVal],
            ["Open Purchase Orders: Unreceived Mill POs (" + openImpRows.length + " orders)", openImpVal],
            ["Completed / Sold Import Lots (" + compImpRows.length + " lots)", compImpVal],
          ], COLORS.sales, 6, fmtShort)}
        </div>
      </div>

      <div class="panel">
        <h3>Physical Inventory Holding Age by Category — Jan-26 Snapshot Summary <span>Static Jan-26 Tag &bull; Month-Generalized</span></h3>
        <div class="p-desc">Aggregated by steel product category across lots tagged <code>IN STOCK JAN-26</code> (individual mill invoice rows omitted under Option B). Post-Jan 2026 local drawdowns are unrecorded, so physical yard verification is required.</div>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Product Category</th><th class="num">Stock Lots</th><th>Receipt Months</th><th class="num">Avg Days Held*</th><th class="num">Weight (MT)</th><th class="num">CIF Value (AED)</th><th class="num">Share %</th></tr></thead>
          <tbody>${(() => {
            const byCat = {};
            slowRows.forEach(r => {
              const c = r.product_category || "Other";
              if (!byCat[c]) byCat[c] = { cat: c, lots: 0, mt: 0, aed: 0, ageSum: 0, months: new Set() };
              byCat[c].lots += 1;
              byCat[c].mt += Number(r.qty_mt) || 0;
              byCat[c].aed += Number(r.net_purchases_aed) || 0;
              byCat[c].ageSum += Number(r.age_days) || 0;
              byCat[c].months.add(ymOf(r.received_date || r.txn_date));
            });
            return Object.values(byCat).sort((a, b) => b.aed - a.aed).map(c => {
              const avgAge = c.lots ? Math.round(c.ageSum / c.lots) : 0;
              const sh = inStockVal > 0 ? (100 * c.aed / inStockVal).toFixed(1) + "%" : "0.0%";
              return `<tr>
                <td><strong>${escHtml(c.cat)}</strong></td>
                <td class="num">${c.lots}</td>
                <td>${escHtml([...c.months].sort().join(", "))}</td>
                <td class="num"><span class="pill ${avgAge>240?"pill-bad":"pill-warn"}">${avgAge} d</span></td>
                <td class="num">${fmtMT(c.mt)}</td>
                <td class="num">${fmtAED(c.aed)}</td>
                <td class="num">${sh}</td>
              </tr>`;
            }).join("") || "<tr><td colspan='7' style='text-align:center;color:#64748B;'>No IN STOCK JAN-26 lots match active filters.</td></tr>";
          })()}</tbody>
        </table></div>
      </div>`;

  // =========================================================================
  // PAGE 8: RECEIVABLES & PAYABLES + AGING ANALYSIS (NEW — Section 3)
  // =========================================================================
  } else if (activePage === 8) {
    const arByCust = computeCustomerArSummary(pay, agingAsOf);
    const arCustList = Object.values(arByCust).filter(c => Math.abs(c.unposted) > 0.5).sort((a, b) => b.unposted - a.unposted);
    const arTrueOpenTot = arCustList.reduce((s, c) => s + c.trueOpen, 0);
    const arBacklogTot  = arCustList.reduce((s, c) => s + c.backlog, 0);
    const arPdcTot      = arCustList.reduce((s, c) => s + c.pdc, 0);

    // Aging buckets (0-30, 31-60, 61-90, Above 90, Current) based on contractual due_date!
    const bucketOrder = ["Current / Not Due", "0–30 Days", "31–60 Days", "61–90 Days", "Above 90 Days"];
    const arBuckets = Object.fromEntries(bucketOrder.map(b => [b, 0]));
    const apDomBuckets = Object.fromEntries(bucketOrder.map(b => [b, 0]));
    const apImpBuckets = Object.fromEntries(bucketOrder.map(b => [b, 0]));

    let arOverdueTrueOpen = 0;
    let apDomOverdue = 0;
    let apDomOpenTot = 0;
    let apImpOpenTot = 0;

    // Group AR & AP multi-instalment tranches to INVOICE level first so paid 2-tranche invoices (e.g., SAL_INV_013) never show false open balances!
    const netZeroArParties = new Set(Object.values(arByCust).filter(c => Math.abs(c.unposted) <= 0.5).map(c => c.party_id));
    const arInvMap = {};
    pay.filter(r => r.subledger === "2025 Domestic AR" && !netZeroArParties.has(r.party_id)).forEach(r => {
      const k = r.party_id + "|" + r.document_no;
      if (!arInvMap[k]) arInvMap[k] = { party_id: r.party_id, document_no: r.document_no, due_date: r.due_date, status: r.settlement_status, bal: 0 };
      arInvMap[k].bal += Number(r.outstanding_receivable_aed) || 0;
    });
    Object.values(arInvMap).filter(inv => inv.bal > 0.01).forEach(inv => {
      const d = daysBetween(agingAsOf, inv.due_date);
      arBuckets[agingBucket(d)] += inv.bal;
      if (inv.status === "OPEN_UNPAID" && d > 0) arOverdueTrueOpen += inv.bal;
    });

    const apInvMap = {};
    pay.filter(r => r.subledger !== "2025 Domestic AR" && r.flow_type !== "SG&A & Payroll Disbursement" && r.settlement_status !== "PAID_RECONCILED").forEach(r => {
      const k = r.subledger + "|" + r.party_id + "|" + r.document_no;
      if (!apInvMap[k]) apInvMap[k] = { party_id: r.party_id, document_no: r.document_no, subledger: r.subledger, has_due: Number(r.has_contractual_due_date)===1, due_date: r.due_date, inv_date: r.inv_date, status: r.settlement_status, bal: 0 };
      apInvMap[k].bal += Number(r.outstanding_payable_aed) || 0;
    });
    Object.values(apInvMap).filter(inv => inv.bal > 0.01).forEach(inv => {
      if (inv.has_due) {
        apDomOpenTot += inv.bal;
        const d = daysBetween(agingAsOf, inv.due_date);
        apDomBuckets[agingBucket(d)] += inv.bal;
        if (d > 0) apDomOverdue += inv.bal;
      } else {
        apImpOpenTot += inv.bal;
        const d = daysBetween(agingAsOf, inv.inv_date);
        apImpBuckets[agingBucket(d)] += inv.bal;
      }
    });

    const mTrend = monthsOf(pay.filter(r => r.payments_received_aed > 0 || (r.payments_made_aed > 0 && r.flow_type !== "SG&A & Payroll Disbursement")));
    const mColl = mTrend.map(m => sumBy(pay.filter(r => ymOf(r.txn_date) === m), "payments_received_aed"));
    const mSupPay = mTrend.map(m => sumBy(pay.filter(r => ymOf(r.txn_date) === m && r.flow_type !== "SG&A & Payroll Disbursement"), "payments_made_aed"));

    const apBySup = groupSum(pay.filter(r => Number(r.outstanding_payable_aed) !== 0), r => r.party_id + " • " + r.subledger, "outstanding_payable_aed").filter(e => e[1] > 1);

    // Invoice-level open/unposted rows for drill-down (zero double-counting!)
    const openLedgerRows = [
      ...Object.values(arInvMap).filter(inv => inv.bal > 0.5).map(inv => {
        const d = daysBetween(agingAsOf, inv.due_date);
        return { side: "Receivable (AR)", party_id: inv.party_id, document_no: inv.document_no, due_basis: inv.due_date + " (Due Date)", days_aged: d, bucket: agingBucket(d), status: inv.status, balance_aed: inv.bal };
      }),
      ...Object.values(apInvMap).filter(inv => inv.bal > 1).map(inv => {
        const refDt = inv.has_due ? inv.due_date : inv.inv_date;
        const d = daysBetween(agingAsOf, refDt);
        return { side: "Payable (AP)", party_id: inv.party_id, document_no: inv.document_no, due_basis: inv.has_due ? (inv.due_date + " (Due Date)") : (inv.inv_date + " (Mill Inv — No Due Date)"), days_aged: d, bucket: agingBucket(d), status: inv.status, balance_aed: inv.bal };
      }),
    ].sort((a, b) => b.balance_aed - a.balance_aed);

    root.innerHTML = `
      <div class="section-hdr">
        <div>
          <h2>Accounts Receivable &amp; Payable Aging Analysis</h2>
          <div class="sub">2025 Domestic AR/AP sub-ledgers carry exact contractual due dates; Open Jun-2026 Import Contracts carry no due date and are aged separately by mill invoice date.</div>
        </div>
        <div>
          <span style="font-size:11px;font-weight:700;color:#475569;margin-right:6px;">AGING AS-OF DATE:</span>
          <div class="toggle-group" id="agingToggle">
            <button class="toggle-btn ${agingAsOf==="2026-09-15"?"active":""}" data-asof="2026-09-15">2026-09-15 (Dataset Cutoff)</button>
            <button class="toggle-btn ${agingAsOf==="2026-03-31"?"active":""}" data-asof="2026-03-31">2026-03-31 (Q1-26 Close)</button>
            <button class="toggle-btn ${agingAsOf==="2025-12-31"?"active":""}" data-asof="2025-12-31">2025-12-31 (YE-25)</button>
          </div>
        </div>
      </div>
      <div class="alert-banner alert-info">
        <div><strong>Sub-Ledger Coverage Note:</strong> AR &amp; AP sheets in the source workbook track <strong>2025 domestic invoices only</strong> (plus 2025–2026 overseas mill contracts). 2026 domestic sales (${fmtShort(sumBy(DATA.sales.filter(r => yrOf(r.txn_date)==="2026" && r.sales_channel==="UAE Domestic"), "net_revenue_aed"))}), KSA exports (${fmtShort(sumBy(DATA.sales.filter(r => r.sales_channel==="KSA Export"), "net_revenue_aed"))}), and 2026 local purchases have no AR/AP ledger in the workbook. On <code>2026-09</code> cutoff, all unpaid 2025 invoices are <code>&gt;90</code> days past due; switch to <strong>Q1-26 Close</strong> above to inspect the full 4-bucket maturity profile.</div>
      </div>
      <div class="kpi-grid">
        <div class="kpi amber"><div class="lbl">Total Unposted 2025 AR</div><div class="val">${fmtShort(outAR)}</div><div class="note">Backlog ${fmtShort(arBacklogTot)} + PDC ${fmtShort(arPdcTot)} + True Open ${fmtShort(arTrueOpenTot)}</div></div>
        <div class="kpi crimson"><div class="lbl">Overdue True Open AR (${agingAsOf})</div><div class="val">${fmtShort(arOverdueTrueOpen)}</div><div class="note">Excludes PARTY_014 (netted to AED 0) &amp; STATUS=1 backlog</div></div>
        <div class="kpi indigo"><div class="lbl">Total Outstanding Payables</div><div class="val">${fmtShort(outAP)}</div><div class="note">2025 Local AP ${fmtShort(apDomOpenTot)} + Open Mill ${fmtShort(apImpOpenTot)}</div></div>
        <div class="kpi crimson"><div class="lbl">Overdue 2025 Local AP (${agingAsOf})</div><div class="val">${fmtShort(apDomOverdue)}</div><div class="note">Contractual due-date basis (97.3% with PARTY_001)</div></div>
        <div class="kpi teal"><div class="lbl">Net AR vs. AP Position</div><div class="val">${fmtShort(outAR - outAP)}</div><div class="note">Payables exceed tracked 2025 AR by ${fmtShort(outAP - outAR)}</div></div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>2025 Receivables Aging Buckets <span>As of ${agingAsOf} (Contractual Due Date)</span></h3>
          <div class="p-desc">Includes unposted 2025 AR across 6 net-open customers (excludes PARTY_014 netted to AED 0).</div>
          ${renderHBarList(bucketOrder.map(b => [b, arBuckets[b]]), COLORS.warn, 5, fmtShort, outAR)}
        </div>
        <div class="panel">
          <h3>Payables Aging Buckets <span>2025 Local AP (Due Date) vs. Open Imports (Inv Date)</span></h3>
          <div class="p-desc">2025 Domestic AP uses exact <code>due_date</code>; Open Import Contracts have no due date and are listed separately below.</div>
          ${renderHBarList(bucketOrder.map(b => ["2025 Local AP: " + b, apDomBuckets[b]]).filter(e => e[1] > 0).concat(
            bucketOrder.map(b => ["Open Mill (Inv-Date Age): " + b, apImpBuckets[b]]).filter(e => e[1] > 0)
          ), COLORS.alert, 8, fmtShort, outAP)}
        </div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Outstanding 2025 AR by Customer &amp; Payment Status</h3>
          <div class="tbl-wrap"><table class="tbl">
            <thead><tr><th>Customer</th><th class="num">STATUS=1 Backlog</th><th class="num">PDC in Hand</th><th class="num">True Open</th><th class="num">Total Unposted</th></tr></thead>
            <tbody>${arCustList.map(c => `<tr>
              <td><strong>${c.party_id}</strong></td>
              <td class="num">${fmtAED(c.backlog)}</td>
              <td class="num">${fmtAED(c.pdc)}</td>
              <td class="num" style="color:${c.trueOpen>0?"#DC2626":"#475569"};font-weight:${c.trueOpen>0?"700":"400"};">${fmtAED(c.trueOpen)}</td>
              <td class="num"><strong>${fmtAED(c.unposted)}</strong></td>
            </tr>`).join("")}</tbody>
          </table></div>
        </div>
        <div class="panel">
          <h3>Outstanding Payables by Supplier &amp; Sub-Ledger</h3>
          ${renderHBarList(apBySup, COLORS.alert, 8, fmtShort, outAP)}
        </div>
      </div>
      <div class="panel">
        <h3>Monthly Customer Collection vs. Supplier Payment Trends (AED)</h3>
        <div class="p-desc">Tracks recorded 2025 AR receipts against recorded 2025 AP &amp; Overseas Mill USD wire disbursements over time.</div>
        ${renderGroupedMonthlySvg(mTrend, [
          {label: "Monthly Customer Collections (2025 AR Posted)", color: COLORS.inflow, values: mColl},
          {label: "Monthly Supplier Payments (2025 AP + Import USD Wires)", color: COLORS.purchase, values: mSupPay},
        ])}
      </div>
      ${renderOptionBPrivacyNote("Open Receivables & Payables Invoice Register")}`;

  // =========================================================================
  // PAGE 9: CUSTOMER & SUPPLIER CONCENTRATION ANALYSIS (NEW — Section 4)
  // =========================================================================
  } else if (activePage === 9) {
    const custEntries = groupSum(sales, r => r.party_id, "net_revenue_aed").filter(e => e[1] > 0);
    const supEntries  = groupSum(proc, r => r.party_id, "net_purchases_aed").filter(e => e[1] > 0);
    const top5CustVal = custEntries.slice(0, 5).reduce((s, e) => s + e[1], 0);
    const top5SupVal  = supEntries.slice(0, 5).reduce((s, e) => s + e[1], 0);
    const top5CustPct = totSales > 0 ? (100 * top5CustVal / totSales) : 0;
    const top5SupPct  = totProc > 0 ? (100 * top5SupVal / totProc) : 0;
    const cGini = calcGini(custEntries.map(e => e[1])), cHHI = calcHHI(custEntries.map(e => e[1]));
    const sGini = calcGini(supEntries.map(e => e[1])),  sHHI = calcHHI(supEntries.map(e => e[1]));

    // Monthly customer sales trends for Top 5 customers
    const top5Ids = custEntries.slice(0, 5).map(e => e[0]);
    const mCust = monthsOf(sales);
    const lineCols = [COLORS.sales, COLORS.export, COLORS.purchase, COLORS.warn, COLORS.alert];
    const custLines = top5Ids.map((pid, i) => ({
      label: pid + " (" + (partyMap[pid]?.uae_emirate || partyMap[pid]?.country || "") + ")",
      color: lineCols[i % lineCols.length],
      values: mCust.map(m => sumBy(sales.filter(r => r.party_id === pid && ymOf(r.txn_date) === m), "net_revenue_aed")),
    }));

    // Declining & Dormant Customers (2026 vs 2025 across filtered sales or full sales if single year selected)
    const histSource = f.yr === "ALL" ? sales : DATA.sales.filter(r => (f.prod==="ALL"||r.product_category===f.prod) && (f.party==="ALL"||r.party_id===f.party));
    const byCustYr = {};
    histSource.forEach(r => {
      const pid = r.party_id, yr = yrOf(r.txn_date);
      if (!byCustYr[pid]) byCustYr[pid] = { party_id: pid, y25: 0, y26: 0 };
      if (yr === "2025") byCustYr[pid].y25 += Number(r.net_revenue_aed) || 0;
      if (yr === "2026") byCustYr[pid].y26 += Number(r.net_revenue_aed) || 0;
    });
    const declining = Object.values(byCustYr)
      .filter(c => c.y25 > 0 && c.y26 < c.y25)
      .map(c => ({
        ...c,
        delta: c.y26 - c.y25,
        pct: ((c.y26 - c.y25) / c.y25) * 100,
        cohort: c.y26 > 0 ? "Active Repeat Buyer (Declining)" : "Dormant in 2026 (AED 0 YTD)",
      }))
      .sort((a, b) => a.delta - b.delta);

    const warnBanner = (top5CustPct >= 50 || top5SupPct >= 60) ? `
      <div class="alert-banner alert-danger">
        <div><strong>Concentration Risk Warning Triggered:</strong> Top 5 Customers account for <strong>${fmtShare(top5CustPct)}</strong> of net sales (threshold &ge; 50%), and Top 5 Suppliers control <strong>${fmtShare(top5SupPct)}</strong> of steel procurement (threshold &ge; 60%). Losing a single Tier-A account (<code>${custEntries[0]?.[0] || "N/A"}</code> or <code>${supEntries[0]?.[0] || "N/A"}</code>) would materially disrupt revenue or supply continuity.</div>
      </div>` : "";

    root.innerHTML = `
      ${warnBanner}
      <div class="kpi-grid">
        <div class="kpi ${top5CustPct>=50?"crimson":"sales"}"><div class="lbl">Top 5 Customer Concentration</div><div class="val">${fmtShare(top5CustPct)}</div><div class="note">${fmtShort(top5CustVal)} of ${fmtShort(totSales)} (${custEntries.length} active)</div></div>
        <div class="kpi ${top5SupPct>=60?"crimson":"indigo"}"><div class="lbl">Top 5 Supplier Concentration</div><div class="val">${fmtShare(top5SupPct)}</div><div class="note">${fmtShort(top5SupVal)} of ${fmtShort(totProc)} (${supEntries.length} active)</div></div>
        <div class="kpi"><div class="lbl">Customer Gini / HHI</div><div class="val">${cGini.toFixed(2)} / ${cHHI.toFixed(0)}</div><div class="note">Top 12 = 79.2% Pareto core unfiltered</div></div>
        <div class="kpi indigo"><div class="lbl">Supplier Gini / HHI</div><div class="val">${sGini.toFixed(2)} / ${sHHI.toFixed(0)}</div><div class="note">Heavy reliance on 3 Chinese mills + 2 Dubai traders</div></div>
        <div class="kpi emerald"><div class="lbl">Bilateral Contra-Netting Pool</div><div class="val">${fmtShort(sumBy(DATA.bilateral, "offsettable_contra_volume_aed"))}</div><div class="note">54.4% float reduction across 8 Dual-Role Traders</div></div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Top 10 Customers by Sales &amp; % Contribution</h3>
          ${renderHBarList(custEntries, COLORS.sales, 10, fmtShort, totSales)}
        </div>
        <div class="panel">
          <h3>Top 10 Suppliers by Purchase Value &amp; % Contribution</h3>
          ${renderHBarList(supEntries, COLORS.purchase, 10, fmtShort, totProc)}
        </div>
      </div>
      <div class="panel">
        <h3>Monthly Customer Sales Trends (Top 5 Accounts)</h3>
        <div class="p-desc">Visualizes ordering cadence and sudden stops (e.g., Riyadh buyer <code>PARTY_064</code> stopping after Jan 2026 while Dubai buyer <code>PARTY_006</code> surges in Mar &amp; May 2026).</div>
        ${renderMultiLineSvg(mCust, custLines)}
      </div>
      <div class="panel">
        <h3>Customers with Declining or Dormant Sales (2026 YTD vs. 2025) <span>${declining.length} Accounts Below 2025 Revenue</span></h3>
        <div class="p-desc">Separates genuine multi-year repeat buyers with declining spend from 2025 accounts with zero recorded 2026 orders (such as KSA export customers).</div>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Customer ID</th><th>Region</th><th>Cohort Classification</th><th class="num">2025 Sales</th><th class="num">2026 YTD Sales</th><th class="num">AED Change</th><th class="num">% Change</th></tr></thead>
          <tbody>${declining.slice(0, 12).map(c => {
            const p = partyMap[c.party_id] || {};
            return `<tr>
              <td><strong>${c.party_id}</strong></td><td>${escHtml(p.uae_emirate || p.country || "")}</td>
              <td><span class="pill ${c.y26>0?"pill-warn":"pill-bad"}">${c.cohort}</span></td>
              <td class="num">${fmtAED(c.y25)}</td><td class="num">${fmtAED(c.y26)}</td>
              <td class="num" style="color:#DC2626;font-weight:600;">${fmtAED(c.delta)}</td>
              <td class="num">${fmtPct(c.pct)}</td>
            </tr>`;
          }).join("")}</tbody>
        </table></div>
      </div>`;

  // =========================================================================
  // PAGE 10: CASH FLOW ANALYSIS — RECORDED MOVEMENTS ONLY (NEW — Section 6)
  // =========================================================================
  } else if (activePage === 10) {
    const recInflows = sumBy(pay, "payments_received_aed");
    const recSupOut  = sumBy(pay.filter(r => ["Supplier Payable (2025 Domestic AP)", "Supplier Payment (Overseas Mill USD Wire)"].includes(r.flow_type)), "payments_made_aed");
    const recExpOut  = sumBy(pay.filter(r => r.flow_type === "SG&A & Payroll Disbursement"), "payments_made_aed");
    const netRecCash = recInflows - recSupOut - recExpOut;

    const mCash = monthsOf(pay.filter(r => r.payments_received_aed > 0 || r.payments_made_aed > 0));
    const mIn  = mCash.map(m => sumBy(pay.filter(r => ymOf(r.txn_date) === m), "payments_received_aed"));
    const mOut = mCash.map(m => sumBy(pay.filter(r => ymOf(r.txn_date) === m), "payments_made_aed"));
    const mNetCum = [];
    let run = 0;
    mCash.forEach((_, i) => { run += (mIn[i] - mOut[i]); mNetCum.push(run); });

    const cashRows = pay.filter(r => Number(r.payments_received_aed) > 0 || Number(r.payments_made_aed) > 0)
      .map(r => ({
        txn_date: r.txn_date,
        direction: Number(r.payments_received_aed) > 0 ? "INFLOW" : "OUTFLOW",
        subledger: r.subledger,
        party_id: r.party_id,
        payment_method: r.payment_method,
        amount_aed: Number(r.payments_received_aed) > 0 ? Number(r.payments_received_aed) : -Number(r.payments_made_aed),
      })).sort((a, b) => (b.txn_date || "").localeCompare(a.txn_date || ""));

    root.innerHTML = `
      <div class="alert-banner alert-warn">
        <div><strong>Accounting Boundary — Recorded Payment Movements Only (NOT a Complete Cash Flow Statement):</strong> The figures below summarize strictly verified cash inflows and outflows recorded inside the workbook's payment tabs (uniformly scaled under Option B). Because <strong>2026 Domestic &amp; KSA Export customer cash receipts (${fmtShort(sumBy(DATA.sales.filter(r => yrOf(r.txn_date)==="2026" || r.sales_channel==="KSA Export"), "net_revenue_aed"))} scaled sales)</strong>, 2026 local supplier AP payments, opening bank cash balances, owner equity/loans, and unrecorded overheads are missing from the source workbook, <strong>Net Recorded Cash Movement (${fmtShort(netRecCash)}) does NOT represent bank cash balance or operating cash loss</strong>.</div>
      </div>
      <div class="kpi-grid">
        <div class="kpi emerald"><div class="lbl">Recorded Customer Inflows</div><div class="val">${fmtShort(recInflows)}</div><div class="note">2025 AR posted cash receipts only</div></div>
        <div class="kpi indigo"><div class="lbl">Recorded Supplier Outflows</div><div class="val">${fmtShort(recSupOut)}</div><div class="note">2025 AP (${fmtShort(sumBy(pay.filter(r => r.flow_type==="Supplier Payable (2025 Domestic AP)"), "payments_made_aed"))}) + Import USD Wires (${fmtShort(sumBy(pay.filter(r => r.flow_type==="Supplier Payment (Overseas Mill USD Wire)"), "payments_made_aed"))})</div></div>
        <div class="kpi teal"><div class="lbl">Other Recorded Cash Expenses</div><div class="val">${fmtShort(recExpOut)}</div><div class="note">Paid SG&amp;A, Aggregated Payroll &amp; Commissions</div></div>
        <div class="kpi crimson"><div class="lbl">Net Recorded Cash Movement</div><div class="val">${fmtShort(netRecCash)}</div><div class="note">Partial sub-ledger view (excludes 2026 inflows)</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Recorded Cash Inflows vs. Outflows (AED)</h3>
          <div class="p-desc">Highlights large USD mill wire outflow clusters (Aug–Oct 2025, Jan 2026, Jun 2026) against recorded 2025 AR receipts.</div>
          ${renderGroupedMonthlySvg(mCash, [
            {label: "Recorded Customer Payment Inflows (2025 AR)", color: COLORS.inflow, values: mIn},
            {label: "Recorded Supplier & SG&A Payment Outflows", color: COLORS.alert, values: mOut},
          ])}
        </div>
        <div class="panel">
          <h3>Recorded Cash Outflows by Payment Channel &amp; Method</h3>
          ${renderHBarList(groupSum(pay.filter(r => r.payments_made_aed > 0), r => r.payment_method, "payments_made_aed"), COLORS.purchase, 8, fmtShort, recSupOut + recExpOut)}
        </div>
      </div>
      ${(() => {
        const simArMap = computeCustomerArSummary(pay, DATA.meta.cutoffDate);
        const simBacklog = Object.values(simArMap).reduce((s, c) => s + c.backlog, 0);
        const simPdc = Object.values(simArMap).reduce((s, c) => s + c.pdc, 0);
        const simTrueOpen = Object.values(simArMap).reduce((s, c) => s + c.trueOpen, 0);
        const simContra = sumBy(DATA.bilateral, "offsettable_contra_volume_aed");
        const simDnGross = sumBy(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "gross_revenue_aed");
        const simDnVat = sumBy(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "vat_aed");
        return `<div class="sim-panel" id="wcSimulator" data-backlog="${simBacklog}" data-pdc="${simPdc}" data-open="${simTrueOpen}" data-contra="${simContra}" data-dngross="${simDnGross}" data-dnvat="${simDnVat}" data-outar="${outAR}">
          <h3>Interactive Working Capital &amp; Cash-Impact Simulator <span class="pill pill-info">Illustrative Scenario Tool &bull; Driven by Real Filtered Figures</span></h3>
          <div class="p-desc">Drag the sliders below to simulate the immediate balance-sheet &amp; liquidity impact of four concrete management actions (not a financial forecast).</div>
          <div class="sim-grid">
            <div class="sim-ctrl">
              <div class="sim-ctrl-top">1. Post STATUS=1 AR Backlog <span id="simValBacklog">100%</span></div>
              <input type="range" id="simSlBacklog" min="0" max="100" step="10" value="100">
              <div class="sim-sub">Pool: ${fmtShort(simBacklog)} marked paid without posted cash</div>
            </div>
            <div class="sim-ctrl">
              <div class="sim-ctrl-top">2. Collect True Open 2025 AR &amp; PDCs <span id="simValCollect">75%</span></div>
              <input type="range" id="simSlCollect" min="0" max="100" step="5" value="75">
              <div class="sim-sub">Pool: ${fmtShort(simTrueOpen)} open + ${fmtShort(simPdc)} PDCs</div>
            </div>
            <div class="sim-ctrl">
              <div class="sim-ctrl-top">3. Execute Bilateral Contra-Netting <span id="simValContra">60%</span></div>
              <input type="range" id="simSlContra" min="0" max="100" step="5" value="60">
              <div class="sim-sub">Max offsettable across 8 dual-role traders: ${fmtShort(simContra)}</div>
            </div>
            <div class="sim-ctrl">
              <div class="sim-ctrl-top">4. Convert Aug–Sep Uninvoiced DNs <span id="simValDn">100%</span></div>
              <input type="range" id="simSlDn" min="0" max="100" step="10" value="100">
              <div class="sim-sub">Unbilled gross DNs: ${fmtShort(simDnGross)} (5% VAT ${fmtShort(simDnVat)})</div>
            </div>
          </div>
          <div class="sim-kpis">
            <div class="sim-kpi"><div class="sk-lbl">Simulated Cash Inflow (2025 AR)</div><div class="sk-val" id="simOutCash">—</div><div class="sk-sub">From true open AR + PDC clearance</div></div>
            <div class="sim-kpi sales"><div class="sk-lbl">Residual Unposted 2025 AR</div><div class="sk-val" id="simOutRemAr">—</div><div class="sk-sub" id="simOutArDrop">vs. ${fmtShort(outAR)} current unposted</div></div>
            <div class="sim-kpi indigo"><div class="sk-lbl">Cheque Float Eliminated</div><div class="sk-val" id="simOutFloat">—</div><div class="sk-sub">Bilateral two-way settlement reduction</div></div>
            <div class="sim-kpi warn"><div class="sk-lbl">DN Billing Regularized (Incl. VAT)</div><div class="sk-val" id="simOutDn">—</div><div class="sk-sub" id="simOutVat">Output VAT formalized</div></div>
          </div>
        </div>`;
      })()}
      ${renderOptionBPrivacyNote("Recorded Cash Movement Transaction Register")}`;

  // =========================================================================
  // PAGE 11: BUSINESS INSIGHTS & ACTIONABLE RECOMMENDATIONS (5-Part Framework)
  // =========================================================================
  } else if (activePage === 11) {
    const custTop = groupSum(sales, r => r.party_id, "net_revenue_aed").filter(e => e[1] > 0);
    const supTop  = groupSum(proc, r => r.party_id, "net_purchases_aed").filter(e => e[1] > 0);
    const top5CustSum = custTop.slice(0, 5).reduce((s, e) => s + e[1], 0);
    const top5SupSum  = supTop.slice(0, 5).reduce((s, e) => s + e[1], 0);
    const top5CustPct = totSales > 0 ? (100 * top5CustSum / totSales) : 0;
    const top5SupPct  = totProc > 0 ? (100 * top5SupSum / totProc) : 0;
    const dnDocsCnt = new Set(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)").map(r => r.document_no)).size;
    const dnVat = sumBy(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "vat_aed");
    const arByCust = computeCustomerArSummary(pay, DATA.meta.cutoffDate);
    const arBacklog = Object.values(arByCust).reduce((s, c) => s + c.backlog, 0);
    const arPdc     = Object.values(arByCust).reduce((s, c) => s + c.pdc, 0);
    const arTrueOpen = Object.values(arByCust).reduce((s, c) => s + c.trueOpen, 0);
    const expTop = groupSum(exp.filter(r => r.verified_opex_aed > 0), r => r.expense_category, "verified_opex_aed");
    const topExpShare = totOpex > 0 && expTop[0] ? (100 * expTop[0][1] / totOpex) : 0;
    const top3ExpShare = totOpex > 0 ? (100 * expTop.slice(0, 3).reduce((s, e) => s + e[1], 0) / totOpex) : 0;
    const slitLots = DATA.matchedLots.filter(r => r.product_category === "Hot-Rolled (HR) Coil & Slit");
    const slitSpreadPct = sumBy(slitLots, "sell_net_aed") > 0 ? 100 * sumBy(slitLots, "gross_spread_aed") / sumBy(slitLots, "sell_net_aed") : 0;
    const contraTot = sumBy(DATA.bilateral, "offsettable_contra_volume_aed");
    const contraGross = sumBy(DATA.bilateral, "gross_two_way_flow_aed");
    const sales2026Tot = sumBy(DATA.sales.filter(r => yrOf(r.txn_date) === "2026"), "net_revenue_aed");
    const expAllTot = sumBy(DATA.sales.filter(r => r.sales_channel === "KSA Export"), "net_revenue_aed");
    const unrecCashSales = sumBy(DATA.sales.filter(r => yrOf(r.txn_date) === "2026" || r.sales_channel === "KSA Export"), "net_revenue_aed");
    const matchedTotMT = sumBy(DATA.matchedLots, "matched_mt");
    const matchedTotSpread = sumBy(DATA.matchedLots, "gross_spread_aed");
    const matchedTotSell = sumBy(DATA.matchedLots, "sell_net_aed");
    const matchedBlendPct = matchedTotSell > 0 ? (100 * matchedTotSpread / matchedTotSell) : 0;
    const slitMT = sumBy(slitLots, "matched_mt");
    const slitSpreadPerMT = slitMT > 0 ? (sumBy(slitLots, "gross_spread_aed") / slitMT) : 0;

    const insights = [
      {
        priority: "p1", badge: "Customer Concentration",
        title: "1. High Dependence on Top Customers",
        finding: `Revenue is heavily concentrated in a small buyer group led by ${custTop.slice(0, 3).map(e => e[0]).join(", ") || "top accounts"}, with the top 5 buyers driving over half of filtered net sales.`,
        evidence: `Top 5 Customers = ${fmtShare(top5CustPct)} (${fmtAED(top5CustSum)} of ${fmtAED(totSales)}); #1 buyer ${custTop[0]?.[0] || "N/A"} = ${fmtAED(custTop[0]?.[1] || 0)} (${totSales > 0 && custTop[0] ? fmtShare(100 * custTop[0][1] / totSales) : "0.0%"}).`,
        impact: "Indicates potential revenue volatility and bargaining-power risk if a major buyer reduces orders, changes terms, or switches suppliers.",
        action: "Consider monitoring Tier-A account retention monthly, setting formal per-customer credit limits, and evaluating customer diversification into mid-tier UAE fabricators.",
        limitation: "Customer-level gross margin is unavailable after Jan 2026 because 77.5% of local sales omit product/MT granularity; revenue share alone does not confirm profit share.",
      },
      {
        priority: "p1", badge: "Supplier Concentration",
        title: "2. High Dependence on Major Steel Suppliers & Mills",
        finding: `Steel procurement relies heavily on a concentrated set of overseas mills and Dubai stockists (${supTop.slice(0, 3).map(e => e[0]).join(", ") || "top suppliers"}).`,
        evidence: `Top 5 Suppliers = ${fmtShare(top5SupPct)} (${fmtAED(top5SupSum)} of ${fmtAED(totProc)}); #1 supplier ${supTop[0]?.[0] || "N/A"} = ${fmtAED(supTop[0]?.[1] || 0)} (${totProc > 0 && supTop[0] ? fmtShare(100 * supTop[0][1] / totProc) : "0.0%"}).`,
        impact: "Indicates potential procurement disruption, lead-time bottleneck, or pricing exposure if a primary Chinese mill or Dubai stockist tightens supply or credit.",
        action: "Consider maintaining pre-qualified backup mills per core steel grade, benchmarking alternative sourcing quotes, and reviewing supplier credit-note return outliers (such as PARTY_003).",
        limitation: "Mill lead times, contract payment terms, and landed-cost comparisons (freight + duty per lot) are not fully recorded across all suppliers.",
      },
      {
        priority: "p0", badge: "Receivables",
        title: "3. Outstanding 2025 Receivables & Unposted Collection Backlog",
        finding: "Over half of the apparent unpaid 2025 AR balance is flagged STATUS=1 without cash amounts typed into the sheet, while true open balances cluster in two accounts (PARTY_008 & PARTY_029).",
        evidence: `Unposted 2025 AR = ${fmtAED(outAR)}: ${fmtAED(arBacklog)} STATUS=1 Posting Backlog + ${fmtAED(arPdc)} PDCs in Hand + ${fmtAED(arTrueOpen)} True Open Overdue (PARTY_014 netted to AED 0 across SAL_INV_004–006).`,
        impact: "Indicates potential cash collection pressure on true open invoices and ledger distortion that could overstate bad-debt exposure until STATUS=1 receipts are posted.",
        action: "Investigate and post the STATUS=1 bank receipts immediately, prioritize overdue collection monitoring on PARTY_008 & PARTY_029, and extend AR aging tracking to 2026 invoices.",
        limitation: `The source AR sub-ledger covers 2025 domestic invoices only; collection status for ${fmtShort(sales2026Tot)} in 2026 sales and ${fmtShort(expAllTot)} in KSA exports is not recorded.`,
      },
      {
        priority: "p1", badge: "Inventory & POs",
        title: "4. Physical Stock Snapshot vs. Open Purchase Order Exposure",
        finding: `Received imported stock tagged IN STOCK JAN-26 (${physInvLots} lots) and unreceived open mill purchase orders (${openPoCount} contracts) represent two distinct working-capital stages.`,
        evidence: `Physical Inventory Snapshot (Jan-26) = ${fmtAED(physInvVal)} (${fmtMT(physInvMT)}, ${physInvLots} lots) | Open Purchase Orders (Not Received) = ${fmtAED(openPoVal)} (${fmtMT(openPoMT)}, ${openPoCount} orders) | Open Mill Payables = ${fmtAED(impApOpen)}.`,
        impact: "Indicates potential working-capital lock-up across aging received cargo and upcoming USD settlement obligations on ordered material, requiring separate operational controls.",
        action: "Investigate actual physical yard balances via a coil-by-coil count to refresh the Jan-26 snapshot, monitor stock holding age, and align open PO delivery/wire schedules with expected sales inflows.",
        limitation: "IN STOCK JAN-26 is a static source-data snapshot without post-Jan local drawdowns, and domestic yard stock quantities are absent; Open POs are not available physical inventory.",
      },
      {
        priority: "p2", badge: "Expenses",
        title: "5. Operating Expense Drivers & Recording Timing Patterns",
        finding: `Tracked operating costs are led by ${expTop[0]?.[0] || "Payroll & Salaries"}, ${expTop[1]?.[0] || "Sales Commissions"}, and ${expTop[2]?.[0] || "Domestic & Port Freight"}, after removing misclassified customs cargo base & vehicle CapEx.`,
        evidence: `Verified OpEx = ${fmtAED(totOpex)} (${totSales > 0 ? (100 * totOpex / totSales).toFixed(2) : "0.00"}% of Net Sales); Top Category = ${expTop[0]?.[0] || "N/A"} (${fmtAED(expTop[0]?.[1] || 0)}, ${fmtShare(topExpShare)}); Top 3 Categories = ${fmtShare(top3ExpShare)}.`,
        impact: "Lump-sum cash-basis posting creates visible monthly spikes (e.g., Feb payroll & Apr commissions), which can distort month-over-month cost reviews if treated as recurring run-rate increases.",
        action: "Consider reviewing unusually high monthly expense entries (commissions, freight, clearing), separating accrual periods from payment dates, and maintaining strict GL separation from CapEx/pass-through customs base.",
        limitation: "Warehouse/office rent, equipment depreciation, and certain bank/FX charges are not fully captured in the workbook; payroll is aggregated under PAYROLL_POOL.",
      },
      {
        priority: "p0", badge: "Billing Controls",
        title: "6. Uninvoiced Delivery Notes & Sequence Reuse Risk",
        finding: `Formal UAE Tax Invoice entries stopped after 2026-07; ${dnDocsCnt} Aug–Sep 2026 dispatches sit as uninvoiced Delivery Notes, and ID SAL_DN_034 appears on two separate shipments.`,
        evidence: `Uninvoiced Delivery Notes = ${fmtAED(domDnSales)} net + ${fmtAED(dnVat)} unbilled 5% Output VAT (${fmtAED(domDnSales + dnVat)} gross across ${dnDocsCnt} DNs).`,
        impact: "Indicates potential UAE VAT cutoff compliance risk, delayed customer payment cycles, and billing omission risk on reused document numbers.",
        action: "Investigate billing queue bottlenecks to convert pending Delivery Notes into Tax Invoices, consider a 7-day DN-to-Invoice SLA, and enforce unique document sequence locks.",
        limitation: "Formal Tax Invoices may have been issued in an external accounting system after the 2026-09 workbook cutoff; reconciliation against the live VAT return is required.",
      },
      {
        priority: "p1", badge: "Working Capital",
        title: "7. Bilateral Dual-Role Trading & Contra-Netting Opportunity",
        finding: "Eight UAE steel stockists appear simultaneously as both customers and suppliers (led by PARTY_006 and PARTY_001), generating substantial two-way settlement flows.",
        evidence: `Offsettable Bilateral Contra Volume = ${fmtAED(contraTot)} (${contraGross>0?(100*contraTot/contraGross).toFixed(2):"54.36"}% of ${fmtShort(contraGross)} gross two-way trading flow across 8 dual-role partners).`,
        impact: "Exchanging separate gross cheques with the same trading partners indicates avoidable bank liquidity tie-up and cheque-clearance risk.",
        action: "Consider evaluating VAT-compliant monthly bilateral contra-settlement agreements with top dual-role accounts to settle net residual balances.",
        limitation: "Contra-netting feasibility requires mutual counterparty consent, legal/VAT tax-invoice compliance review, and alignment of invoice maturity dates.",
      },
      {
        priority: "p2", badge: "Margin & Trade Mix",
        title: "8. Coil Slitting Spreads & Post-Jan KSA Export Halt",
        finding: "Across 32 matched physical lots, slitted HR Coil generated notably wider gross trading spreads than commodity sheet/GI turns, while KSA exports dropped to AED 0 after Jan 2026.",
        evidence: `Matched HR Coil & Slit gross spread = +${slitSpreadPct.toFixed(2)}% (+AED ${slitSpreadPerMT.toFixed(0)}/MT scaled) vs. HR Sheet +1.42% & GI +3.67% (SAL_INV_005 at 0.00%); KSA Exports = AED 0 from 2026-02 to 2026-09.`,
        impact: "Suggests processed coil slitting may deliver stronger unit economics per dirham of credit float than plain commodity resales; the export stop requires commercial review.",
        action: "Consider analyzing netback profitability across slitted coil vs. commodity resales and investigating whether the KSA export halt was strategic or driven by demand/logistics friction.",
        limitation: `Matched-lot spreads cover 32 matched lots (${fmtMT(matchedTotMT)} scaled) only and exclude unrecorded overheads; workbook does not document the business reason for halting exports.`,
      },
    ];

    root.innerHTML = `
      <div class="section-hdr">
        <div>
          <h2>Business Insights &amp; Actionable Management Recommendations</h2>
          <div class="sub">Structured 5-part analytical findings (Finding &bull; Evidence &bull; Business Impact &bull; Suggested Action &bull; Data Limitation) computed dynamically from verified data.</div>
        </div>
      </div>
      <div class="insight-grid">
        ${insights.map(ins => `
          <article class="insight-card ${ins.priority}">
            <h4><span>${escHtml(ins.title)}</span><span class="pill ${ins.priority==="p0"?"pill-bad":(ins.priority==="p1"?"pill-warn":"pill-info")}">${escHtml(ins.badge)}</span></h4>
            <div class="insight-row"><strong>Finding:</strong> ${escHtml(ins.finding)}</div>
            <div class="insight-fig"><strong>Evidence:</strong> ${escHtml(ins.evidence)}</div>
            <div class="insight-row"><strong>Business Impact:</strong> ${escHtml(ins.impact)}</div>
            <div class="insight-row"><strong>Suggested Action:</strong> ${escHtml(ins.action)}</div>
            <div class="insight-lim"><strong>Data Limitation:</strong> ${escHtml(ins.limitation)}</div>
          </article>`).join("")}
      </div>
      <div class="panel">
        <h3>Unavailable KPIs, Analytical Caveats &amp; Privacy Transparency Matrix</h3>
        <div class="p-desc">Metrics below are intentionally NOT fabricated because required accounting fields are absent from the source workbook. Direct identifiers have been removed and screened via automated pattern checks, though automated checks cannot guarantee complete immunity against indirect re-identification.</div>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Unavailable KPI / Metric</th><th>Missing Data Fields Required</th><th>Honest Alternative Provided in Dashboard</th></tr></thead>
          <tbody>
            <tr><td><strong>Company-Wide Gross Profit &amp; Net Profit</strong></td><td>Opening/closing physical inventory count, full COGS by lot, warehouse/office rent, depreciation, bank/FX fees, tax provision</td><td>Matched back-to-back physical trading spread (<code>+${matchedBlendPct.toFixed(2)}%</code> across 32 lots; <code>+${slitSpreadPct.toFixed(2)}%</code> on slitted HR Coil); Sales &minus; Purchases is never shown as profit</td></tr>
            <tr><td><strong>Total Live Physical Inventory (Sep 2026)</strong></td><td>Perpetual domestic stock ledger, Sep-2026 physical yard count, and item/MT weights on Feb–Sep 2026 local sales (77.5% summary-only)</td><td>Strictly separated <strong>Physical Inventory Snapshot</strong> (<code>IN STOCK JAN-26</code>: ${fmtShort(physInvVal)} / ${fmtMT(physInvMT)}, ${physInvLots} lots) vs. <strong>Open Purchase Orders</strong> (${fmtShort(openPoVal)} / ${fmtMT(openPoMT)}, ${openPoCount} orders)</td></tr>
            <tr><td><strong>2026 Receivables &amp; Payables Aging</strong></td><td>2026 domestic AR ledger, KSA export AR ledger, 2026 local AP ledger, and contractual due dates on open mill contracts</td><td>Due-date aging for available 2025 domestic AR/AP (with As-Of Date toggle) + separate mill-invoice-month aging for open Jun-2026 contracts</td></tr>
            <tr><td><strong>Complete Accounting Cash Flow Statement</strong></td><td>2026 customer cash collections (on ${fmtShort(unrecCashSales)} scaled sales), 2026 local supplier cash disbursements, opening bank balance, equity/debt</td><td>Recorded Payment Movements analysis (Page 10) clearly distinguished from a complete accounting cash flow statement</td></tr>
            <tr><td><strong>Individual Employee Salary Breakdown</strong></td><td>Direct personal identifiers removed under Option B governance</td><td>Company-wide aggregated <code>PAYROLL_POOL</code> trend (${fmtAED(payrollOpex)} scaled); automated pattern checks completed (cannot guarantee complete protection against re-identification)</td></tr>
          </tbody>
        </table></div>
      </div>`;
  }

  // Bind dynamic Page 2 tax toggle & Page 8 aging toggle
  const taxTog = document.getElementById("salesTaxToggle");
  if (taxTog) {
    taxTog.querySelectorAll("button").forEach(btn => {
      btn.addEventListener("click", () => { salesTaxMode = btn.dataset.taxmode; render(); });
    });
  }
  const agTog = document.getElementById("agingToggle");
  if (agTog) {
    agTog.querySelectorAll("button").forEach(btn => {
      btn.addEventListener("click", () => { agingAsOf = btn.dataset.asof; render(); });
    });
  }

  // Smooth view transition, active filter chips, sortable/searchable tables & What-If simulator
  root.classList.remove("view-anim");
  void root.offsetWidth;
  root.classList.add("view-anim");
  renderActiveChips(f, sales.length, proc.length);
  enhanceTables(root);
  bindWcSimulator();
}

function renderActiveChips(f, salesCnt, procCnt) {
  const bar = document.getElementById("activeChips");
  if (!bar) return;
  const chips = [];
  if (f.yr !== "ALL") chips.push({ id: "slYear", label: "Year: " + f.yr });
  if (f.fromM !== "ALL") chips.push({ id: "slFrom", label: "From: " + f.fromM });
  if (f.toM !== "ALL") chips.push({ id: "slTo", label: "To: " + f.toM });
  if (f.prod !== "ALL") chips.push({ id: "slProd", label: "Category: " + f.prod });
  if (f.party !== "ALL") chips.push({ id: "slParty", label: "Counterparty: " + f.party });
  if (f.stream !== "ALL") chips.push({ id: "slStream", label: "Stream: " + f.stream });
  if (!chips.length) {
    bar.classList.remove("visible");
    bar.innerHTML = "";
    return;
  }
  bar.classList.add("visible");
  bar.innerHTML = `<strong style="color:var(--navy);">Active Filters (${salesCnt} sales &bull; ${procCnt} proc rows):</strong>` +
    chips.map(c => `<span class="f-chip">${escHtml(c.label)} <button type="button" data-clear-id="${c.id}" aria-label="Remove filter">&times;</button></span>`).join("") +
    `<button type="button" class="chip-clear" id="btnChipClearAll">Clear All</button>`;
  bar.querySelectorAll("[data-clear-id]").forEach(btn => {
    btn.addEventListener("click", () => {
      document.getElementById(btn.dataset.clearId).value = "ALL";
      syncPresetHighlight();
      render();
    });
  });
  const clrAll = document.getElementById("btnChipClearAll");
  if (clrAll) clrAll.addEventListener("click", () => document.getElementById("btnReset").click());
}

function parseSortableVal(text) {
  const cleaned = String(text || "").replace(/AED|USD|MT|,|%|\\$|\+/gi, "").replace(/\u2212/g, "-").trim();
  const m = cleaned.match(/^-?\d+(\.\d+)?$/);
  return m ? parseFloat(cleaned) : null;
}

function enhanceTables(container) {
  container.querySelectorAll("table.tbl").forEach((tbl, idx) => {
    if (tbl.dataset.enhanced === "1") return;
    tbl.dataset.enhanced = "1";
    const thead = tbl.querySelector("thead");
    const tbody = tbl.querySelector("tbody");
    if (!thead || !tbody) return;
    const ths = Array.from(thead.querySelectorAll("th"));
    const allRows = Array.from(tbody.querySelectorAll("tr"));
    if (allRows.length < 2) return;

    // Detect pinned summary/total row at bottom so sorting keeps totals pinned
    const isTotalRow = tr => /total|grand|blended/i.test((tr.cells[0] && tr.cells[0].textContent) || "");
    const pinnedBottom = allRows.filter(isTotalRow);
    const dataRows = allRows.filter(r => !isTotalRow(r));

    // Make columns clickable to sort
    ths.forEach((th, colIdx) => {
      th.classList.add("sortable");
      th.title = "Click to sort";
      th.addEventListener("click", () => {
        const asc = !th.classList.contains("sort-asc");
        ths.forEach(h => h.classList.remove("sort-asc", "sort-desc"));
        th.classList.add(asc ? "sort-asc" : "sort-desc");
        dataRows.sort((a, b) => {
          const ta = (a.cells[colIdx]?.textContent || "").trim();
          const tb = (b.cells[colIdx]?.textContent || "").trim();
          const na = parseSortableVal(ta), nb = parseSortableVal(tb);
          if (na !== null && nb !== null) return asc ? na - nb : nb - na;
          return asc ? ta.localeCompare(tb) : tb.localeCompare(ta);
        });
        dataRows.forEach(r => tbody.appendChild(r));
        pinnedBottom.forEach(r => tbody.appendChild(r));
      });
    });

    // Add live table search bar automatically for tables with 6+ rows (skip tables with custom search already)
    const panel = tbl.closest(".panel");
    const hasCustomSearch = panel && panel.querySelector("input[type='text'], input[type='search']");
    if (dataRows.length >= 6 && !hasCustomSearch && tbl.parentElement) {
      const bar = document.createElement("div");
      bar.className = "tbl-toolbar";
      bar.innerHTML = `<input type="search" class="tbl-filter-input" placeholder="Filter table rows..." aria-label="Filter table ${idx + 1}"><span class="tbl-count">${dataRows.length} rows</span>`;
      tbl.parentElement.insertBefore(bar, tbl);
      const inp = bar.querySelector("input");
      const cnt = bar.querySelector(".tbl-count");
      inp.addEventListener("input", () => {
        const q = inp.value.trim().toLowerCase();
        let shown = 0;
        dataRows.forEach(r => {
          const ok = !q || r.textContent.toLowerCase().includes(q);
          r.style.display = ok ? "" : "none";
          if (ok) shown++;
        });
        cnt.textContent = q ? `${shown} of ${dataRows.length} rows` : `${dataRows.length} rows`;
      });
    }
  });
}

function bindWcSimulator() {
  const sim = document.getElementById("wcSimulator");
  if (!sim) return;
  const backlog = Number(sim.dataset.backlog) || 0;
  const pdc = Number(sim.dataset.pdc) || 0;
  const openAr = Number(sim.dataset.open) || 0;
  const contra = Number(sim.dataset.contra) || 0;
  const dnGross = Number(sim.dataset.dngross) || 0;
  const dnVat = Number(sim.dataset.dnvat) || 0;
  const outArBase = Number(sim.dataset.outar) || 0;

  const update = () => {
    const pBack = Number(document.getElementById("simSlBacklog").value) / 100;
    const pColl = Number(document.getElementById("simSlCollect").value) / 100;
    const pCon  = Number(document.getElementById("simSlContra").value) / 100;
    const pDn   = Number(document.getElementById("simSlDn").value) / 100;

    document.getElementById("simValBacklog").textContent = Math.round(pBack * 100) + "%";
    document.getElementById("simValCollect").textContent = Math.round(pColl * 100) + "%";
    document.getElementById("simValContra").textContent = Math.round(pCon * 100) + "%";
    document.getElementById("simValDn").textContent = Math.round(pDn * 100) + "%";

    const cashIn = (openAr + pdc) * pColl;
    const postedClear = backlog * pBack;
    const remAr = Math.max(0, outArBase - postedClear - cashIn);
    const dropPct = outArBase > 0 ? (100 * (outArBase - remAr) / outArBase) : 0;
    const floatSaved = contra * pCon;
    const dnReg = dnGross * pDn;
    const vatReg = dnVat * pDn;

    document.getElementById("simOutCash").textContent = fmtShort(cashIn);
    document.getElementById("simOutRemAr").textContent = fmtShort(remAr);
    document.getElementById("simOutArDrop").textContent = `-${dropPct.toFixed(1)}% vs. ${fmtShort(outArBase)} unposted AR`;
    document.getElementById("simOutFloat").textContent = fmtShort(floatSaved);
    document.getElementById("simOutDn").textContent = fmtShort(dnReg);
    document.getElementById("simOutVat").textContent = `Includes ${fmtShort(vatReg)} formalized 5% VAT`;
  };
  ["simSlBacklog", "simSlCollect", "simSlContra", "simSlDn"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("input", update);
  });
  update();
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  const btn = document.getElementById("btnTheme");
  if (btn) btn.textContent = theme === "dark" ? "☀️ Light Mode" : "🌙 Dark Mode";
  try { localStorage.setItem("steel_dash_theme", theme); } catch (e) {}
}

function syncPresetHighlight() {
  const f = getFilters();
  let match = "";
  if (f.yr === "ALL" && f.fromM === "ALL" && f.toM === "ALL") match = "ALL";
  else if (f.yr === "2025" && f.fromM === "ALL" && f.toM === "ALL") match = "2025";
  else if (f.yr === "2026" && f.fromM === "ALL" && f.toM === "ALL") match = "2026";
  else if (f.fromM === "2026-05" && f.toM === "2026-08") match = "YOY26";
  else if (f.fromM === "2026-06" && f.toM === "2026-08") match = "LAST3";
  else if (f.fromM === "2026-09" && f.toM === "2026-09") match = "SEP26";
  document.querySelectorAll("#presetGroup .preset-btn").forEach(b => {
    b.classList.toggle("active", b.dataset.preset === match);
  });
}

function exportVisibleTablesCsv() {
  const tables = Array.from(document.querySelectorAll("#viewRoot table.tbl"));
  if (!tables.length) { alert("No summary tables on this page to export."); return; }
  const esc = v => '"' + String(v || "").replace(/\s+/g, " ").trim().replace(/"/g, '""') + '"';
  const lines = [];
  tables.forEach((tbl, i) => {
    const h3 = tbl.closest(".panel")?.querySelector("h3")?.childNodes[0]?.textContent?.trim() || `Table_${i + 1}`;
    if (i > 0) lines.push("");
    lines.push(esc(h3));
    tbl.querySelectorAll("tr").forEach(tr => {
      if (tr.style.display === "none") return;
      const cells = Array.from(tr.querySelectorAll("th, td")).map(c => esc(c.textContent));
      if (cells.length) lines.push(cells.join(","));
    });
  });
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `steel_analytics_page_${activePage}_summary.csv`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

// Click-to-cross-filter delegation across bars and monthly SVG columns
document.addEventListener("click", e => {
  const bar = e.target.closest("[data-xfilter]");
  if (bar) {
    const type = bar.dataset.xfilter, val = bar.dataset.xval;
    const selId = type === "party" ? "slParty" : "slProd";
    const sel = document.getElementById(selId);
    if (sel) {
      sel.value = (sel.value === val) ? "ALL" : val;
      syncPresetHighlight();
      render();
    }
    return;
  }
  const mRect = e.target.closest("[data-xmonth]");
  if (mRect) {
    const ym = mRect.dataset.xmonth;
    const slFrom = document.getElementById("slFrom");
    const slTo = document.getElementById("slTo");
    const slYr = document.getElementById("slYear");
    if (slFrom.value === ym && slTo.value === ym) {
      slFrom.value = "ALL"; slTo.value = "ALL";
    } else {
      slYr.value = "ALL"; slFrom.value = ym; slTo.value = ym;
    }
    syncPresetHighlight();
    render();
  }
});

// Period preset buttons
document.querySelectorAll("#presetGroup .preset-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    const p = btn.dataset.preset;
    const slYr = document.getElementById("slYear");
    const slFrom = document.getElementById("slFrom");
    const slTo = document.getElementById("slTo");
    slYr.value = "ALL"; slFrom.value = "ALL"; slTo.value = "ALL";
    if (p === "2025") slYr.value = "2025";
    else if (p === "2026") slYr.value = "2026";
    else if (p === "YOY26") { slFrom.value = "2026-05"; slTo.value = "2026-08"; }
    else if (p === "LAST3") { slFrom.value = "2026-06"; slTo.value = "2026-08"; }
    else if (p === "SEP26") { slFrom.value = "2026-09"; slTo.value = "2026-09"; }
    syncPresetHighlight();
    render();
  });
});

// Header toolbar controls (Dark Mode, CSV Export, Print/PDF)
const btnTheme = document.getElementById("btnTheme");
if (btnTheme) {
  let savedTheme = "light";
  try { savedTheme = localStorage.getItem("steel_dash_theme") || "light"; } catch (e) {}
  applyTheme(savedTheme);
  btnTheme.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(next);
  });
}
const btnExportCsv = document.getElementById("btnExportPageCsv");
if (btnExportCsv) btnExportCsv.addEventListener("click", exportVisibleTablesCsv);
const btnPrint = document.getElementById("btnPrint");
if (btnPrint) btnPrint.addEventListener("click", () => window.print());

// Keyboard shortcuts (D = theme, R = reset filters, Left/Right = switch pages)
document.addEventListener("keydown", e => {
  if (e.target && ["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) return;
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === "d" || e.key === "D") {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(next);
  } else if (e.key === "r" || e.key === "R") {
    document.getElementById("btnReset").click();
  } else if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
    const delta = e.key === "ArrowRight" ? 1 : -1;
    const nextPg = ((activePage - 1 + delta + 11) % 11) + 1;
    const tabBtn = document.querySelector(`#pageTabs button[data-page="${nextPg}"]`);
    if (tabBtn) tabBtn.click();
  }
});

// Floating tooltip event delegation (works across all SVG bars, lines & horizontal bars)
const tipEl = document.getElementById("chartTooltip");
document.addEventListener("mousemove", e => {
  const target = e.target.closest("[data-tip]");
  if (!target) { tipEl.style.display = "none"; return; }
  tipEl.innerHTML = target.getAttribute("data-tip");
  tipEl.style.display = "block";
  const x = Math.min(window.innerWidth - tipEl.offsetWidth - 14, e.clientX + 14);
  const y = Math.min(window.innerHeight - tipEl.offsetHeight - 14, e.clientY + 14);
  tipEl.style.left = Math.max(8, x) + "px";
  tipEl.style.top = Math.max(8, y) + "px";
});
document.addEventListener("mouseleave", () => { tipEl.style.display = "none"; });

document.querySelectorAll("#pageTabs button").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#pageTabs button").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activePage = Number(btn.dataset.page);
    drillQuery = "";
    render();
  });
});

["slYear", "slFrom", "slTo", "slProd", "slParty", "slStream"].forEach(id => {
  document.getElementById(id).addEventListener("change", () => { syncPresetHighlight(); render(); });
});

document.getElementById("btnReset").addEventListener("click", () => {
  ["slYear", "slFrom", "slTo", "slProd", "slParty", "slStream"].forEach(id => { document.getElementById(id).value = "ALL"; });
  syncPresetHighlight();
  drillQuery = "";
  render();
});

initSlicers();
document.querySelectorAll("#pageTabs button").forEach(b => {
  b.classList.toggle("active", Number(b.dataset.page) === activePage);
});
render();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"[OK] Generated enhanced 11-page interactive BI dashboard -> {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
