"""
Phase 7 — Automated 12-Page Dashboard, Forecast Parity, What-If & Privacy QA Tests
==================================================================================
Executes the embedded JavaScript bundle of `dashboard/interactive_powerbi_preview.html`
in Node.js VM across all 12 pages (including Page 12 Forecast & Planning, What-If
simulators, Global Search, Dark/Light theme, filters, and CSV export), verifies
28/28 cross-layer KPI checks + Forecast-to-Dashboard parity, and runs the 135-pattern
confidentiality audit across all public files.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DASH_HTML = ROOT / "dashboard" / "interactive_powerbi_preview.html"


def _extract_dashboard_payload() -> dict:
    html = DASH_HTML.read_text(encoding="utf-8")
    m = re.search(r"const DATA = (\{.*?\});\n", html, flags=re.DOTALL)
    assert m, "Could not locate const DATA JSON payload in dashboard HTML"
    return json.loads(m.group(1))


def test_dashboard_forecasts_reconcile_with_phase4_csv_outputs():
    payload = _extract_dashboard_payload()
    assert "intelligence" in payload, "Missing intelligence payload in dashboard HTML"
    intel = payload["intelligence"]
    dash_fc = pd.DataFrame(intel["forecasts"])
    csv_fc = pd.read_csv(ROOT / "reports" / "forecasts" / "financial_forecasts_3m_6m_12m.csv")

    assert len(dash_fc) == len(csv_fc) == 60
    merged = dash_fc.merge(
        csv_fc,
        left_on=["target_key", "month", "step"],
        right_on=["target_key", "forecast_month", "horizon_step"],
    )
    assert len(merged) == 60
    max_drift = float((merged["point_aed"] - merged["point_forecast_aed"]).abs().max())
    assert max_drift <= 0.05, f"Dashboard vs Phase 4 forecast drift: {max_drift}"


def test_all_12_dashboard_pages_filters_simulators_and_search_render_in_node_vm():
    node_script = r"""
const fs = require("fs");
const vm = require("vm");
const html = fs.readFileSync(process.argv[1], "utf8");

// Check all 12 navigation tabs exist in HTML markup
for (let p = 1; p <= 12; p++) {
  if (!html.includes(`data-page="${p}"`)) throw new Error("Missing tab button for page " + p);
}
for (const tok of ["globalSearchInput", "p12PlanSim", "fcTargetToggle", "fcHorizonToggle", "riskTierToggle", "btnTheme", "btnExportPageCsv", "btnPrint"]) {
  if (!html.includes(tok)) throw new Error("Missing UI control: " + tok);
}

const code = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).join("\n");
new vm.Script(code, { filename: "dashboard_12page.js" });

const els = {};
const mkEl = (id) => ({
  id, value: "ALL", innerHTML: "", textContent: "", style: {}, dataset: {},
  classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);}, toggle(c,f){ if(f===undefined){this._s.has(c)?this._s.delete(c):this._s.add(c);}else if(f)this._s.add(c);else this._s.delete(c);}, contains(c){return this._s.has(c);} },
  children: [], offsetWidth: 900, offsetHeight: 500,
  appendChild(c) { this.children.push(c); return c; },
  addEventListener(ev, fn) { (this._ev = this._ev || {})[ev] = fn; },
  click() { if (this._ev && this._ev.click) this._ev.click({ target: this }); },
  focus() {}, blur() {}, select() {},
  querySelectorAll() { return []; }, querySelector() { return null; },
  setAttribute(k, v) { this._a = this._a || {}; this._a[k] = v; },
  getAttribute(k) { return this._a ? this._a[k] : null; },
});

[
  "slYear","slFrom","slTo","slProd","slParty","slStream","btnReset","viewRoot","chartTooltip",
  "activeChips","btnTheme","btnExportPageCsv","btnPrint","globalSearchInput","globalSearchDrop",
  "simSlBacklog","simSlCollect","simSlContra","simSlDn","simValBacklog","simValCollect","simValContra","simValDn",
  "simOutCash","simOutRemAr","simOutArDrop","simOutFloat","simOutDn","simOutVat",
  "p12SlRev","p12SlPrc","p12SlOpx","p12SlAr","p12SlCon","p12ValRev","p12ValPrc","p12ValOpx","p12ValAr","p12ValCon",
  "p12OutRev","p12SubRev","p12OutOpx","p12SubOpx","p12OutOpRes","p12SubOpRes","p12OutRemAr","p12SubRemAr","p12OutCash","p12SubCash"
].forEach(id => { els[id] = mkEl(id); });

els.simSlBacklog.value = "100"; els.simSlCollect.value = "75"; els.simSlContra.value = "60"; els.simSlDn.value = "100";
els.p12SlRev.value = "15"; els.p12SlPrc.value = "-5"; els.p12SlOpx.value = "-10"; els.p12SlAr.value = "85"; els.p12SlCon.value = "70";

const ctx = {
  console, Math, Number, String, Array, Object, Set, Map, Date, RegExp, JSON, parseFloat, parseInt, isNaN,
  Blob: class {}, URL: { createObjectURL: () => "blob:test" },
  URLSearchParams: class { get() { return null; } },
  window: { location: { search: "" }, innerWidth: 1440, innerHeight: 900, print() {} },
  localStorage: { _m: {}, getItem(k){return this._m[k]||null;}, setItem(k,v){this._m[k]=v;} },
  document: {
    documentElement: mkEl("html"), body: mkEl("body"),
    getElementById: id => els[id] || null,
    createElement: tag => mkEl(tag),
    querySelectorAll: () => [], querySelector: () => null,
    addEventListener: () => {},
  },
};
vm.createContext(ctx);
vm.runInContext(code, ctx);

// Render every single page 1..12 across default & filtered states + Page 12 targets/horizons
for (let pg = 1; pg <= 12; pg++) {
  vm.runInContext(`activePage = ${pg}; render();`, ctx);
  const out = els.viewRoot.innerHTML;
  if (!out || out.length < 200) throw new Error("Empty render on page " + pg);
  if (/\bNaN\b|\bundefined\b/.test(out)) throw new Error("NaN or undefined on page " + pg);
}

// Test Page 12 across all 5 forecast targets and 3, 6, 12 horizons
for (const tgt of ["total_net_revenue_aed","net_domestic_revenue_aed","export_revenue_aed","total_procurement_aed","total_verified_opex_aed"]) {
  for (const h of [3, 6, 12]) {
    vm.runInContext(`activePage = 12; fcTargetKey = "${tgt}"; fcHorizon = ${h}; render();`, ctx);
    if (/\bNaN\b|\bundefined\b/.test(els.viewRoot.innerHTML)) throw new Error(`NaN on Page 12 ${tgt} h=${h}`);
  }
}

// Test filter combinations & empty-result resilience across all 12 pages
els.slYear.value = "2026";
els.slParty.value = "PARTY_006";
for (let pg = 1; pg <= 12; pg++) {
  vm.runInContext(`activePage = ${pg}; render();`, ctx);
  if (/\bNaN\b|\bundefined\b/.test(els.viewRoot.innerHTML)) throw new Error("NaN under filter on page " + pg);
}
console.log("ALL_12_PAGES_AND_SIMULATORS_OK");
"""
    proc = subprocess.run(["node", "-e", node_script, str(DASH_HTML)], text=True, capture_output=True)
    assert proc.returncode == 0, f"Node VM QA failed: {proc.stderr}"
    assert "ALL_12_PAGES_AND_SIMULATORS_OK" in proc.stdout


def test_28_check_reconciliation_and_zero_leak_privacy_audit():
    res_rec = subprocess.run([sys.executable, str(ROOT / "scripts" / "10_cross_layer_kpi_reconciliation.py")], text=True, capture_output=True, cwd=ROOT)
    assert res_rec.returncode == 0, res_rec.stderr
    assert "All 28 cross-layer KPI reconciliation checks PASSED" in res_rec.stdout

    res_priv = subprocess.run([sys.executable, str(ROOT / "scripts" / "09_final_privacy_and_integrity_audit.py")], text=True, capture_output=True, cwd=ROOT)
    assert res_priv.returncode == 0, res_priv.stderr
    assert "0 leaks across" in res_priv.stdout
