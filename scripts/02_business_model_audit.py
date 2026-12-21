"""
Phase 2 - Business Model & Accounting Stream Audit
==================================================
Summarises the workbook's commercial flows, currency boundaries, VAT treatment,
and non-operating items WITHOUT modifying the raw workbook and WITHOUT writing
any confidential party/employee/bank identifiers.

Public-safe output:
    reports/phase2_business_streams_summary.csv

Run from the project root:
    python3 scripts/02_business_model_audit.py
"""

import re
import warnings
from pathlib import Path

import openpyxl
import pandas as pd

warnings.filterwarnings("ignore")

RAW_FILE = Path("data/raw/2-ALL REPORT.xlsx")
OUT_CSV = Path("reports/phase2_business_streams_summary.csv")
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)

# Official UAE Central Bank USD/AED peg (1 USD = 3.6725 AED)
USD_TO_AED_PEG = 3.6725


def extract_commission_from_remark(remark: str) -> float:
    """
    On customs/VAT clearing invoices, REMARKS contains text like:
        'COMMISSION PAID  2537.76' or 'COMMISSION PAID  14,583.45 '
    Returns the numeric commission fee (AED) so we can separate the actual fee
    from the pass-through cargo valuation principal.
    """
    match = re.search(r"COMMISSION\s+PAID\s+([\d,]+(?:\.\d+)?)", remark.upper())
    if not match:
        return 0.0
    return float(match.group(1).replace(",", ""))


def main() -> None:
    wb_f = openpyxl.load_workbook(RAW_FILE, data_only=False)
    wb_v = openpyxl.load_workbook(RAW_FILE, data_only=True)

    summary_rows = []

    # ------------------------------------------------------------------
    # 1. Domestic Sales ('SALSE') split into Tax Invoices, Delivery Notes, Cancelled
    # ------------------------------------------------------------------
    ws = wb_v["SALSE"]
    inv_net = inv_vat = dn_net = dn_vat = 0.0
    inv_cnt = dn_cnt = can_cnt = 0
    for r in range(2, ws.max_row + 1):
        party = ws[f"C{r}"].value
        if not party:
            continue
        party_str = str(party).strip()
        doc_no = str(ws[f"E{r}"].value or "").strip()
        net = float(ws[f"K{r}"].value or 0.0)
        vat = float(ws[f"L{r}"].value or 0.0)

        if party_str == "INV-CANCELLED":
            can_cnt += 1
        elif "/DN/" in doc_no:
            dn_cnt += 1
            dn_net += net
            dn_vat += vat
        else:
            inv_cnt += 1
            inv_net += net
            inv_vat += vat

    summary_rows.extend([
        {
            "stream_group": "Revenue",
            "stream_name": "Domestic Sales - Tax Invoices (SALSE INV)",
            "records": inv_cnt,
            "native_currency": "AED",
            "net_native": round(inv_net, 2),
            "vat_aed": round(inv_vat, 2),
            "gross_aed_equiv": round(inv_net + inv_vat, 2),
            "accounting_treatment": "Operating Revenue (excl. 5% Output VAT); note M80 blank total fixed",
        },
        {
            "stream_group": "Revenue",
            "stream_name": "Domestic Sales - Delivery Notes (SALSE DN, raw before dedup)",
            "records": dn_cnt,
            "native_currency": "AED",
            "net_native": round(dn_net, 2),
            "vat_aed": round(dn_vat, 2),
            "gross_aed_equiv": round(dn_net + dn_vat, 2),
            "accounting_treatment": "Uninvoiced/provisional dispatches (Aug-Sep 2026); includes 1 exact duplicate row (DN/0121)",
        },
        {
            "stream_group": "Revenue",
            "stream_name": "Domestic Sales - Cancelled Invoices",
            "records": can_cnt,
            "native_currency": "AED",
            "net_native": 0.0,
            "vat_aed": 0.0,
            "gross_aed_equiv": 0.0,
            "accounting_treatment": "Voided invoice numbers; exclude from active order counts & AOV",
        },
    ])

    # ------------------------------------------------------------------
    # 2. Sales Credit Notes ('CN PRIME') & Export Sales ('Export')
    # ------------------------------------------------------------------
    ws = wb_v["CN PRIME"]
    cnp_cnt = 0
    cnp_net = cnp_vat = 0.0
    for r in range(2, ws.max_row + 1):
        if ws[f"C{r}"].value:
            cnp_cnt += 1
            cnp_net += float(ws[f"M{r}"].value or 0.0)
            cnp_vat += float(ws[f"N{r}"].value or 0.0)

    ws = wb_v["Export"]
    exp_cnt = 0
    exp_net = 0.0
    for r in range(2, ws.max_row + 1):
        if ws[f"C{r}"].value:
            exp_cnt += 1
            exp_net += float(ws[f"K{r}"].value or 0.0)

    summary_rows.extend([
        {
            "stream_group": "Contra-Revenue",
            "stream_name": "Customer Tax Credit Notes (CN PRIME)",
            "records": cnp_cnt,
            "native_currency": "AED",
            "net_native": round(-cnp_net, 2),
            "vat_aed": round(-cnp_vat, 2),
            "gross_aed_equiv": round(-(cnp_net + cnp_vat), 2),
            "accounting_treatment": "Deduct from Domestic Sales Revenue (reverses 3 local invoices)",
        },
        {
            "stream_group": "Revenue",
            "stream_name": "Export Sales to KSA (Export, 0% VAT)",
            "records": exp_cnt,
            "native_currency": "AED",
            "net_native": round(exp_net, 2),
            "vat_aed": 0.0,
            "gross_aed_equiv": round(exp_net, 2),
            "accounting_treatment": "Zero-rated Export Revenue (raw cell K346 double-counted to 13.63M!)",
        },
    ])

    # ------------------------------------------------------------------
    # 3. Domestic Purchases ('PURCHASE') & Supplier Credit Notes ('CN PARTY')
    # ------------------------------------------------------------------
    ws = wb_v["PURCHASE"]
    pur_cnt = 0
    pur_net = pur_vat = 0.0
    for r in range(2, ws.max_row + 1):
        if ws[f"C{r}"].value:
            pur_cnt += 1
            pur_net += float(ws[f"M{r}"].value or 0.0)
            pur_vat += float(ws[f"N{r}"].value or 0.0)

    ws = wb_v["CN PARTY"]
    cnpa_cnt = 0
    cnpa_net = cnpa_vat = 0.0
    for r in range(2, ws.max_row + 1):
        if ws[f"C{r}"].value:
            cnpa_cnt += 1
            cnpa_net += float(ws[f"M{r}"].value or 0.0)
            cnpa_vat += float(ws[f"N{r}"].value or 0.0)

    summary_rows.extend([
        {
            "stream_group": "Procurement",
            "stream_name": "Domestic Steel Purchases (PURCHASE)",
            "records": pur_cnt,
            "native_currency": "AED",
            "net_native": round(pur_net, 2),
            "vat_aed": round(pur_vat, 2),
            "gross_aed_equiv": round(pur_net + pur_vat, 2),
            "accounting_treatment": "Domestic inventory/stock purchases (excl. recoverable 5% Input VAT)",
        },
        {
            "stream_group": "Contra-Procurement",
            "stream_name": "Supplier Credit Notes (CN PARTY)",
            "records": cnpa_cnt,
            "native_currency": "AED",
            "net_native": round(-cnpa_net, 2),
            "vat_aed": round(-cnpa_vat, 2),
            "gross_aed_equiv": round(-(cnpa_net + cnpa_vat), 2),
            "accounting_treatment": "Deduct from Domestic Steel Purchases (raw row 22 double-counted to 181.3k!)",
        },
    ])

    # ------------------------------------------------------------------
    # 4. Overseas Mill Imports ('Import' in USD)
    # ------------------------------------------------------------------
    ws_iv = wb_v["Import"]
    ws_if = wb_f["Import"]
    imp_cnt = pay_cnt = 0
    imp_usd = pay_usd = 0.0
    for r in range(2, ws_iv.max_row + 1):
        if ws_iv[f"G{r}"].value:
            imp_cnt += 1
            imp_usd += float(ws_iv[f"J{r}"].value or 0.0)
        kf = ws_if[f"K{r}"].value
        if kf is not None and not (isinstance(kf, str) and kf.startswith("=")):
            pay_cnt += 1
            pay_usd += float(ws_iv[f"K{r}"].value or 0.0)

    summary_rows.extend([
        {
            "stream_group": "Procurement (USD)",
            "stream_name": "Overseas Mill Imports - Commercial Invoices (Import)",
            "records": imp_cnt,
            "native_currency": "USD",
            "net_native": round(imp_usd, 2),
            "vat_aed": 0.0,
            "gross_aed_equiv": round(imp_usd * USD_TO_AED_PEG, 2),
            "accounting_treatment": f"USD mill shipments converted @ {USD_TO_AED_PEG} peg; 54% of MT unsold/open as of Jan-Jun 2026!",
        },
        {
            "stream_group": "Cash Outflow (USD)",
            "stream_name": "Overseas Mill Wire Payments Made (Import Col K)",
            "records": pay_cnt,
            "native_currency": "USD",
            "net_native": round(pay_usd, 2),
            "vat_aed": 0.0,
            "gross_aed_equiv": round(pay_usd * USD_TO_AED_PEG, 2),
            "accounting_treatment": "Advance & balance USD wires; USD 685,671.47 remains open on 2 Jun-2026 contracts",
        },
    ])

    # ------------------------------------------------------------------
    # 5. Services ('Services'): Separate Logistics/Processing vs Clearing Principal vs CapEx
    # ------------------------------------------------------------------
    ws = wb_v["Services"]
    ops_cnt = clr_cnt = cap_cnt = 0
    ops_net = ops_vat = clr_principal = clr_comm = clr_vat = cap_net = cap_vat = 0.0
    for r in range(2, ws.max_row + 1):
        if not ws[f"C{r}"].value:
            continue
        net = float(ws[f"I{r}"].value or 0.0)
        vat = float(ws[f"J{r}"].value or 0.0)
        rem = str(ws[f"L{r}"].value or "")

        # Identify the 5 large clearing bills (net > 100k with COMMISSION PAID remark)
        comm = extract_commission_from_remark(rem)
        if net > 100_000 and comm > 0:
            clr_cnt += 1
            clr_comm += comm
            clr_principal += (net - comm)
            clr_vat += vat
        elif "NEW 6 TON PICKUP" in rem.upper():
            cap_cnt += 1
            cap_net += net
            cap_vat += vat
        else:
            ops_cnt += 1
            ops_net += net
            ops_vat += vat

    summary_rows.extend([
        {
            "stream_group": "Direct Operational Cost",
            "stream_name": "Logistics, Slitting, Port Clearance & Customs Duty (Services)",
            "records": ops_cnt,
            "native_currency": "AED",
            "net_native": round(ops_net, 2),
            "vat_aed": round(ops_vat, 2),
            "gross_aed_equiv": round(ops_net + ops_vat, 2),
            "accounting_treatment": "True direct operational service & logistics cost",
        },
        {
            "stream_group": "Direct Operational Cost",
            "stream_name": "Customs/Trade Clearing Commission Fee Only (5 Clearing Bills)",
            "records": clr_cnt,
            "native_currency": "AED",
            "net_native": round(clr_comm, 2),
            "vat_aed": round(clr_vat, 2),
            "gross_aed_equiv": round(clr_comm + clr_vat, 2),
            "accounting_treatment": "Actual ~1.72% clearing agent commission + assessed 5% Import VAT",
        },
        {
            "stream_group": "Non-Expense Pass-Through",
            "stream_name": "Customs/VAT Valuation Cargo Base on Clearing Bills (EXCLUDE from OpEx)",
            "records": clr_cnt,
            "native_currency": "AED",
            "net_native": round(clr_principal, 2),
            "vat_aed": 0.0,
            "gross_aed_equiv": round(clr_principal, 2),
            "accounting_treatment": "Pass-through cargo principal already counted in PURCHASE/Import - DO NOT double-count as expense!",
        },
        {
            "stream_group": "Capital Expenditure (CapEx)",
            "stream_name": "Vehicle Fixed Asset - 6 Ton Pickup Truck (Services Row 117)",
            "records": cap_cnt,
            "native_currency": "AED",
            "net_native": round(cap_net, 2),
            "vat_aed": round(cap_vat, 2),
            "gross_aed_equiv": round(cap_net + cap_vat, 2),
            "accounting_treatment": "Balance-sheet fixed asset (CapEx), NOT period operating expense",
        },
    ])

    # ------------------------------------------------------------------
    # 6. Overhead & Administrative Expenses ('Expenses')
    # ------------------------------------------------------------------
    ws = wb_v["Expenses"]
    expn_cnt = 0
    expn_amt = 0.0
    for r in range(2, ws.max_row + 1):
        if ws[f"B{r}"].value:
            expn_cnt += 1
            expn_amt += float(ws[f"E{r}"].value or 0.0)

    summary_rows.append({
        "stream_group": "Operating Overhead (SG&A)",
        "stream_name": "Payroll, Sales Commissions, Visas, PRO/Typing, License, Accounting (Expenses)",
        "records": expn_cnt,
        "native_currency": "AED",
        "net_native": round(expn_amt, 2),
        "vat_aed": 0.0,
        "gross_aed_equiv": round(expn_amt, 2),
        "accounting_treatment": "SG&A Operating Expenses (check 1 potential duplicate accrual IN26016 = AED 1,000 in Phase 3)",
    })

    df_out = pd.DataFrame(summary_rows)
    df_out.to_csv(OUT_CSV, index=False)

    pd.set_option("display.width", 240, "display.max_columns", 10, "display.max_colwidth", 65)
    print(df_out.to_string(index=False))
    print(f"\nSaved public-safe business stream summary -> {OUT_CSV}")


if __name__ == "__main__":
    main()
