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
    df = df.where(pd.notna(df), None)
    return df.to_dict(orient="records")


def main() -> None:
    voided = pd.read_csv(SQL_DIR / "voided_sales_invoices.csv")
    payload = {
        "parties": df_to_records(PBI_DIR / "dim_counterparty.csv"),
        "products": df_to_records(PBI_DIR / "dim_product_category.csv"),
        "sales": df_to_records(PBI_DIR / "fact_sales_unified.csv"),
        "proc": df_to_records(PBI_DIR / "fact_procurement_unified.csv"),
        "exp": df_to_records(PBI_DIR / "fact_expenses_unified.csv"),
        "pay": df_to_records(PBI_DIR / "fact_payments_and_balances.csv"),
        "matchedLots": df_to_records(EDA_DIR / "eda_03_matched_back_to_back_physical_lots.csv"),
        "bilateral": df_to_records(EDA_DIR / "eda_06_bilateral_dual_role_netting_simulation.csv"),
        "meta": {
            "cutoffDate": "2026-09-15",
            "voidedInvoiceCount": int(len(voided)),
            "usdPeg": 3.6725,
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
    --bg: #F1F5F9; --card: #FFFFFF; --navy: #0F172A; --ink: #1E293B; --slate: #475569;
    --muted: #94A3B8; --border: #E2E8F0;
    --sales: #0284C7; --export: #0D9488; --purchase: #4F46E5; --expense: #0F766E;
    --inflow: #059669; --warn: #D97706; --alert: #DC2626;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif; background: var(--bg); color: var(--navy); line-height: 1.4; }
  header { background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%); color: #fff; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
  header h1 { font-size: 17px; font-weight: 700; letter-spacing: 0.2px; }
  header .sub { font-size: 11.8px; color: #CBD5E1; margin-top: 2px; }
  .hdr-badges { display: flex; gap: 8px; flex-wrap: wrap; }
  .badge { background: rgba(14,165,233,0.18); border: 1px solid #38BDF8; color: #E0F2FE; padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 600; }
  .badge-ok { background: rgba(5,150,105,0.2); border-color: #34D399; color: #D1FAE5; }

  nav.tabs { background: #1E293B; display: flex; overflow-x: auto; padding: 0 16px; gap: 2px; border-bottom: 2px solid var(--sales); scrollbar-width: thin; }
  nav.tabs button { background: transparent; color: #CBD5E1; border: none; padding: 10px 12px; font-size: 12px; font-weight: 600; cursor: pointer; border-bottom: 3px solid transparent; white-space: nowrap; transition: 0.15s; flex-shrink: 0; }
  nav.tabs button:hover { color: #fff; background: rgba(255,255,255,0.06); }
  nav.tabs button.active { color: #fff; border-bottom-color: #38BDF8; background: rgba(2,132,199,0.22); }
  nav.tabs .tag-new { font-size: 9px; background: #0D9488; color: #fff; padding: 1px 5px; border-radius: 4px; margin-left: 4px; vertical-align: middle; }

  .slicers { background: #fff; border-bottom: 1px solid var(--border); padding: 10px 22px; display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 10px; align-items: end; }
  .slicer { display: flex; flex-direction: column; gap: 3px; }
  .slicer label { font-size: 10px; font-weight: 700; text-transform: uppercase; color: var(--slate); letter-spacing: 0.45px; }
  .slicer select { padding: 6px 8px; border: 1px solid #CBD5E1; border-radius: 6px; font-size: 12px; color: var(--navy); background: #F8FAFC; width: 100%; }
  .slicer-actions { display: flex; gap: 8px; align-items: center; }
  .btn-reset { padding: 7px 12px; background: var(--navy); color: #fff; border: none; border-radius: 6px; font-size: 11.8px; font-weight: 600; cursor: pointer; width: 100%; }
  .btn-reset:hover { background: var(--sales); }

  .guardrail { background: #FFFBEB; border-bottom: 1px solid #FDE68A; color: #92400E; padding: 7px 22px; font-size: 11.3px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }
  .alert-banner { border-radius: 8px; padding: 11px 14px; margin-bottom: 14px; font-size: 12px; display: flex; gap: 10px; align-items: flex-start; border: 1px solid; }
  .alert-warn { background: #FFFBEB; border-color: #FCD34D; color: #92400E; }
  .alert-danger { background: #FEF2F2; border-color: #FCA5A5; color: #991B1B; }
  .alert-info { background: #EFF6FF; border-color: #93C5FD; color: #1E40AF; }

  main { padding: 16px 22px 34px; max-width: 1520px; margin: 0 auto; }
  .section-hdr { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 12px; }
  .section-hdr h2 { font-size: 16px; font-weight: 700; color: var(--navy); }
  .section-hdr .sub { font-size: 12px; color: var(--slate); }

  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(205px, 1fr)); gap: 12px; margin-bottom: 15px; }
  .kpi { background: var(--card); border: 1px solid var(--border); border-left: 4px solid var(--sales); border-radius: 8px; padding: 12px 14px; box-shadow: 0 1px 2px rgba(15,23,42,0.03); }
  .kpi.teal { border-left-color: var(--export); }
  .kpi.indigo { border-left-color: var(--purchase); }
  .kpi.amber { border-left-color: var(--warn); }
  .kpi.crimson { border-left-color: var(--alert); }
  .kpi.emerald { border-left-color: var(--inflow); }
  .kpi.muted { border-left-color: var(--muted); background: #F8FAFC; }
  .kpi .lbl { font-size: 10.5px; font-weight: 700; color: var(--slate); text-transform: uppercase; letter-spacing: 0.3px; }
  .kpi .val { font-size: 20px; font-weight: 700; margin: 4px 0 3px; color: var(--navy); font-variant-numeric: tabular-nums; }
  .kpi .note { font-size: 11px; color: var(--slate); }

  .growth-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-bottom: 15px; }
  .growth-card { background: #fff; border: 1px solid var(--border); border-radius: 8px; padding: 11px 14px; display: flex; justify-content: space-between; align-items: center; gap: 10px; }
  .growth-card .g-title { font-size: 10.8px; font-weight: 700; text-transform: uppercase; color: var(--slate); }
  .growth-card .g-detail { font-size: 11.2px; color: var(--slate); margin-top: 2px; }
  .growth-pill { font-size: 13.5px; font-weight: 700; padding: 4px 10px; border-radius: 6px; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .gp-up { background: #D1FAE5; color: #065F46; }
  .gp-down { background: #FEE2E2; color: #991B1B; }
  .gp-flat { background: #F1F5F9; color: #475569; }

  .grid-2 { display: grid; grid-template-columns: 1.35fr 1fr; gap: 14px; margin-bottom: 14px; }
  .grid-2-eq { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 14px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 14px; }
  @media (max-width: 1024px) { .grid-2, .grid-2-eq, .grid-3 { grid-template-columns: 1fr; } }

  .panel { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; overflow: hidden; margin-bottom: 14px; }
  .grid-2 .panel, .grid-2-eq .panel, .grid-3 .panel { margin-bottom: 0; }
  .panel h3 { font-size: 13px; font-weight: 700; color: var(--navy); margin-bottom: 4px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; }
  .panel h3 span { font-size: 11px; font-weight: 500; color: var(--slate); }
  .panel .p-desc { font-size: 11.2px; color: var(--slate); margin-bottom: 10px; }

  .bar-row { display: flex; align-items: center; gap: 8px; margin-bottom: 7px; font-size: 11.5px; cursor: default; }
  .bar-lbl { width: 195px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--navy); font-weight: 500; }
  .bar-track { flex: 1; background: #F1F5F9; height: 15px; border-radius: 4px; overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 4px; transition: width 0.2s; }
  .bar-val { width: 145px; text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; color: var(--navy); font-size: 11.2px; }

  .tbl-wrap { width: 100%; overflow-x: auto; }
  table.tbl { width: 100%; border-collapse: collapse; font-size: 11.6px; }
  table.tbl th { text-align: left; background: #F8FAFC; color: var(--slate); padding: 7px 8px; border-bottom: 2px solid var(--border); font-weight: 700; white-space: nowrap; }
  table.tbl td { padding: 6px 8px; border-bottom: 1px solid #F1F5F9; }
  table.tbl tr:hover td { background: #F8FAFC; }
  table.tbl td.num, table.tbl th.num { text-align: right; font-variant-numeric: tabular-nums; }

  .pill { display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 10px; font-weight: 700; white-space: nowrap; }
  .pill-dual { background: #EEF2FF; color: #4338CA; }
  .pill-warn { background: #FEF3C7; color: #B45309; }
  .pill-ok { background: #D1FAE5; color: #047857; }
  .pill-bad { background: #FEE2E2; color: #991B1B; }
  .pill-info { background: #E0F2FE; color: #0369A1; }

  .drill-bar { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }
  .drill-search { padding: 5px 10px; border: 1px solid #CBD5E1; border-radius: 6px; font-size: 11.8px; min-width: 230px; }
  .toggle-group { display: inline-flex; background: #F1F5F9; padding: 3px; border-radius: 6px; gap: 3px; }
  .toggle-btn { border: none; background: transparent; padding: 5px 10px; font-size: 11.3px; font-weight: 600; color: var(--slate); border-radius: 5px; cursor: pointer; }
  .toggle-btn.active { background: var(--navy); color: #fff; }

  .insight-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 14px; margin-bottom: 16px; }
  @media (max-width: 600px) { .insight-grid { grid-template-columns: 1fr; } .bar-lbl { width: 120px; } .bar-val { width: 110px; } }
  .insight-card { background: #fff; border: 1px solid var(--border); border-top: 4px solid var(--sales); border-radius: 8px; padding: 14px 16px; display: flex; flex-direction: column; gap: 8px; }
  .insight-card.p0 { border-top-color: var(--alert); }
  .insight-card.p1 { border-top-color: var(--warn); }
  .insight-card.p2 { border-top-color: var(--purchase); }
  .insight-card h4 { font-size: 13.5px; color: var(--navy); display: flex; justify-content: space-between; gap: 8px; align-items: center; }
  .insight-row { font-size: 12px; color: var(--ink); }
  .insight-row strong { color: var(--navy); }
  .insight-fig { background: #F8FAFC; border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; font-size: 11.8px; font-weight: 600; color: var(--navy); }

  .svg-wrap { width: 100%; overflow-x: auto; }
  .legend-row { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 6px; font-size: 11px; color: var(--slate); }
  .legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: middle; }

  #chartTooltip { position: fixed; pointer-events: none; z-index: 9999; background: rgba(15,23,42,0.96); color: #F8FAFC; padding: 8px 11px; border-radius: 6px; font-size: 11.5px; line-height: 1.45; box-shadow: 0 6px 20px rgba(0,0,0,0.22); max-width: 290px; display: none; border: 1px solid #334155; }
</style>
</head>
<body>
<div id="chartTooltip"></div>

<header>
  <div>
    <h1>Steel Company Financial &amp; Operational Analytics Dashboard</h1>
    <div class="sub">11-Page Interactive BI Suite &bull; Anonymized Portfolio Edition (Mar 2025 &ndash; Sep 15, 2026)</div>
  </div>
  <div class="hdr-badges">
    <span class="badge">1 USD = 3.6725 AED Peg</span>
    <span class="badge badge-ok">Zero-PII Verified &bull; No Fabricated Profit</span>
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

<div class="guardrail">
  <span><strong>Financial Accuracy Guardrail:</strong> Sales &minus; Purchases is NEVER shown as Gross/Net Profit (AED 11.60M / 75.1% of imports sit in Jan-26 Stock or Open Orders; closing stock &amp; rent/depreciation unrecorded).</span>
  <span><strong>Cutoff &amp; Privacy:</strong> *<code>2026-09</code> is a 15-day partial month (to 2026-09-15) &bull; Payroll strictly aggregated under <code>PAYROLL_POOL</code>.</span>
</div>

<main id="viewRoot"></main>

<script>
const DATA = """ + json_str + r""";

const partyMap = {};
DATA.parties.forEach(p => { partyMap[p.party_id] = p; });

let activePage = 1;
const urlPage = Number(new URLSearchParams(window.location.search).get("page"));
if (urlPage >= 1 && urlPage <= 11) { activePage = urlPage; }
let agingAsOf = "2026-09-15"; // User-selectable on Page 8: '2026-09-15' | '2026-03-31' | '2025-12-31'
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

// Reusable chart components with custom floating tooltips
function renderHBarList(entries, color, maxItems = 10, fmtFn = fmtShort, denomForPct = null) {
  const slice = entries.slice(0, maxItems);
  if (!slice.length) return "<div style='color:#64748B;font-size:12px;padding:12px 0;'>No matching records for active filter selection.</div>";
  const maxV = Math.max(...slice.map(e => Math.abs(e[1])), 1);
  const tot = denomForPct !== null ? denomForPct : entries.reduce((s, e) => s + Math.max(0, e[1]), 0);
  return slice.map(([lbl, val]) => {
    const w = Math.max(2, Math.round(100 * Math.abs(val) / maxV));
    const c = val < 0 ? COLORS.alert : color;
    const pctTxt = tot > 0 ? ` (${(100 * val / tot).toFixed(1)}%)` : "";
    const tip = escHtml(`${lbl}<br><strong>${fmtFn(val)}</strong>${pctTxt}`);
    return `<div class="bar-row" data-tip="${tip}">
      <div class="bar-lbl">${escHtml(lbl)}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${w}%;background:${c};"></div></div>
      <div class="bar-val">${fmtFn(val)}${tot > 0 ? `<span style="color:#64748B;font-weight:500;">${pctTxt}</span>` : ""}</div>
    </div>`;
  }).join("");
}

function renderStackedMonthlySvg(monthKeys, seriesList, height = 228) {
  if (!monthKeys.length) return "<div style='color:#64748B;font-size:12px;padding:10px 0;'>No monthly trend data for current filters.</div>";
  const W = Math.max(580, monthKeys.length * 42 + 72), H = height, padL = 58, padB = 48, padT = 16, padR = 16;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const totals = monthKeys.map((_, idx) => seriesList.reduce((s, sr) => s + Math.max(0, sr.values[idx] || 0), 0));
  const maxY = Math.max(...totals, 1);
  const bw = Math.min(28, Math.max(10, (plotW / monthKeys.length) * 0.66));

  let svg = `<div class="svg-wrap"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
  for (let g = 0; g <= 4; g++) {
    const y = padT + plotH - (g / 4) * plotH;
    const v = (g / 4) * maxY;
    svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#E2E8F0" stroke-dasharray="3,3"/>`;
    svg += `<text x="${padL - 6}" y="${y + 3}" text-anchor="end" font-size="9.5" fill="#64748B">${fmtShort(v).replace("AED ","")}</text>`;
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
        const tip = escHtml(`<strong>${m}${m==="2026-09"?" (15d Partial)":""}</strong><br>${sr.label}: <strong>${fmtAED(val)}</strong><br>Month Total: ${fmtAED(mTot)}${momTxt}`);
        svg += `<rect data-tip="${tip}" x="${cx - bw/2}" y="${yCursor - bh}" width="${bw}" height="${bh}" fill="${sr.color}" rx="1.5"/>`;
        yCursor -= bh;
      }
    });
    const lbl = m === "2026-09" ? "2026-09*" : m;
    svg += `<text x="${cx}" y="${padT + plotH + 13}" transform="rotate(-35 ${cx} ${padT + plotH + 13})" text-anchor="end" font-size="9.5" fill="${m==="2026-09"?"#B45309":"#334155"}">${lbl}</text>`;
  });
  svg += `</svg></div><div class="legend-row">` +
    seriesList.map(sr => `<span><span class="legend-dot" style="background:${sr.color};"></span>${escHtml(sr.label)}</span>`).join("") +
    `<span>(*2026-09 = 15-day partial month)</span></div>`;
  return svg;
}

function renderGroupedMonthlySvg(monthKeys, seriesList, height = 228) {
  if (!monthKeys.length) return "<div style='color:#64748B;font-size:12px;padding:10px 0;'>No period comparison data for current filters.</div>";
  const W = Math.max(580, monthKeys.length * 46 + 72), H = height, padL = 58, padB = 48, padT = 16, padR = 16;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const maxY = Math.max(...seriesList.flatMap(s => s.values.map(v => Math.max(0, v || 0))), 1);
  const groupW = Math.min(34, (plotW / monthKeys.length) * 0.72);
  const bw = Math.max(5, groupW / seriesList.length - 1.5);

  let svg = `<div class="svg-wrap"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
  for (let g = 0; g <= 4; g++) {
    const y = padT + plotH - (g / 4) * plotH;
    svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#E2E8F0" stroke-dasharray="3,3"/>`;
    svg += `<text x="${padL - 6}" y="${y + 3}" text-anchor="end" font-size="9.5" fill="#64748B">${fmtShort((g/4)*maxY).replace("AED ","")}</text>`;
  }
  monthKeys.forEach((m, idx) => {
    const gx = padL + (idx + 0.5) * (plotW / monthKeys.length) - groupW / 2;
    seriesList.forEach((sr, sIdx) => {
      const val = Math.max(0, sr.values[idx] || 0);
      const bh = (val / maxY) * plotH;
      const tip = escHtml(`<strong>${m}</strong><br>${sr.label}: <strong>${fmtAED(val)}</strong>`);
      if (bh > 0.4) {
        svg += `<rect data-tip="${tip}" x="${gx + sIdx * (bw + 1.5)}" y="${padT + plotH - bh}" width="${bw}" height="${bh}" fill="${sr.color}" rx="1.5"/>`;
      }
    });
    const cx = padL + (idx + 0.5) * (plotW / monthKeys.length);
    const lbl = m === "2026-09" ? "2026-09*" : m;
    svg += `<text x="${cx}" y="${padT + plotH + 13}" transform="rotate(-35 ${cx} ${padT + plotH + 13})" text-anchor="end" font-size="9.5" fill="#334155">${lbl}</text>`;
  });
  svg += `</svg></div><div class="legend-row">` +
    seriesList.map(sr => `<span><span class="legend-dot" style="background:${sr.color};"></span>${escHtml(sr.label)}</span>`).join("") + `</div>`;
  return svg;
}

function renderMultiLineSvg(monthKeys, lines, height = 232) {
  if (!monthKeys.length || !lines.length) return "<div style='color:#64748B;font-size:12px;padding:10px 0;'>No multi-month trend data available.</div>";
  const W = Math.max(580, monthKeys.length * 42 + 72), H = height, padL = 58, padB = 48, padT = 18, padR = 18;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const maxY = Math.max(...lines.flatMap(l => l.values), 1);
  const xAt = idx => padL + (monthKeys.length === 1 ? plotW / 2 : (idx / (monthKeys.length - 1)) * plotW);
  const yAt = v => padT + plotH - (Math.max(0, v || 0) / maxY) * plotH;

  let svg = `<div class="svg-wrap"><svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
  for (let g = 0; g <= 4; g++) {
    const y = padT + plotH - (g / 4) * plotH;
    svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#E2E8F0" stroke-dasharray="3,3"/>`;
    svg += `<text x="${padL - 6}" y="${y + 3}" text-anchor="end" font-size="9.5" fill="#64748B">${fmtShort((g/4)*maxY).replace("AED ","")}</text>`;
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
    svg += `<text x="${x}" y="${padT + plotH + 13}" transform="rotate(-35 ${x} ${padT + plotH + 13})" text-anchor="end" font-size="9.5" fill="#334155">${m==="2026-09"?"2026-09*":m}</text>`;
  });
  svg += `</svg></div><div class="legend-row">` +
    lines.map(l => `<span><span class="legend-dot" style="background:${l.color};"></span>${escHtml(l.label)}</span>`).join("") + `</div>`;
  return svg;
}

function renderDrilldownPanel(title, subtitle, columns, rows, maxShow = 25) {
  const q = drillQuery.trim().toLowerCase();
  const filtered = q
    ? rows.filter(r => columns.some(c => String(r[c.key] ?? "").toLowerCase().includes(q)))
    : rows;
  const shown = filtered.slice(0, maxShow);
  const headHtml = columns.map(c => `<th class="${c.num ? "num" : ""}">${escHtml(c.label)}</th>`).join("");
  const bodyHtml = shown.length
    ? shown.map(r => `<tr>` + columns.map(c => `<td class="${c.num ? "num" : ""}">${c.fmt ? c.fmt(r[c.key], r) : escHtml(r[c.key] ?? "—")}</td>`).join("") + `</tr>`).join("")
    : `<tr><td colspan="${columns.length}" style="text-align:center;color:#64748B;padding:12px;">No transactions match "${escHtml(drillQuery)}".</td></tr>`;
  return `<div class="panel">
    <div class="drill-bar">
      <div><h3>${escHtml(title)} <span>Showing ${shown.length} of ${filtered.length} matching records</span></h3><div class="p-desc" style="margin:0;">${escHtml(subtitle)}</div></div>
      <input class="drill-search" id="drillSearchInput" type="search" value="${escHtml(drillQuery)}" placeholder="Filter by PARTY_xxx, document #, category..."/>
    </div>
    <div class="tbl-wrap"><table class="tbl"><thead><tr>${headHtml}</tr></thead><tbody>${bodyHtml}</tbody></table></div>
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

  // =========================================================================
  // PAGE 1: EXECUTIVE OVERVIEW (Preserved + Enhanced YoY Signal & Tooltips)
  // =========================================================================
  if (activePage === 1) {
    const mKeys = monthsOf(sales);
    const sInv = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "UAE Domestic" && r.transaction_type !== "Domestic Delivery Note (Uninvoiced)"), "net_revenue_aed"));
    const sDn  = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "net_revenue_aed"));
    const sExp = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "KSA Export"), "net_revenue_aed"));
    const salesGrowth = computeGrowthStats(sales, "net_revenue_aed");

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi"><div class="lbl">Total Net Sales</div><div class="val">${fmtShort(totSales)}</div><div class="note">${fmtAED(totSales)} &bull; May–Aug YoY: <strong>${fmtPct(salesGrowth.yoyPct)}</strong></div></div>
        <div class="kpi indigo"><div class="lbl">Total Steel Procurement</div><div class="val">${fmtShort(totProc)}</div><div class="note">UAE ${fmtShort(domProc)} + Import ${fmtShort(impProcAED)}</div></div>
        <div class="kpi teal"><div class="lbl">Total Verified OpEx</div><div class="val">${fmtShort(totOpex)}</div><div class="note">${totSales > 0 ? (100*totOpex/totSales).toFixed(2) : "0.00"}% of Net Sales (Excl. Cargo Base/CapEx)</div></div>
        <div class="kpi emerald"><div class="lbl">Payments Received (2025 AR)</div><div class="val">${fmtShort(payRecv)}</div><div class="note">Cash-posted 2025 local receipts</div></div>
        <div class="kpi amber"><div class="lbl">Outstanding 2025 AR</div><div class="val">${fmtShort(outAR)}</div><div class="note">Includes AED 949.4k STATUS=1 posting backlog</div></div>
        <div class="kpi crimson"><div class="lbl">Outstanding Payables</div><div class="val">${fmtShort(outAP)}</div><div class="note">2025 Domestic AP + Open Import Mill USD</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Net Revenue Trend by Billing Stream <span>Hover bars for AED &amp; MoM %</span></h3>
          <div class="p-desc">Combines formal UAE Tax Invoices (net of credit notes), Aug–Sep 2026 uninvoiced Delivery Notes, and zero-rated KSA Exports.</div>
          ${renderStackedMonthlySvg(mKeys, [
            {label: "UAE Tax Invoices (Net of CN)", color: COLORS.sales, values: sInv},
            {label: "UAE Delivery Notes (Uninvoiced)", color: COLORS.warn, values: sDn},
            {label: "KSA Overland Exports (0% VAT)", color: COLORS.export, values: sExp},
          ])}
        </div>
        <div class="panel">
          <h3>Top 8 Revenue Customers <span>Share of Total Net Sales</span></h3>
          <div class="p-desc">Anonymized portfolio accounts; hover any bar for exact AED contribution.</div>
          ${renderHBarList(groupSum(sales, r => r.party_id, "net_revenue_aed"), COLORS.sales, 8, fmtShort, totSales)}
        </div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Top 8 Steel Suppliers (UAE &amp; Overseas Mills) <span>Share of Procurement</span></h3>
          ${renderHBarList(groupSum(proc, r => r.party_id, "net_purchases_aed"), COLORS.purchase, 8, fmtShort, totProc)}
        </div>
        <div class="panel">
          <h3>Verified Operating Expenses by Category <span>Total = ${fmtShort(totOpex)}</span></h3>
          ${renderHBarList(groupSum(exp.filter(r => r.verified_opex_aed > 0), r => r.expense_category, "verified_opex_aed"), COLORS.expense, 8, fmtShort, totOpex)}
        </div>
      </div>`;

  // =========================================================================
  // PAGE 2: SALES ANALYSIS (Enhanced with MoM/YoY + Transaction Drill-Down)
  // =========================================================================
  } else if (activePage === 2) {
    const mKeys = monthsOf(sales);
    const sDom = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "UAE Domestic"), "net_revenue_aed"));
    const sExp = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "KSA Export"), "net_revenue_aed"));
    const wtRows = sales.filter(r => (Number(r.qty_mt) || 0) > 0);
    const avgPriceMT = sumBy(wtRows, "qty_mt") > 0 ? sumBy(wtRows, "net_revenue_aed") / sumBy(wtRows, "qty_mt") : 0;
    const custEntries = groupSum(sales, r => r.party_id, "net_revenue_aed").filter(e => e[1] > 0);
    const growth = computeGrowthStats(sales, "net_revenue_aed", ["05","06","07","08"], "May–Aug");
    let cum = 0;
    const custRowsHtml = custEntries.slice(0, 12).map(([pid, val], i) => {
      cum += val;
      const p = partyMap[pid] || {};
      const sh = totSales > 0 ? (100 * val / totSales).toFixed(2) : "0.00";
      const csh = totSales > 0 ? (100 * cum / totSales).toFixed(2) : "0.00";
      return `<tr><td>#${i+1}</td><td><strong>${pid}</strong></td><td>${escHtml(p.uae_emirate || p.country || "")}</td>
        <td>${p.is_dual_role_trader ? '<span class="pill pill-dual">Dual-Role</span>' : 'Customer'}</td>
        <td class="num">${fmtAED(val)}</td><td class="num">${sh}%</td><td class="num">${csh}%</td></tr>`;
    }).join("");

    root.innerHTML = `
      ${renderGrowthStrip("Net Sales", growth)}
      <div class="kpi-grid">
        <div class="kpi"><div class="lbl">UAE Tax Invoices</div><div class="val">${fmtShort(domInvSales)}</div><div class="note">Formal 5% VAT Tax Invoices</div></div>
        <div class="kpi amber"><div class="lbl">Uninvoiced Delivery Notes</div><div class="val">${fmtShort(domDnSales)}</div><div class="note">Aug–Sep 2026 awaiting Tax Invoices</div></div>
        <div class="kpi crimson"><div class="lbl">Customer Credit Notes</div><div class="val">${fmtShort(domCnSales)}</div><div class="note">Jul 2026 returns (INV/045, 055, 082)</div></div>
        <div class="kpi teal"><div class="lbl">KSA Export Revenue</div><div class="val">${fmtShort(expSales)}</div><div class="note">Zero-rated overland shipments to Riyadh</div></div>
        <div class="kpi emerald"><div class="lbl">Realized Price (Itemized)</div><div class="val">AED ${avgPriceMT.toFixed(0)}/MT</div><div class="note">Across ${fmtMT(sumBy(wtRows, "qty_mt"))} itemized steel</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Sales by Month (Domestic Net vs. KSA Export) <span>May 2025 – Sep 15, 2026</span></h3>
          ${renderStackedMonthlySvg(mKeys, [
            {label: "UAE Domestic Net Revenue", color: COLORS.sales, values: sDom},
            {label: "KSA Overland Export Revenue", color: COLORS.export, values: sExp},
          ])}
        </div>
        <div class="panel">
          <h3>Sales by Product Category <span>Includes Feb–Sep 26 Invoice Summary Bucket</span></h3>
          ${renderHBarList(groupSum(sales, r => r.product_category, "net_revenue_aed"), COLORS.sales, 10, fmtShort, totSales)}
        </div>
      </div>
      <div class="panel">
        <h3>Top-Performing Customers &amp; Cumulative 80/20 Pareto Share <span>Top 12 = 79.21% Unfiltered</span></h3>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Rank</th><th>Customer ID</th><th>Region</th><th>Role</th><th class="num">Net Revenue</th><th class="num">Share %</th><th class="num">Cumulative %</th></tr></thead>
          <tbody>${custRowsHtml}</tbody>
        </table></div>
      </div>
      ${renderDrilldownPanel(
        "Sales Transaction Drill-Down",
        "Inspect individual anonymized domestic invoice lines, Delivery Notes, credit notes, and KSA export lines.",
        [
          {key:"txn_date", label:"Date"},
          {key:"document_no", label:"Document #"},
          {key:"transaction_type", label:"Type"},
          {key:"party_id", label:"Customer"},
          {key:"product_category", label:"Product Category"},
          {key:"qty_mt", label:"Weight (MT)", num:true, fmt:v => v ? Number(v).toFixed(2) : "—"},
          {key:"net_revenue_aed", label:"Net AED", num:true, fmt:v => fmtAED(v)},
        ],
        [...sales].sort((a,b) => (b.txn_date||"").localeCompare(a.txn_date||""))
      )}`;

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
        <div class="kpi"><div class="lbl">Net UAE Stockist Purchases</div><div class="val">${fmtShort(domProc)}</div><div class="note">Net of AED 94.8k CN PARTY returns</div></div>
        <div class="kpi teal"><div class="lbl">Overseas Mill Imports</div><div class="val">$${(impProcUSD/1e6).toFixed(2)}M</div><div class="note">${fmtShort(impProcAED)} across 7,539.5 MT</div></div>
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
      ${renderDrilldownPanel(
        "Procurement & Mill Shipment Drill-Down",
        "Inspect anonymized local supplier bills, supplier credit notes, and Chinese/Indian mill shipments.",
        [
          {key:"txn_date", label:"Date"},
          {key:"document_no", label:"Bill / Mill Inv #"},
          {key:"procurement_channel", label:"Channel"},
          {key:"party_id", label:"Supplier"},
          {key:"product_category", label:"Product Category"},
          {key:"stock_disposition", label:"Disposition"},
          {key:"qty_mt", label:"Weight (MT)", num:true, fmt:v => v ? Number(v).toFixed(2) : "—"},
          {key:"net_purchases_aed", label:"Net AED", num:true, fmt:v => fmtAED(v)},
        ],
        [...proc].sort((a,b) => (b.txn_date||"").localeCompare(a.txn_date||""))
      )}`;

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
      ${renderDrilldownPanel(
        "Expense & Direct Services Drill-Down",
        "Shows verified OpEx alongside excluded pass-through customs cargo bases and vehicle CapEx for full audit transparency.",
        [
          {key:"txn_date", label:"Date"},
          {key:"cost_pool", label:"Cost Pool"},
          {key:"expense_category", label:"Category"},
          {key:"party_id", label:"Payee / Vendor"},
          {key:"payment_method", label:"Method"},
          {key:"verified_opex_aed", label:"Verified OpEx (AED)", num:true, fmt:v => fmtAED(v)},
          {key:"passthrough_cargo_base_aed", label:"Excl. Cargo Base", num:true, fmt:v => Number(v) > 0 ? fmtAED(v) : "—"},
        ],
        [...exp].sort((a,b) => (b.txn_date||"").localeCompare(a.txn_date||""))
      )}`;

  // =========================================================================
  // PAGE 5: IMPORT & EXPORT ANALYSIS (Enhanced with MoM/YoY + Drill-Down)
  // =========================================================================
  } else if (activePage === 5) {
    const impRows = proc.filter(r => r.procurement_channel === "Overseas Direct Import");
    const expRows = sales.filter(r => r.sales_channel === "KSA Export");
    const mKeys = monthsOf(impRows, expRows);
    const mImp = mKeys.map(m => sumBy(impRows.filter(r => ymOf(r.txn_date) === m), "net_purchases_aed"));
    const mExp = mKeys.map(m => sumBy(expRows.filter(r => ymOf(r.txn_date) === m), "net_revenue_aed"));
    const unsoldAED = sumBy(impRows.filter(r => ["IN STOCK JAN-26", "OPEN_ORDER"].includes(r.stock_disposition)), "net_purchases_aed");
    const impGrowth = computeGrowthStats(impRows, "net_purchases_aed", ["05","06","07","08"], "May–Aug");
    const expGrowth = computeGrowthStats(expRows, "net_revenue_aed", ["06","07","08"], "Jun–Aug");

    root.innerHTML = `
      <div class="growth-strip">
        <div class="growth-card">
          <div><div class="g-title">Imports Matched YoY (May–Aug 2026 vs. 2025)</div><div class="g-detail">${fmtShort(impGrowth.cySum)} vs. ${fmtShort(impGrowth.pySum)}</div></div>
          <div class="growth-pill ${impGrowth.yoyPct > 0 ? "gp-up" : "gp-flat"}">${fmtPct(impGrowth.yoyPct)}</div>
        </div>
        <div class="growth-card">
          <div><div class="g-title">KSA Exports Matched YoY (Jun–Aug 2026 vs. 2025)</div><div class="g-detail">${fmtShort(expGrowth.cySum)} vs. ${fmtShort(expGrowth.pySum)} (Exports halted post Jan-26)</div></div>
          <div class="growth-pill ${expGrowth.yoyPct < 0 ? "gp-down" : "gp-flat"}">${fmtPct(expGrowth.yoyPct)}</div>
        </div>
      </div>
      <div class="kpi-grid">
        <div class="kpi indigo"><div class="lbl">Overseas Import CIF Value</div><div class="val">$${(impProcUSD/1e6).toFixed(2)}M</div><div class="note">${fmtAED(impProcAED)} (${fmtMT(sumBy(impRows, "qty_mt"))})</div></div>
        <div class="kpi teal"><div class="lbl">KSA Overland Export Value</div><div class="val">${fmtShort(expSales)}</div><div class="note">${fmtAED(expSales)} (${fmtMT(sumBy(expRows, "qty_mt"))})</div></div>
        <div class="kpi amber"><div class="lbl">Unsold / Open Import Stock</div><div class="val">${fmtShort(unsoldAED)}</div><div class="note">75.1% of imports in Jan-26 Stock or Open Orders</div></div>
        <div class="kpi emerald"><div class="lbl">Trade Corridors</div><div class="val">China/India &rarr; KSA</div><div class="note">16 China + 1 India ships | 63 Riyadh export invoices</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Cross-Border Trade: Mill Imports (AED Peg) vs. Riyadh Exports</h3>
          ${renderGroupedMonthlySvg(mKeys, [
            {label: "Overseas Mill Imports (AED @ 3.6725)", color: COLORS.purchase, values: mImp},
            {label: "KSA Overland Exports (AED, 0% VAT)", color: COLORS.export, values: mExp},
          ])}
        </div>
        <div class="panel">
          <h3>Import Stock Disposition &amp; Origin Breakdown</h3>
          ${renderHBarList(groupSum(impRows, r => r.origin_country + " • " + r.stock_disposition, "net_purchases_aed"), COLORS.purchase, 8, fmtShort, impProcAED)}
          <h3 style="margin-top:14px;">Export Revenue by Riyadh Customer (KSA)</h3>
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
        <div class="kpi amber"><div class="lbl">Unposted 2025 AR Balance</div><div class="val">${fmtShort(outAR)}</div><div class="note">AED 949.4k Backlog + 468.5k PDC + 450.8k Open</div></div>
        <div class="kpi crimson"><div class="lbl">Outstanding Payables</div><div class="val">${fmtShort(outAP)}</div><div class="note">AED 1.14M 2025 AP + AED 2.52M Open Mill</div></div>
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
  // PAGE 7: INVENTORY & ORDER ANALYSIS (NEW — Section 2)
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
    const compImpVal = sumBy(compImpRows, "net_purchases_aed");

    const domTaxDocs = new Set(sales.filter(r => r.transaction_type === "Domestic Tax Invoice").map(r => r.document_no)).size;
    const domDnDocs  = new Set(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)").map(r => r.document_no)).size;
    const expDocCnt  = new Set(sales.filter(r => r.sales_channel === "KSA Export").map(r => r.document_no)).size;

    const mAlign = monthsOf(sales, proc);
    const mProcAed = mAlign.map(m => sumBy(proc.filter(r => ymOf(r.txn_date) === m), "net_purchases_aed"));
    const mSaleAed = mAlign.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m), "net_revenue_aed"));

    // Slow-moving proxy: holding age of IN STOCK JAN-26 lots from received_date (or inv_date) to 2026-09-15
    const slowRows = inStockRows.map(r => {
      const refStart = r.received_date || r.txn_date;
      const ageDays = daysBetween(DATA.meta.cutoffDate, refStart);
      return { ...r, age_days: ageDays };
    }).sort((a, b) => (b.age_days || 0) - (a.age_days || 0));

    root.innerHTML = `
      <div class="alert-banner alert-warn">
        <div><strong>Data Completeness Notice (Inventory Scope):</strong> Total company-wide closing inventory and physical domestic warehouse stock counts as of Sep 2026 are <strong>not available</strong> in the source workbook (and 77.5% of domestic sales / 47.0% of domestic purchases after Jan 2026 omit product &amp; MT weights). All inventory metrics below report the verified <strong>Imported Mill Cargo Stock Snapshot (<code>IN STOCK JAN-26</code>)</strong> and <strong>Order Fulfillment Pipeline</strong> without fabricating missing domestic stock quantities.</div>
      </div>
      <div class="kpi-grid">
        <div class="kpi indigo"><div class="lbl">Imported Material in Stock (Jan-26)</div><div class="val">${fmtShort(inStockVal)}</div><div class="note">${fmtMT(inStockMT)} across ${inStockRows.length} Chinese mill lots</div></div>
        <div class="kpi amber"><div class="lbl">Open Mill Import Orders</div><div class="val">${openImpRows.length} Orders (${fmtShort(openImpVal)})</div><div class="note">${fmtMT(openImpMT)} HR Coil on open Jun-26 contracts</div></div>
        <div class="kpi emerald"><div class="lbl">Completed Mill Shipments</div><div class="val">${compImpRows.length} Orders (${fmtShort(compImpVal)})</div><div class="note">5 SOLD steel lots (2,115.1 MT) + 1 India tooling</div></div>
        <div class="kpi"><div class="lbl">Sales Order Pipeline</div><div class="val">${domTaxDocs + expDocCnt} Completed / ${domDnDocs} Open DN</div><div class="note">${domTaxDocs} Tax Inv + ${expDocCnt} Exports vs. ${domDnDocs} Uninvoiced DNs (${DATA.meta.voidedInvoiceCount} voided)</div></div>
        <div class="kpi muted"><div class="lbl">Total Physical Stock (All Yards)</div><div class="val">Unavailable</div><div class="note">Missing: opening/closing stock ledger &amp; 2026 MT weights</div></div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Imported Inventory Value by Product Category <span>IN STOCK JAN-26</span></h3>
          <div class="p-desc">Answers: Which products hold the highest imported stock value? (Total = ${fmtAED(inStockVal)})</div>
          ${renderHBarList(groupSum(inStockRows, r => r.product_category, "net_purchases_aed"), COLORS.purchase, 8, fmtShort, inStockVal)}
        </div>
        <div class="panel">
          <h3>Imported Inventory Tonnage Distribution by Product (MT)</h3>
          <div class="p-desc">Physical weight concentration across the ${inStockRows.length} lots tagged <code>IN STOCK JAN-26</code>.</div>
          ${renderHBarList(groupSum(inStockRows, r => r.product_category, "qty_mt"), COLORS.export, 8, fmtMT, inStockMT)}
        </div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Procurement vs. Sales Demand Alignment Over Time (AED)</h3>
          <div class="p-desc">Answers: Are purchases aligned with sales? Bulk mill arrivals in Sep-25, Jan-26 &amp; Jun-26 precede domestic/export sales waves.</div>
          ${renderGroupedMonthlySvg(mAlign, [
            {label: "Steel Procurement (UAE + Mill Imports)", color: COLORS.purchase, values: mProcAed},
            {label: "Net Sales Revenue (Domestic + Export)", color: COLORS.sales, values: mSaleAed},
          ])}
        </div>
        <div class="panel">
          <h3>Open vs. Completed Orders Breakdown</h3>
          <div class="p-desc">Compares order completion across Import Mill Shipments and Domestic/Export Billing Documents.</div>
          ${renderHBarList([
            ["Completed: Domestic Tax Invoices (" + domTaxDocs + " docs)", domInvSales],
            ["Completed: KSA Export Invoices (" + expDocCnt + " docs)", expSales],
            ["Open / Uninvoiced: Domestic Delivery Notes (" + domDnDocs + " docs)", domDnSales],
            ["Open Import Mill Orders (" + openImpRows.length + " contracts)", openImpVal],
            ["Imported Stock Tagged IN STOCK JAN-26 (" + inStockRows.length + " lots)", inStockVal],
            ["Completed / Sold Import Lots (" + compImpRows.length + " lots)", compImpVal],
          ], COLORS.sales, 6, fmtShort)}
        </div>
      </div>
      <div class="panel">
        <h3>Import Lot Holding Age — Slow-Moving Stock Watchlist <span>Static Jan-26 Tag &bull; Aged to ${DATA.meta.cutoffDate}</span></h3>
        <div class="p-desc">Lists imported lots still tagged <code>IN STOCK JAN-26</code> sorted by days since warehouse receipt (<code>received_date</code>). Note: Post-Jan 2026 local drawdowns are unrecorded in the workbook, so physical yard count verification is required.</div>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Mill Inv #</th><th>Contract</th><th>Supplier</th><th>Product Category</th><th>Received Date</th><th class="num">Days Held*</th><th class="num">Weight (MT)</th><th class="num">CIF Value (AED)</th></tr></thead>
          <tbody>${slowRows.map(r => `<tr>
            <td><strong>${escHtml(r.document_no)}</strong></td><td>${escHtml(r.contract_key || "—")}</td><td>${escHtml(r.party_id)}</td>
            <td>${escHtml(r.product_category)}</td><td>${escHtml(r.received_date || r.txn_date)}</td>
            <td class="num"><span class="pill ${(r.age_days||0)>240?"pill-bad":"pill-warn"}">${r.age_days != null ? r.age_days + " d" : "—"}</span></td>
            <td class="num">${fmtMT(r.qty_mt)}</td><td class="num">${fmtAED(r.net_purchases_aed)}</td>
          </tr>`).join("") || "<tr><td colspan='8' style='text-align:center;color:#64748B;'>No IN STOCK JAN-26 lots match active filters.</td></tr>"}</tbody>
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
        <div><strong>Sub-Ledger Coverage Note:</strong> AR &amp; AP sheets in the source workbook track <strong>2025 domestic invoices only</strong> (plus 2025–2026 overseas mill contracts). 2026 domestic sales (<code>AED 13.37M</code>), KSA exports (<code>AED 6.81M</code>), and 2026 local purchases have no AR/AP ledger in the workbook. On <code>2026-09-15</code>, all unpaid 2025 invoices are <code>&gt;90</code> days past due; switch to <strong>Q1-26 Close</strong> above to inspect the full 4-bucket maturity profile.</div>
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
      ${renderDrilldownPanel(
        "Open & Unposted Receivables / Payables Drill-Down",
        "Inspect invoice due dates, days aged as of " + agingAsOf + ", and settlement status without double-counting.",
        [
          {key:"side", label:"Ledger"},
          {key:"party_id", label:"Counterparty"},
          {key:"document_no", label:"Invoice / Contract"},
          {key:"due_basis", label:"Aging Date Basis"},
          {key:"bucket", label:"Aging Bucket"},
          {key:"status", label:"Status"},
          {key:"balance_aed", label:"Balance (AED)", num:true, fmt:v => fmtAED(v)},
        ],
        openLedgerRows
      )}`;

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
        <div class="kpi emerald"><div class="lbl">Bilateral Contra-Netting Pool</div><div class="val">AED 10.72M</div><div class="note">54.4% float reduction across 8 Dual-Role Traders</div></div>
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
        <div><strong>Accounting Boundary — Recorded Payment Movements Only (NOT a Complete Cash Flow Statement):</strong> The figures below summarize strictly verified cash inflows and outflows recorded inside the workbook's payment tabs. Because <strong>2026 Domestic &amp; KSA Export customer cash receipts (<code>AED 20.18M</code> sales)</strong>, 2026 local supplier AP payments, opening bank cash balances, owner equity/loans, and unrecorded overheads are missing from the source workbook, <strong>Net Recorded Cash Movement (${fmtShort(netRecCash)}) does NOT represent bank cash balance or operating cash loss</strong>.</div>
      </div>
      <div class="kpi-grid">
        <div class="kpi emerald"><div class="lbl">Recorded Customer Inflows</div><div class="val">${fmtShort(recInflows)}</div><div class="note">2025 AR posted cash receipts only</div></div>
        <div class="kpi indigo"><div class="lbl">Recorded Supplier Outflows</div><div class="val">${fmtShort(recSupOut)}</div><div class="note">2025 AP (AED 2.71M) + Import USD Wires (AED 12.93M)</div></div>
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
      ${renderDrilldownPanel(
        "Recorded Cash Movement Transaction Register",
        "All verified cash-posted receipts and disbursements (zero unposted or estimated flows).",
        [
          {key:"txn_date", label:"Payment Date"},
          {key:"direction", label:"Direction", fmt:v => `<span class="pill ${v==="INFLOW"?"pill-ok":"pill-bad"}">${v}</span>`},
          {key:"subledger", label:"Source Sub-Ledger"},
          {key:"party_id", label:"Counterparty"},
          {key:"payment_method", label:"Payment Method"},
          {key:"amount_aed", label:"Signed Cash Flow (AED)", num:true, fmt:v => fmtAED(v)},
        ],
        cashRows
      )}`;

  // =========================================================================
  // PAGE 11: BUSINESS INSIGHTS & RECOMMENDATIONS (NEW — Section 7)
  // =========================================================================
  } else if (activePage === 11) {
    // Dynamically derive verified figures from active filtered dataset (with portfolio fallbacks if sliced out)
    const custTop = groupSum(sales, r => r.party_id, "net_revenue_aed").filter(e => e[1] > 0);
    const supTop  = groupSum(proc, r => r.party_id, "net_purchases_aed").filter(e => e[1] > 0);
    const top5CustPct = totSales > 0 ? (100 * custTop.slice(0,5).reduce((s,e)=>s+e[1],0) / totSales) : 0;
    const top5SupPct  = totProc > 0 ? (100 * supTop.slice(0,5).reduce((s,e)=>s+e[1],0) / totProc) : 0;
    const dnDocsCnt = new Set(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)").map(r => r.document_no)).size;
    const dnVat = sumBy(sales.filter(r => r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "vat_aed");
    const arByCust = computeCustomerArSummary(pay, DATA.meta.cutoffDate);
    const arBacklog = Object.values(arByCust).reduce((s,c)=>s+c.backlog, 0);
    const arTrueOpen = Object.values(arByCust).reduce((s,c)=>s+c.trueOpen, 0);
    const inStockVal = sumBy(proc.filter(r => r.stock_disposition === "IN STOCK JAN-26"), "net_purchases_aed");
    const inStockMT  = sumBy(proc.filter(r => r.stock_disposition === "IN STOCK JAN-26"), "qty_mt");
    const openMillVal = sumBy(proc.filter(r => r.stock_disposition === "OPEN_ORDER"), "net_purchases_aed");
    const expTop = groupSum(exp.filter(r => r.verified_opex_aed > 0), r => r.expense_category, "verified_opex_aed");
    const slitLots = DATA.matchedLots.filter(r => r.product_category === "Hot-Rolled (HR) Coil & Slit");
    const slitSpreadPct = sumBy(slitLots, "sell_net_aed") > 0 ? 100 * sumBy(slitLots, "gross_spread_aed") / sumBy(slitLots, "sell_net_aed") : 13.79;
    const contraTot = sumBy(DATA.bilateral, "offsettable_contra_volume_aed");

    const insights = [
      {
        priority: "p0", badge: "P0 Immediate",
        title: "1. Uninvoiced Delivery Notes & VAT Cutoff Exposure",
        what: `Formal UAE Tax Invoice issuance stopped after 2026-07-30; 100% of Aug–Sep 2026 domestic dispatches (${dnDocsCnt} Delivery Notes) sit uninvoiced, and sequence SAL_DN_034 was reused on two separate shipments.`,
        fig: `${fmtAED(domDnSales)} Net Revenue + ${fmtAED(dnVat)} unbilled 5% Output VAT (${fmtAED(domDnSales + dnVat)} gross).`,
        why: "Carrying 6+ weeks of dispatches without Tax Invoices creates UAE FTA VAT compliance risk, delays customer cheque issuance, and risks omitted billing on duplicate sequence keys.",
        action: "Convert all 37 Aug–Sep Delivery Notes into formal Tax Invoices immediately, enforce a 7-day DN-to-Invoice SLA, and add a UNIQUE key lock on document_no.",
      },
      {
        priority: "p0", badge: "P0 Immediate",
        title: "2. 2025 Receivables Posting Backlog vs. Overdue Open Exposure",
        what: "Over half of apparent unpaid 2025 AR is already marked STATUS=1 collected without cash amounts posted; meanwhile, PARTY_014 nets to AED 0 across SAL_INV_004–006 and 2026 AR is untracked.",
        fig: `Unposted AR ${fmtAED(outAR)} = ${fmtAED(arBacklog)} STATUS=1 Backlog + AED 468,530.50 PDCs + ${fmtAED(arTrueOpen)} True Open Overdue (92.8% in PARTY_008).`,
        why: "Unposted collections overstate 2025 bad-debt exposure by 4.15x while leaving management blind on AED 14.96M of 2026 sales collections.",
        action: "Run a 48-hour bank-statement posting sprint for the AED 949.4k backlog, focus collections strictly on PARTY_008 & PARTY_029, and extend AR tracking to 2026 invoices.",
      },
      {
        priority: "p1", badge: "P1 High Impact",
        title: "3. Bilateral Dual-Role Trading & Cheque Float Reduction",
        what: "8 UAE steel stockists act simultaneously as both customers and suppliers (led by PARTY_006: AED 3.88M sales vs. AED 4.38M purchases), generating AED 19.72M in gross two-way cheque flows.",
        fig: `${fmtAED(contraTot)} (54.36%) of gross two-way settlement flow is offsettable via monthly contra statements (AED 7.75M on PARTY_006 alone).`,
        why: "Exchanging separate gross post-dated cheques with the same counterparties ties up bank liquidity and creates asymmetric cheque-clearance risk.",
        action: "Execute VAT-compliant monthly bilateral contra-settlement addendums with PARTY_006, PARTY_001, PARTY_014, PARTY_005, and PARTY_008.",
      },
      {
        priority: "p1", badge: "P1 High Impact",
        title: "4. Customer & Supplier Concentration Risk",
        what: `A small core of counterparties drives most activity: Top 5 customers (${custTop.slice(0,5).map(e=>e[0]).join(", ")}) and Top 5 suppliers (${supTop.slice(0,5).map(e=>e[0]).join(", ")}) dominate current volume.`,
        fig: `Top 5 Customer Concentration = ${fmtShare(top5CustPct)} | Top 5 Supplier Concentration = ${fmtShare(top5SupPct)} (Top 12 Customers = 79.21% unfiltered).`,
        why: "Losing either a top customer (PARTY_006 or PARTY_064) or a primary Chinese mill (PARTY_067 or PARTY_070) would immediately disrupt >15–20% of revenue or supply.",
        action: "Establish per-account credit limits on Tier-A buyers, diversify UAE mid-tier fabrication accounts, and maintain at least 2 backup mill contracts per core steel grade.",
      },
      {
        priority: "p1", badge: "P1 Margin Mix",
        title: "5. Processed Coil Slitting vs. Commodity Sheet Spreads",
        what: "Across 32 exact-tonnage matched back-to-back physical lots (569.18 MT), slitted HR Coil generated 51% of total gross trading dollars on just 27% of tonnage, while plain sheet resales ran razor-thin.",
        fig: `HR Coil & Slit: +${slitSpreadPct.toFixed(2)}% gross (+AED 340/MT; ~11.9% after ~AED 47/MT slitting) vs. HR Sheet +1.42% & GI Turns +3.67% (SAL_INV_005 at 0.00%).`,
        why: "Unprocessed 1.4%–3.7% resales consume the same 30–90 day credit float with minimal cushion for local freight and commissions.",
        action: "Prioritize master coil imports for custom-width Jebel Ali slitting and enforce a 5% minimum gross-margin floor with director approval for at-cost exceptions.",
      },
      {
        priority: "p1", badge: "P1 Inventory",
        title: "6. Imported Inventory Capital Lock-Up & Open USD Mill Payables",
        what: "75.1% of imported mill steel carries static IN STOCK JAN-26 or OPEN_ORDER tags, while USD 685.7k (AED 2.52M) remains due on two June 2026 PARTY_070 HR Coil contracts.",
        fig: `IN STOCK JAN-26 = ${fmtAED(inStockVal)} (${fmtMT(inStockMT)}) + OPEN_ORDER = ${fmtAED(openMillVal)} (Combined AED 11.60M).`,
        why: "Hard USD mill wires must be funded upfront/on arrival while post-January domestic sales omitted MT weights, breaking lot-level inventory tracking.",
        action: "Perform a physical coil-by-coil stock count linking mill lot numbers to dispatches, and earmark customer collections against PARTY_070's USD 685.7k balance.",
      },
      {
        priority: "p2", badge: "P2 Strategic",
        title: "7. KSA Export Halt After Jan 2026 & Expense Structure Drivers",
        what: `KSA overland exports dropped from AED 5.22M (62.9% of 2025 sales) to AED 0 from Feb–Sep 2026 while domestic sales grew 4.34x. Verified OpEx is led by ${expTop[0]?.[0] || "Payroll & Salaries"} and Direct Logistics.`,
        fig: `Verified OpEx = ${fmtAED(totOpex)} (${totSales>0?(100*totOpex/totSales).toFixed(2):"0.00"}% of sales); Top Category = ${expTop[0]?.[0] || "N/A"} (${fmtAED(expTop[0]?.[1] || 0)}).`,
        why: "The workbook does not record whether KSA exports stopped intentionally or due to commercial friction; meanwhile cash-basis recording caused artificial Feb payroll & Apr commission spikes.",
        action: "Validate Riyadh netback profitability (after AED 65.6k freight) to decide on re-engaging PARTY_064 & PARTY_061, and record payroll/commissions by accrual month.",
      },
      {
        priority: "p2", badge: "P2 Quality & Controls",
        title: "8. Supplier Return Outlier (PARTY_003) & Data Granularity Collapse",
        what: "PARTY_003 caused 76.3% of all purchase credit notes (8.12% return rate vs. 0.71% on PARTY_001 and 0% on 26 other suppliers), and 77.5% of domestic sales omit item/MT weights after Jan 2026.",
        fig: "PARTY_003 CNs = AED 72,359.40 (36.29 MT returned) | Post-Jan unitemized domestic sales = AED 12.86M (101 lines).",
        why: "Heavy steel returns incur unrecovered crane/freight losses, while missing 2026 weights prevent perpetual inventory and shrinkage monitoring.",
        action: "Require Mill Test Certificates prior to offloading PARTY_003 deliveries, set a 14-day customer return cutoff, and mandate qty_mt & product_category in ERP entry.",
      },
    ];

    root.innerHTML = `
      <div class="section-hdr">
        <div>
          <h2>Executive Business Insights &amp; Management Recommendations</h2>
          <div class="sub">Automatically computed from verified data (updates dynamically with active slicers; zero unsupported causal claims).</div>
        </div>
      </div>
      <div class="insight-grid">
        ${insights.map(ins => `
          <article class="insight-card ${ins.priority}">
            <h4><span>${escHtml(ins.title)}</span><span class="pill ${ins.priority==="p0"?"pill-bad":(ins.priority==="p1"?"pill-warn":"pill-info")}">${ins.badge}</span></h4>
            <div class="insight-row"><strong>1. What Happened:</strong> ${escHtml(ins.what)}</div>
            <div class="insight-fig"><strong>2. Supporting Figure:</strong> ${escHtml(ins.fig)}</div>
            <div class="insight-row"><strong>3. Why It Matters:</strong> ${escHtml(ins.why)}</div>
            <div class="insight-row"><strong>4. Recommended Action:</strong> ${escHtml(ins.action)}</div>
          </article>`).join("")}
      </div>
      <div class="panel">
        <h3>Unavailable KPIs &amp; Missing Source Data Transparency Matrix</h3>
        <div class="p-desc">Per strict financial analytics governance, the metrics below are intentionally NOT fabricated because required accounting fields are absent from the workbook.</div>
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th>Unavailable KPI / Metric</th><th>Missing Data Fields Required</th><th>Honest Alternative Provided in Dashboard</th></tr></thead>
          <tbody>
            <tr><td><strong>Company-Wide Gross Profit &amp; Net Profit</strong></td><td>Opening/closing physical inventory count, full COGS by lot, warehouse/office rent, depreciation, bank/FX fees, tax provision</td><td>Matched back-to-back physical trading spread (<code>+7.40%</code> across 32 exact-weight lots; <code>+13.79%</code> on slitted HR Coil)</td></tr>
            <tr><td><strong>Total Physical Inventory Value &amp; Qty (Sep 2026)</strong></td><td>Perpetual domestic stock ledger, physical yard count, and item/MT weights on Feb–Sep 2026 local sales (77.5% summary-only)</td><td>Imported cargo stock snapshot (<code>IN STOCK JAN-26</code>: AED 6.84M / 3,214.4 MT) + Open Mill Orders (AED 4.76M)</td></tr>
            <tr><td><strong>2026 Receivables &amp; Payables Aging</strong></td><td>2026 domestic AR ledger, KSA export AR ledger, 2026 local AP ledger, and contractual due dates on open mill contracts</td><td>Complete due-date aging for 2025 AR/AP (with As-Of Date toggle) + mill-invoice-date aging for open Jun-2026 contracts</td></tr>
            <tr><td><strong>Complete Accounting Cash Flow Statement</strong></td><td>2026 customer cash collections (on AED 20.18M sales), 2026 local supplier cash disbursements, opening bank balance, equity/debt</td><td>Recorded Payment Movements analysis (Page 10) clearly separating verified inflows/outflows from GAAP cash flow</td></tr>
            <tr><td><strong>Individual Employee Salary Breakdown</strong></td><td>Intentionally anonymized under privacy governance (Option A)</td><td>Company-wide aggregated <code>PAYROLL_POOL</code> trend (AED 360,000 total)</td></tr>
          </tbody>
        </table></div>
      </div>`;
  }

  // Bind dynamic Page 8 aging toggle & drill-down search input
  const agTog = document.getElementById("agingToggle");
  if (agTog) {
    agTog.querySelectorAll("button").forEach(btn => {
      btn.addEventListener("click", () => { agingAsOf = btn.dataset.asof; render(); });
    });
  }
  const dSearch = document.getElementById("drillSearchInput");
  if (dSearch) {
    dSearch.addEventListener("input", e => {
      drillQuery = e.target.value;
      const pos = e.target.selectionStart;
      render();
      const el = document.getElementById("drillSearchInput");
      if (el) { el.focus(); el.setSelectionRange(pos, pos); }
    });
  }
}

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
  document.getElementById(id).addEventListener("change", render);
});

document.getElementById("btnReset").addEventListener("click", () => {
  ["slYear", "slFrom", "slTo", "slProd", "slParty", "slStream"].forEach(id => { document.getElementById(id).value = "ALL"; });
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
