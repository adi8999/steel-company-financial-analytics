"""
Phase 7B - Generate Self-Contained 6-Page Interactive Power BI Preview (`dashboard/interactive_powerbi_preview.html`)
=====================================================================================================================
Embeds the verified 7-table Power BI Star-Schema records as compact JSON inside a zero-dependency
(100% offline HTML5 + CSS Grid + Vanilla JS SVG chart engine) interactive dashboard implementing all
6 required Power BI pages and interactive cross-filtering slicers (Year, Month Range, Product Category,
Counterparty, and Transaction Type).

Run from project root:
    python3 scripts/07b_build_interactive_dashboard_preview.py
"""

import json
from pathlib import Path
import pandas as pd

PBI_DIR = Path("dashboard/powerbi_model")
OUT_HTML = Path("dashboard/interactive_powerbi_preview.html")


def df_to_records(csv_name: str) -> list[dict]:
    df = pd.read_csv(PBI_DIR / csv_name)
    df = df.where(pd.notna(df), None)
    return df.to_dict(orient="records")


def main() -> None:
    payload = {
        "parties": df_to_records("dim_counterparty.csv"),
        "products": df_to_records("dim_product_category.csv"),
        "sales": df_to_records("fact_sales_unified.csv"),
        "proc": df_to_records("fact_procurement_unified.csv"),
        "exp": df_to_records("fact_expenses_unified.csv"),
        "pay": df_to_records("fact_payments_and_balances.csv"),
    }
    json_str = json.dumps(payload, separators=(",", ":"))

    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Steel Company Financial & Operational Analytics — Interactive 6-Page Power BI Preview</title>
<style>
  :root {
    --bg: #F1F5F9; --card: #FFFFFF; --navy: #0F172A; --slate: #475569;
    --muted: #94A3B8; --border: #E2E8F0; --blue: #0284C7; --teal: #0D9488;
    --indigo: #4F46E5; --amber: #D97706; --crimson: #DC2626; --emerald: #059669;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif; background: var(--bg); color: var(--navy); }
  header { background: var(--navy); color: #fff; padding: 14px 22px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
  header h1 { font-size: 17px; font-weight: 600; letter-spacing: 0.2px; }
  header .sub { font-size: 12px; color: #CBD5E1; margin-top: 2px; }
  .badge { background: rgba(14,165,233,0.2); border: 1px solid #38BDF8; color: #E0F2FE; padding: 4px 10px; border-radius: 999px; font-size: 11.5px; }
  nav.tabs { background: #1E293B; display: flex; flex-wrap: wrap; padding: 0 18px; gap: 4px; border-bottom: 2px solid #0284C7; }
  nav.tabs button { background: transparent; color: #CBD5E1; border: none; padding: 11px 15px; font-size: 12.5px; font-weight: 600; cursor: pointer; border-bottom: 3px solid transparent; transition: 0.15s; }
  nav.tabs button:hover { color: #fff; background: rgba(255,255,255,0.05); }
  nav.tabs button.active { color: #fff; border-bottom-color: #38BDF8; background: rgba(2,132,199,0.18); }
  .slicers { background: #fff; border-bottom: 1px solid var(--border); padding: 10px 22px; display: flex; flex-wrap: wrap; gap: 12px; align-items: flex-end; }
  .slicer { display: flex; flex-direction: column; gap: 3px; min-width: 145px; flex: 1; }
  .slicer label { font-size: 10.5px; font-weight: 700; text-transform: uppercase; color: var(--slate); letter-spacing: 0.4px; }
  .slicer select { padding: 6px 8px; border: 1px solid #CBD5E1; border-radius: 6px; font-size: 12px; color: var(--navy); background: #F8FAFC; }
  .btn-reset { padding: 7px 13px; background: var(--navy); color: #fff; border: none; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer; }
  .btn-reset:hover { background: var(--blue); }
  .guardrail { background: #FFFBEB; border-bottom: 1px solid #FDE68A; color: #92400E; padding: 7px 22px; font-size: 11.5px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }
  main { padding: 16px 22px 28px; max-width: 1480px; margin: 0 auto; }
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(205px, 1fr)); gap: 12px; margin-bottom: 16px; }
  .kpi { background: var(--card); border: 1px solid var(--border); border-left: 4px solid var(--blue); border-radius: 8px; padding: 12px 14px; }
  .kpi.teal { border-left-color: var(--teal); }
  .kpi.indigo { border-left-color: var(--indigo); }
  .kpi.amber { border-left-color: var(--amber); }
  .kpi.crimson { border-left-color: var(--crimson); }
  .kpi.emerald { border-left-color: var(--emerald); }
  .kpi .lbl { font-size: 11px; font-weight: 600; color: var(--slate); text-transform: uppercase; }
  .kpi .val { font-size: 21px; font-weight: 700; margin: 5px 0 3px; color: var(--navy); }
  .kpi .note { font-size: 11px; color: var(--slate); }
  .grid-2 { display: grid; grid-template-columns: 1.35fr 1fr; gap: 14px; margin-bottom: 14px; }
  .grid-2-eq { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 14px; }
  @media (max-width: 980px) { .grid-2, .grid-2-eq { grid-template-columns: 1fr; } }
  .panel { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; overflow: hidden; }
  .panel h3 { font-size: 13px; font-weight: 700; color: var(--navy); margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }
  .panel h3 span { font-size: 11px; font-weight: 500; color: var(--slate); }
  table.tbl { width: 100%; border-collapse: collapse; font-size: 11.8px; }
  table.tbl th { text-align: left; background: #F8FAFC; color: var(--slate); padding: 7px 8px; border-bottom: 2px solid var(--border); font-weight: 700; }
  table.tbl td { padding: 6px 8px; border-bottom: 1px solid #F1F5F9; }
  table.tbl td.num, table.tbl th.num { text-align: right; font-variant-numeric: tabular-nums; }
  .bar-row { display: flex; align-items: center; gap: 8px; margin-bottom: 7px; font-size: 11.5px; }
  .bar-lbl { width: 185px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--navy); font-weight: 500; }
  .bar-track { flex: 1; background: #F1F5F9; height: 15px; border-radius: 4px; overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 4px; }
  .bar-val { width: 115px; text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; color: var(--navy); }
  .pill { display: inline-block; padding: 1.5px 7px; border-radius: 999px; font-size: 10px; font-weight: 700; }
  .pill-dual { background: #EEF2FF; color: #4338CA; }
  .pill-warn { background: #FEF3C7; color: #B45309; }
  .pill-ok { background: #D1FAE5; color: #047857; }
  .svg-wrap { width: 100%; overflow-x: auto; }
</style>
</head>
<body>
<header>
  <div>
    <h1>End-to-End Steel Company Business &amp; Financial Performance Analytics</h1>
    <div class="sub">Interactive 6-Page Power BI Star-Schema Dashboard Preview &bull; Anonymized Portfolio Edition (Mar 2025 &ndash; Sep 15, 2026)</div>
  </div>
  <div class="badge">1 USD = 3.6725 AED Official Peg &bull; Zero-PII Verified</div>
</header>

<nav class="tabs" id="pageTabs">
  <button class="active" data-page="1">1. Executive Overview</button>
  <button data-page="2">2. Sales Analysis</button>
  <button data-page="3">3. Purchase &amp; Supplier Analysis</button>
  <button data-page="4">4. Expense Analysis</button>
  <button data-page="5">5. Import &amp; Export Analysis</button>
  <button data-page="6">6. Payment Analysis</button>
</nav>

<section class="slicers">
  <div class="slicer">
    <label>Year</label>
    <select id="slYear"><option value="ALL">All Years (2025–2026)</option><option value="2025">2025</option><option value="2026">2026 YTD (to Sep 15)</option></select>
  </div>
  <div class="slicer">
    <label>Month (YYYY-MM)</label>
    <select id="slMonth"><option value="ALL">All Months</option></select>
  </div>
  <div class="slicer">
    <label>Product Category</label>
    <select id="slProd"><option value="ALL">All Steel &amp; Service Categories</option></select>
  </div>
  <div class="slicer">
    <label>Counterparty (Customer / Supplier)</label>
    <select id="slParty"><option value="ALL">All Counterparties (PARTY_xxx)</option></select>
  </div>
  <div class="slicer">
    <label>Channel / Transaction Stream</label>
    <select id="slStream">
      <option value="ALL">All Transaction Streams</option>
      <option value="UAE Domestic">UAE Domestic (Sales/Purchases)</option>
      <option value="KSA Export">KSA Overland Export (0% VAT)</option>
      <option value="Overseas Direct Import">Overseas Direct Mill Import (USD)</option>
      <option value="Domestic Delivery Note (Uninvoiced)">Uninvoiced Delivery Notes Only</option>
    </select>
  </div>
  <button class="btn-reset" id="btnReset">Reset Slicers</button>
</section>

<div class="guardrail">
  <span><strong>Accounting Scope Guardrail:</strong> Sales &minus; Purchases is NOT reported as Profit (AED 11.60M / 75.1% of imported mill steel remained in Jan-26 Stock or Jun-26 Open Orders; rent &amp; depreciation unrecorded).</span>
  <span><strong>Cutoff &amp; Privacy:</strong> 2026-09 is a 15-day partial month (ended 2026-09-15) &bull; Payroll strictly aggregated as <code>PAYROLL_POOL</code>.</span>
</div>

<main id="viewRoot"></main>

<script>
const DATA = """ + json_str + """;

const partyMap = {};
DATA.parties.forEach(p => { partyMap[p.party_id] = p; });

let activePage = 1;
const fmtAED = v => "AED " + Number(v || 0).toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const fmtShort = v => {
  const n = Number(v || 0), a = Math.abs(n), s = n < 0 ? "-" : "";
  if (a >= 1e6) return s + "AED " + (a/1e6).toFixed(2) + "M";
  if (a >= 1e3) return s + "AED " + (a/1e3).toFixed(1) + "k";
  return s + "AED " + a.toFixed(0);
};
const fmtMT = v => Number(v || 0).toLocaleString("en-US", {minimumFractionDigits: 1, maximumFractionDigits: 1}) + " MT";
const ymOf = d => (d || "").slice(0, 7);
const yrOf = d => (d || "").slice(0, 4);

function initSlicers() {
  const months = new Set();
  [...DATA.sales, ...DATA.proc, ...DATA.exp, ...DATA.pay].forEach(r => { if (r.txn_date) months.add(ymOf(r.txn_date)); });
  const slM = document.getElementById("slMonth");
  [...months].sort().forEach(m => {
    const o = document.createElement("option");
    o.value = m; o.textContent = m === "2026-09" ? "2026-09 (Partial: 15d)" : m;
    slM.appendChild(o);
  });
  const slPr = document.getElementById("slProd");
  DATA.products.forEach(p => {
    const o = document.createElement("option");
    o.value = p.product_category; o.textContent = p.product_category;
    slPr.appendChild(o);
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
    ym: document.getElementById("slMonth").value,
    prod: document.getElementById("slProd").value,
    party: document.getElementById("slParty").value,
    stream: document.getElementById("slStream").value,
  };
}

function filterRows() {
  const f = getFilters();
  const matchDateParty = r =>
    (f.yr === "ALL" || yrOf(r.txn_date) === f.yr) &&
    (f.ym === "ALL" || ymOf(r.txn_date) === f.ym) &&
    (f.party === "ALL" || r.party_id === f.party);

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

function sumBy(arr, key) { return arr.reduce((acc, r) => acc + (Number(r[key]) || 0), 0); }
function groupSum(arr, keyFn, valKey) {
  const m = {};
  arr.forEach(r => { const k = keyFn(r); m[k] = (m[k] || 0) + (Number(r[valKey]) || 0); });
  return Object.entries(m).sort((a, b) => b[1] - a[1]);
}

function renderHBarList(entries, color, maxItems = 10, fmtFn = fmtShort) {
  const slice = entries.slice(0, maxItems);
  if (!slice.length) return "<div style='color:#64748B;font-size:12px;padding:12px 0;'>No matching records for active slicer selection.</div>";
  const maxV = Math.max(...slice.map(e => Math.abs(e[1])), 1);
  return slice.map(([lbl, val]) => {
    const w = Math.max(2, Math.round(100 * Math.abs(val) / maxV));
    const c = val < 0 ? "#DC2626" : color;
    return `<div class="bar-row">
      <div class="bar-lbl" title="${lbl}">${lbl}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${w}%;background:${c};"></div></div>
      <div class="bar-val">${fmtFn(val)}</div>
    </div>`;
  }).join("");
}

function renderMonthlySvg(monthKeys, seriesList, height = 225) {
  if (!monthKeys.length) return "<div style='color:#64748B;font-size:12px;'>No monthly trend data for current filter.</div>";
  const W = Math.max(560, monthKeys.length * 42 + 70), H = height, padL = 58, padB = 46, padT = 16, padR = 16;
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
    seriesList.forEach(sr => {
      const val = Math.max(0, sr.values[idx] || 0);
      const bh = (val / maxY) * plotH;
      if (bh > 0.4) {
        svg += `<rect x="${cx - bw/2}" y="${yCursor - bh}" width="${bw}" height="${bh}" fill="${sr.color}" rx="1.5"><title>${m} • ${sr.label}: ${fmtAED(val)}</title></rect>`;
        yCursor -= bh;
      }
    });
    const lbl = m === "2026-09" ? "2026-09*" : m;
    svg += `<text x="${cx}" y="${padT + plotH + 13}" transform="rotate(-35 ${cx} ${padT + plotH + 13})" text-anchor="end" font-size="9.5" fill="#334155">${lbl}</text>`;
  });
  svg += `</svg></div><div style="display:flex;gap:14px;flex-wrap:wrap;margin-top:6px;font-size:11px;color:#475569;">` +
    seriesList.map(sr => `<span><span style="display:inline-block;width:10px;height:10px;background:${sr.color};border-radius:2px;margin-right:5px;"></span>${sr.label}</span>`).join("") +
    `<span>(*2026-09 = 15-day partial month)</span></div>`;
  return svg;
}

function render() {
  const { sales, proc, exp, pay } = filterRows();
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

  // Helper monthly union
  const monthsOf = (...arrs) => [...new Set(arrs.flat().map(r => ymOf(r.txn_date)).filter(Boolean))].sort();

  if (activePage === 1) {
    const mKeys = monthsOf(sales);
    const sInv = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "UAE Domestic" && r.transaction_type !== "Domestic Delivery Note (Uninvoiced)"), "net_revenue_aed"));
    const sDn  = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.transaction_type === "Domestic Delivery Note (Uninvoiced)"), "net_revenue_aed"));
    const sExp = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "KSA Export"), "net_revenue_aed"));

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi"><div class="lbl">Total Net Sales</div><div class="val">${fmtShort(totSales)}</div><div class="note">${fmtAED(totSales)} (Excl. VAT)</div></div>
        <div class="kpi indigo"><div class="lbl">Total Steel Procurement</div><div class="val">${fmtShort(totProc)}</div><div class="note">UAE ${fmtShort(domProc)} + Import ${fmtShort(impProcAED)}</div></div>
        <div class="kpi teal"><div class="lbl">Total Verified OpEx</div><div class="val">${fmtShort(totOpex)}</div><div class="note">${totSales > 0 ? (100*totOpex/totSales).toFixed(2) : "0.00"}% of Net Sales (Excl. Cargo Base/CapEx)</div></div>
        <div class="kpi emerald"><div class="lbl">Payments Received (2025 AR)</div><div class="val">${fmtShort(payRecv)}</div><div class="note">Cash-posted 2025 local receipts</div></div>
        <div class="kpi amber"><div class="lbl">Outstanding 2025 AR</div><div class="val">${fmtShort(outAR)}</div><div class="note">Includes AED 949.4k STATUS=1 posting backlog</div></div>
        <div class="kpi crimson"><div class="lbl">Outstanding Payables</div><div class="val">${fmtShort(outAP)}</div><div class="note">2025 Domestic AP + Open Import Mill USD</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Net Revenue Trend by Billing Stream <span>Stacked AED</span></h3>
          ${renderMonthlySvg(mKeys, [
            {label: "UAE Tax Invoices (Net of CN)", color: "#0284C7", values: sInv},
            {label: "UAE Delivery Notes (Uninvoiced)", color: "#D97706", values: sDn},
            {label: "KSA Overland Exports (0% VAT)", color: "#0D9488", values: sExp},
          ])}
        </div>
        <div class="panel">
          <h3>Top 8 Revenue Customers <span>Anonymized Portfolio View</span></h3>
          ${renderHBarList(groupSum(sales, r => r.party_id, "net_revenue_aed"), "#0284C7", 8)}
        </div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Top 8 Steel Suppliers (UAE Stockists &amp; Overseas Mills) <span>Net AED</span></h3>
          ${renderHBarList(groupSum(proc, r => r.party_id, "net_purchases_aed"), "#4F46E5", 8)}
        </div>
        <div class="panel">
          <h3>Verified Operating Expenses by Category <span>Total = ${fmtShort(totOpex)}</span></h3>
          ${renderHBarList(groupSum(exp.filter(r => r.verified_opex_aed > 0), r => r.expense_category, "verified_opex_aed"), "#0D9488", 8)}
        </div>
      </div>`;
  } else if (activePage === 2) {
    const mKeys = monthsOf(sales);
    const sDom = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "UAE Domestic"), "net_revenue_aed"));
    const sExp = mKeys.map(m => sumBy(sales.filter(r => ymOf(r.txn_date) === m && r.sales_channel === "KSA Export"), "net_revenue_aed"));
    const wtRows = sales.filter(r => (Number(r.qty_mt) || 0) > 0);
    const avgPriceMT = sumBy(wtRows, "qty_mt") > 0 ? sumBy(wtRows, "net_revenue_aed") / sumBy(wtRows, "qty_mt") : 0;
    const custEntries = groupSum(sales, r => r.party_id, "net_revenue_aed").filter(e => e[1] > 0);
    let cum = 0;
    const custRowsHtml = custEntries.slice(0, 12).map(([pid, val], i) => {
      cum += val;
      const p = partyMap[pid] || {};
      const sh = totSales > 0 ? (100 * val / totSales).toFixed(2) : "0.00";
      const csh = totSales > 0 ? (100 * cum / totSales).toFixed(2) : "0.00";
      return `<tr><td>#${i+1}</td><td><strong>${pid}</strong></td><td>${p.uae_emirate || p.country || ""}</td>
        <td>${p.is_dual_role_trader ? '<span class="pill pill-dual">Dual-Role</span>' : 'Customer'}</td>
        <td class="num">${fmtAED(val)}</td><td class="num">${sh}%</td><td class="num">${csh}%</td></tr>`;
    }).join("");

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi"><div class="lbl">UAE Tax Invoices</div><div class="val">${fmtShort(domInvSales)}</div><div class="note">Formal 5% VAT Tax Invoices</div></div>
        <div class="kpi amber"><div class="lbl">Uninvoiced Delivery Notes</div><div class="val">${fmtShort(domDnSales)}</div><div class="note">Aug–Sep 2026 dispatches awaiting Tax Inv</div></div>
        <div class="kpi crimson"><div class="lbl">Customer Credit Notes</div><div class="val">${fmtShort(domCnSales)}</div><div class="note">Jul 2026 returns (INV/045, 055, 082)</div></div>
        <div class="kpi teal"><div class="lbl">KSA Export Revenue</div><div class="val">${fmtShort(expSales)}</div><div class="note">Zero-rated overland shipments to Riyadh</div></div>
        <div class="kpi emerald"><div class="lbl">Realized Price (Itemized)</div><div class="val">AED ${avgPriceMT.toFixed(0)}/MT</div><div class="note">Across ${fmtMT(sumBy(wtRows, "qty_mt"))} itemized tonnage</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Sales by Month (Domestic Net vs. KSA Export) <span>May 2025 – Sep 15, 2026</span></h3>
          ${renderMonthlySvg(mKeys, [
            {label: "UAE Domestic Net Revenue", color: "#0284C7", values: sDom},
            {label: "KSA Overland Export Revenue", color: "#0D9488", values: sExp},
          ])}
        </div>
        <div class="panel">
          <h3>Sales by Product Category <span>Includes Feb–Sep 26 Invoice Summary Bucket</span></h3>
          ${renderHBarList(groupSum(sales, r => r.product_category, "net_revenue_aed"), "#0284C7", 10)}
        </div>
      </div>
      <div class="panel">
        <h3>Top-Performing Customers &amp; Cumulative 80/20 Pareto Share <span>Top 12 = 79.21% Unfiltered</span></h3>
        <table class="tbl">
          <thead><tr><th>Rank</th><th>Customer ID</th><th>Region</th><th>Role</th><th class="num">Net Revenue</th><th class="num">Share %</th><th class="num">Cumulative %</th></tr></thead>
          <tbody>${custRowsHtml}</tbody>
        </table>
      </div>`;
  } else if (activePage === 3) {
    const mKeys = monthsOf(proc);
    const pDom = mKeys.map(m => sumBy(proc.filter(r => ymOf(r.txn_date) === m && r.procurement_channel === "Domestic Stockist (UAE)"), "net_purchases_aed"));
    const pImp = mKeys.map(m => sumBy(proc.filter(r => ymOf(r.txn_date) === m && r.procurement_channel === "Overseas Direct Import"), "net_purchases_aed"));
    const supEntries = groupSum(proc, r => r.party_id, "net_purchases_aed");
    const supTable = supEntries.slice(0, 12).map(([pid, netV], i) => {
      const pRows = proc.filter(r => r.party_id === pid);
      const cnV = Math.abs(sumBy(pRows.filter(r => r.net_purchases_aed < 0), "net_purchases_aed"));
      const docs = new Set(pRows.filter(r => r.net_purchases_aed > 0).map(r => r.document_no)).size;
      const mt = sumBy(pRows, "qty_mt");
      const p = partyMap[pid] || {};
      const ch = pRows[0] ? pRows[0].procurement_channel : "";
      return `<tr><td>#${i+1}</td><td><strong>${pid}</strong></td><td>${ch}</td><td>${p.uae_emirate || p.country || ""}</td>
        <td class="num">${docs}</td><td class="num">${fmtMT(mt)}</td><td class="num">${fmtAED(cnV)}</td><td class="num">${fmtAED(netV)}</td></tr>`;
    }).join("");

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi indigo"><div class="lbl">Total Steel Procurement</div><div class="val">${fmtShort(totProc)}</div><div class="note">Combined UAE + Overseas (@ 3.6725 peg)</div></div>
        <div class="kpi"><div class="lbl">Net UAE Stockist Purchases</div><div class="val">${fmtShort(domProc)}</div><div class="note">Net of AED 94.8k CN PARTY returns</div></div>
        <div class="kpi teal"><div class="lbl">Overseas Mill Imports</div><div class="val">$${(impProcUSD/1e6).toFixed(2)}M</div><div class="note">${fmtShort(impProcAED)} across 7,539.5 MT</div></div>
        <div class="kpi amber"><div class="lbl">Known Procured Weight</div><div class="val">${fmtMT(sumBy(proc, "qty_mt"))}</div><div class="note">Feb–Sep 2026 local bills omit weight</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Purchase Trends: UAE Stockists vs. Overseas Direct Mills <span>AED</span></h3>
          ${renderMonthlySvg(mKeys, [
            {label: "UAE Domestic Stockists (Net)", color: "#4F46E5", values: pDom},
            {label: "Overseas Mill Shipments (AED Peg)", color: "#0D9488", values: pImp},
          ])}
        </div>
        <div class="panel">
          <h3>Purchases by Steel Product Category <span>AED</span></h3>
          ${renderHBarList(groupSum(proc, r => r.product_category, "net_purchases_aed"), "#4F46E5", 10)}
        </div>
      </div>
      <div class="panel">
        <h3>Supplier Performance Scorecard (Top 12 Steel Suppliers)</h3>
        <table class="tbl">
          <thead><tr><th>Rank</th><th>Supplier ID</th><th>Channel</th><th>Origin</th><th class="num">Bills / Ships</th><th class="num">Known MT</th><th class="num">CN Returns</th><th class="num">Net Spend (AED)</th></tr></thead>
          <tbody>${supTable}</tbody>
        </table>
      </div>`;
  } else if (activePage === 4) {
    const mKeys = monthsOf(exp);
    const ePay = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.expense_category === "Payroll & Salaries"), "verified_opex_aed"));
    const eLog = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.cost_pool === "Direct Logistics, Slitting & Clearing"), "verified_opex_aed"));
    const eCom = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.expense_category === "Sales Commissions"), "verified_opex_aed"));
    const eAdm = mKeys.map(m => sumBy(exp.filter(r => ymOf(r.txn_date) === m && r.cost_pool === "SG&A, Payroll & Commissions" && !["Payroll & Salaries","Sales Commissions"].includes(r.expense_category)), "verified_opex_aed"));
    const exclCargo = sumBy(exp, "passthrough_cargo_base_aed");
    const exclCapex = sumBy(exp, "capex_fixed_asset_aed");

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi teal"><div class="lbl">Total Verified OpEx</div><div class="val">${fmtShort(totOpex)}</div><div class="note">3.85% of Net Sales (Tracked Cash/AP OpEx)</div></div>
        <div class="kpi indigo"><div class="lbl">Aggregated Payroll Pool</div><div class="val">${fmtShort(payrollOpex)}</div><div class="note">40.2% of OpEx (Individual salaries protected)</div></div>
        <div class="kpi"><div class="lbl">Direct Logistics &amp; Slitting</div><div class="val">${fmtShort(directLogOpex)}</div><div class="note">Freight, slitting, duty &amp; ~1.72% clearing fee</div></div>
        <div class="kpi amber"><div class="lbl">Sales Commissions</div><div class="val">${fmtShort(commOpex)}</div><div class="note">Concentrated in Apr &amp; Aug 2026</div></div>
        <div class="kpi crimson"><div class="lbl">Excluded Non-OpEx Items</div><div class="val">${fmtShort(exclCargo + exclCapex)}</div><div class="note">Cargo Base ${fmtShort(exclCargo)} + Truck CapEx ${fmtShort(exclCapex)}</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Operating Expense &amp; Aggregated Salary Trend <span>Privacy-Safe Option A</span></h3>
          ${renderMonthlySvg(mKeys, [
            {label: "Aggregated Payroll & Salaries", color: "#4F46E5", values: ePay},
            {label: "Direct Logistics, Slitting & Clearing", color: "#0D9488", values: eLog},
            {label: "Sales Commissions", color: "#D97706", values: eCom},
            {label: "Admin, Visa, License & PRO", color: "#64748B", values: eAdm},
          ])}
        </div>
        <div class="panel">
          <h3>Verified Operating Expenses by Category <span>Excludes Pass-Through &amp; CapEx</span></h3>
          ${renderHBarList(groupSum(exp.filter(r => r.verified_opex_aed > 0), r => r.expense_category, "verified_opex_aed"), "#0D9488", 10)}
        </div>
      </div>`;
  } else if (activePage === 5) {
    const impRows = proc.filter(r => r.procurement_channel === "Overseas Direct Import");
    const expRows = sales.filter(r => r.sales_channel === "KSA Export");
    const mKeys = monthsOf(impRows, expRows);
    const mImp = mKeys.map(m => sumBy(impRows.filter(r => ymOf(r.txn_date) === m), "net_purchases_aed"));
    const mExp = mKeys.map(m => sumBy(expRows.filter(r => ymOf(r.txn_date) === m), "net_revenue_aed"));
    const unsoldAED = sumBy(impRows.filter(r => ["IN STOCK JAN-26", "OPEN_ORDER"].includes(r.stock_disposition)), "net_purchases_aed");

    root.innerHTML = `
      <div class="kpi-grid">
        <div class="kpi teal"><div class="lbl">Overseas Import CIF Value</div><div class="val">$${(impProcUSD/1e6).toFixed(2)}M</div><div class="note">${fmtAED(impProcAED)} (${fmtMT(sumBy(impRows, "qty_mt"))})</div></div>
        <div class="kpi"><div class="lbl">KSA Overland Export Value</div><div class="val">${fmtShort(expSales)}</div><div class="note">${fmtAED(expSales)} (${fmtMT(sumBy(expRows, "qty_mt"))})</div></div>
        <div class="kpi amber"><div class="lbl">Unsold / Open Import Stock</div><div class="val">${fmtShort(unsoldAED)}</div><div class="note">75.1% of imports in Jan-26 Stock or Jun-26 Open Orders</div></div>
        <div class="kpi emerald"><div class="lbl">Trade Routes</div><div class="val">China/India &rarr; KSA</div><div class="note">16 China + 1 India ships | 63 Riyadh export invoices</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Cross-Border Trade: Mill Imports (AED Peg) vs. Riyadh Exports</h3>
          ${renderMonthlySvg(mKeys, [
            {label: "Overseas Mill Imports (AED @ 3.6725)", color: "#4F46E5", values: mImp},
            {label: "KSA Overland Exports (AED, 0% VAT)", color: "#0D9488", values: mExp},
          ])}
        </div>
        <div class="panel">
          <h3>Import Stock Disposition &amp; Origin Breakdown <span>Why Sales &minus; Purchases &ne; Profit</span></h3>
          ${renderHBarList(groupSum(impRows, r => r.origin_country + " • " + r.stock_disposition, "net_purchases_aed"), "#0284C7", 8)}
          <h3 style="margin-top:16px;">Export Revenue by Riyadh Customer (KSA)</h3>
          ${renderHBarList(groupSum(expRows, r => r.party_id + " (" + r.destination_region + ")", "net_revenue_aed"), "#0D9488", 6)}
        </div>
      </div>`;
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
        <div class="kpi amber"><div class="lbl">Unposted 2025 AR Balance</div><div class="val">${fmtShort(outAR)}</div><div class="note">AED 949.4k Marked Paid + 468.5k PDC + 450.8k True Open</div></div>
        <div class="kpi crimson"><div class="lbl">Outstanding Payables</div><div class="val">${fmtShort(outAP)}</div><div class="note">AED 1.14M 2025 AP + AED 2.52M Open Import Mill</div></div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h3>Monthly Cash Settlement Timeline: Tracked Receipts vs. Disbursements</h3>
          ${renderMonthlySvg(mKeys, [
            {label: "Customer Payments Received (2025 AR)", color: "#059669", values: mIn},
            {label: "Payments Made (AP + Mill USD Wires + SG&A)", color: "#4F46E5", values: mOut},
          ])}
        </div>
        <div class="panel">
          <h3>Payments Made by Settlement Method <span>AED</span></h3>
          ${renderHBarList(groupSum(pay.filter(r => r.payments_made_aed > 0), r => r.payment_method, "payments_made_aed"), "#4F46E5", 8)}
        </div>
      </div>
      <div class="grid-2-eq">
        <div class="panel">
          <h3>Unposted 2025 Customer Receivables (PARTY_014 Netted to AED 0)</h3>
          ${renderHBarList(arOpenByCust, "#D97706", 8)}
        </div>
        <div class="panel">
          <h3>Outstanding Supplier Payables (2025 Domestic AP + Open Mill Contracts)</h3>
          ${renderHBarList(apOpenBySup, "#DC2626", 8)}
        </div>
      </div>`;
  }
}

document.querySelectorAll("#pageTabs button").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#pageTabs button").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activePage = Number(btn.dataset.page);
    render();
  });
});
["slYear", "slMonth", "slProd", "slParty", "slStream"].forEach(id => {
  document.getElementById(id).addEventListener("change", render);
});
document.getElementById("btnReset").addEventListener("click", () => {
  ["slYear", "slMonth", "slProd", "slParty", "slStream"].forEach(id => { document.getElementById(id).value = "ALL"; });
  render();
});

initSlicers();
render();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"[OK] Generated self-contained 6-page interactive HTML dashboard preview -> {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
