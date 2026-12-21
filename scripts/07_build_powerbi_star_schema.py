"""
Phase 7A - Build Power BI Star-Schema Data Mart (`dashboard/powerbi_model/*.csv`)
=================================================================================
Transforms our 18 normalized 3NF OLTP tables into a clean 7-table Star Schema
optimized for Power BI's VertiPaq engine (`1:*` single-direction relationships,
zero many-to-many or fan-out joins, unified Date/Counterparty/Product/Transaction
slicing across all 6 dashboard pages):

Dimensions:
  1. `dim_calendar.csv`          (Daily calendar spine 2025-03-01 .. 2026-09-30 + Partial-Month flags)
  2. `dim_counterparty.csv`      (97 corporate entities + synthetic system nodes for Payroll/Govt/Agents)
  3. `dim_product_category.csv`  (13 canonical steel & ancillary categories + sort order)

Facts:
  4. `fact_sales_unified.csv`        (451 rows: Domestic INV lines + DN lines + CN PRIME returns + KSA Export lines)
  5. `fact_procurement_unified.csv`  (160 rows: Domestic Purchase lines + CN PARTY returns + Import Mill shipments)
  6. `fact_expenses_unified.csv`     (234 rows: SG&A/Aggregated Payroll expenses + Services OpEx/Pass-through/CapEx)
  7. `fact_payments_and_balances.csv`(248 rows: 2025 AR tranches + 2025 AP tranches + Import USD wires & open contract balances + SG&A disbursements)

Run from project root:
    python3 scripts/07_build_powerbi_star_schema.py
"""

from pathlib import Path
import pandas as pd

SQL_DIR = Path("data/processed/sql_tables")
PBI_DIR = Path("dashboard/powerbi_model")
PBI_DIR.mkdir(parents=True, exist_ok=True)

USD_TO_AED = 3.6725


def main() -> None:
    dim_parties = pd.read_csv(SQL_DIR / "dim_counterparties.csv")
    sal_lines   = pd.read_csv(SQL_DIR / "domestic_sales_lines.csv")
    sal_cns     = pd.read_csv(SQL_DIR / "sales_credit_notes.csv")
    exp_lines   = pd.read_csv(SQL_DIR / "export_lines.csv")
    pur_lines   = pd.read_csv(SQL_DIR / "purchase_lines.csv")
    pur_cns     = pd.read_csv(SQL_DIR / "purchase_credit_notes.csv")
    imp_cnt     = pd.read_csv(SQL_DIR / "import_contracts.csv")
    imp_ships   = pd.read_csv(SQL_DIR / "import_shipments.csv")
    imp_pays    = pd.read_csv(SQL_DIR / "import_payments.csv")
    srv_lines   = pd.read_csv(SQL_DIR / "service_lines.csv")
    expn        = pd.read_csv(SQL_DIR / "operating_expenses.csv")
    ar          = pd.read_csv(SQL_DIR / "receivables_2025.csv")
    ap          = pd.read_csv(SQL_DIR / "payables_2025.csv")

    # ------------------------------------------------------------------
    # 1. `dim_calendar.csv` (Continuous daily Date table required by DAX Time Intelligence!)
    # ------------------------------------------------------------------
    dates = pd.date_range("2025-01-01", "2026-12-31", freq="D")
    cal = pd.DataFrame({"date": dates.strftime("%Y-%m-%d")})
    cal["year"] = dates.year
    cal["quarter"] = "Q" + dates.quarter.astype(str)
    cal["year_quarter"] = dates.year.astype(str) + "-Q" + dates.quarter.astype(str)
    cal["month_num"] = dates.month
    cal["month_name"] = dates.strftime("%b")
    cal["year_month"] = dates.strftime("%Y-%m")
    cal["year_month_sort"] = dates.year * 100 + dates.month
    cal["month_start_date"] = dates.to_period("M").to_timestamp().strftime("%Y-%m-%d")
    cal["is_active_data_window"] = ((dates >= "2025-03-01") & (dates <= "2026-09-15")).astype(int)
    cal["is_partial_month_sep2026"] = (cal["year_month"] == "2026-09").astype(int)
    cal["period_status"] = cal["year_month"].map(
        lambda ym: "Partial Month (15 days ended 2026-09-15)" if ym == "2026-09"
        else ("Active Full Month" if "2025-03" <= ym <= "2026-08" else "Calendar Padding (For DAX YTD)")
    )
    cal.to_csv(PBI_DIR / "dim_calendar.csv", index=False)

    # ------------------------------------------------------------------
    # 2. `dim_counterparty.csv` (97 corporate entities + 5 internal/govt expense payees for 100% FK match)
    # ------------------------------------------------------------------
    extra_payees = []
    existing_ids = set(dim_parties["party_id"])
    for pid, label, role in [
        ("PAYROLL_POOL", "PAYROLL_POOL (Aggregated Employee Salaries)", "Internal Payroll Pool"),
        ("GOVT_VISA_SERVICES", "GOVT_VISA_SERVICES (UAE Immigration)", "Government & Regulatory"),
        ("GOVT_ECONOMIC_DEPT", "GOVT_ECONOMIC_DEPT (Trade Licensing)", "Government & Regulatory"),
        ("COMMISSION_AGENT_01", "COMMISSION_AGENT_01 (Sales Agent)", "External Commission Agent"),
        ("COMMISSION_AGENT_02", "COMMISSION_AGENT_02 (Sales Agent)", "External Commission Agent"),
    ]:
        if pid not in existing_ids:
            extra_payees.append({
                "party_id": pid,
                "party_display_name": label,
                "primary_role": role,
                "is_customer": 0,
                "is_domestic_supplier": 0,
                "is_overseas_supplier": 0,
                "is_service_vendor": 0,
                "is_expense_payee": 1,
                "is_dual_role_trader": 0,
                "country": "UAE",
                "uae_emirate": "UAE",
                "raw_spelling_variants_merged": 1,
            })
    dim_cp_pbi = pd.concat([dim_parties, pd.DataFrame(extra_payees)], ignore_index=True)
    dim_cp_pbi["uae_emirate"] = dim_cp_pbi["uae_emirate"].fillna(dim_cp_pbi["country"])
    dim_cp_pbi["dual_role_label"] = dim_cp_pbi["is_dual_role_trader"].map({1: "Dual-Role (Customer & Supplier)", 0: "Single-Role"})
    dim_cp_pbi.to_csv(PBI_DIR / "dim_counterparty.csv", index=False)

    # ------------------------------------------------------------------
    # 3. `dim_product_category.csv`
    # ------------------------------------------------------------------
    all_cats = sorted(
        set(sal_lines["product_category"])
        | set(sal_cns["product_category"])
        | set(exp_lines["product_category"])
        | set(pur_lines["product_category"])
        | set(pur_cns["product_category"])
        | set(imp_ships["product_category"])
    )
    dim_prod = pd.DataFrame({"product_category": all_cats})
    dim_prod["product_group"] = dim_prod["product_category"].map(
        lambda c: "Summary Invoice (Unitemized)" if "Unspecified" in c
        else ("Ancillary Recharge / Tooling" if ("Transport" in c or "Saw Blade" in c or "Accessories" in c)
              else ("Flat Carbon & Coated Steel" if any(k in c for k in ["Sheet", "Coil", "Plate"])
                    else "Long, Structural & Tubular Steel"))
    )
    dim_prod["is_itemized_steel"] = (~dim_prod["product_category"].str.contains("Unspecified|Transport|Saw Blade")).astype(int)
    dim_prod.to_csv(PBI_DIR / "dim_product_category.csv", index=False)

    # ------------------------------------------------------------------
    # 4. `fact_sales_unified.csv` (Pages 1, 2, 5)
    # ------------------------------------------------------------------
    fs_dom = pd.DataFrame({
        "sales_fact_id": ["DOM_" + str(i) for i in sal_lines["sales_line_id"]],
        "txn_date": sal_lines["inv_date"],
        "document_no": sal_lines["document_no"],
        "transaction_type": sal_lines["document_type"].map({
            "TAX_INVOICE": "Domestic Tax Invoice",
            "DELIVERY_NOTE": "Domestic Delivery Note (Uninvoiced)",
        }),
        "sales_channel": "UAE Domestic",
        "party_id": sal_lines["customer_party_id"],
        "destination_country": "UAE",
        "destination_region": sal_lines["customer_emirate"],
        "product_category": sal_lines["product_category"],
        "qty_pcs": sal_lines["qty_pcs"],
        "qty_mt": sal_lines["qty_mt_clean"],
        "net_revenue_aed": sal_lines["net_amount_aed"],
        "vat_aed": sal_lines["vat_amount_aed"],
        "gross_revenue_aed": sal_lines["gross_amount_aed"],
        "is_return_cn": 0,
    })
    fs_cn = pd.DataFrame({
        "sales_fact_id": ["SCN_" + str(i) for i in sal_cns["sales_cn_line_id"]],
        "txn_date": sal_cns["cn_date"],
        "document_no": sal_cns["credit_note_no"],
        "transaction_type": "Domestic Sales Credit Note (Return)",
        "sales_channel": "UAE Domestic",
        "party_id": sal_cns["customer_party_id"],
        "destination_country": "UAE",
        "destination_region": sal_cns["customer_emirate"],
        "product_category": sal_cns["product_category"],
        "qty_pcs": -sal_cns["qty_pcs"],
        "qty_mt": None,
        "net_revenue_aed": -sal_cns["net_credit_aed"],
        "vat_aed": -sal_cns["vat_credit_aed"],
        "gross_revenue_aed": -sal_cns["gross_credit_aed"],
        "is_return_cn": 1,
    })
    fs_exp = pd.DataFrame({
        "sales_fact_id": ["EXP_" + str(i) for i in exp_lines["export_line_id"]],
        "txn_date": exp_lines["inv_date"],
        "document_no": exp_lines["export_inv_no"],
        "transaction_type": "Export Commercial Invoice (0% VAT)",
        "sales_channel": "KSA Export",
        "party_id": exp_lines["customer_party_id"],
        "destination_country": exp_lines["destination_country"],
        "destination_region": exp_lines["destination_city"],
        "product_category": exp_lines["product_category"],
        "qty_pcs": exp_lines["qty_pcs"],
        "qty_mt": exp_lines["qty_mt_clean"],
        "net_revenue_aed": exp_lines["net_amount_aed"],
        "vat_aed": 0.0,
        "gross_revenue_aed": exp_lines["gross_amount_aed"],
        "is_return_cn": 0,
    })
    fact_sales = pd.concat([fs_dom, fs_cn, fs_exp], ignore_index=True)
    fact_sales.to_csv(PBI_DIR / "fact_sales_unified.csv", index=False)

    # ------------------------------------------------------------------
    # 5. `fact_procurement_unified.csv` (Pages 1, 3, 5)
    # ------------------------------------------------------------------
    fp_dom = pd.DataFrame({
        "proc_fact_id": ["PUR_" + str(i) for i in pur_lines["purchase_line_id"]],
        "txn_date": pur_lines["inv_date"],
        "document_no": pur_lines["supplier_inv_no"].astype(str),
        "contract_key": None,
        "transaction_type": "Domestic Steel Purchase",
        "procurement_channel": "Domestic Stockist (UAE)",
        "party_id": pur_lines["supplier_party_id"],
        "origin_country": "UAE",
        "origin_region": pur_lines["supplier_emirate"],
        "product_category": pur_lines["product_category"],
        "stock_disposition": "DOMESTIC_STOCK_OR_RESALE",
        "cargo_status": "DOMESTIC_LOCAL",
        "received_date": None,
        "qty_mt": pur_lines["qty_mt"],
        "native_currency": "AED",
        "net_native_amount": pur_lines["net_amount_aed"],
        "net_purchases_aed": pur_lines["net_amount_aed"],
        "input_vat_aed": pur_lines["vat_amount_aed"],
        "gross_purchases_aed": pur_lines["gross_amount_aed"],
        "import_usd_amount": 0.0,
    })
    fp_cn = pd.DataFrame({
        "proc_fact_id": ["PCN_" + str(i) for i in pur_cns["purchase_cn_line_id"]],
        "txn_date": pur_cns["cn_date"],
        "document_no": pur_cns["credit_note_no"].astype(str),
        "contract_key": None,
        "transaction_type": "Supplier Purchase Credit Note (Return)",
        "procurement_channel": "Domestic Stockist (UAE)",
        "party_id": pur_cns["supplier_party_id"],
        "origin_country": "UAE",
        "origin_region": pur_cns["supplier_emirate"],
        "product_category": pur_cns["product_category"],
        "stock_disposition": "RETURNED_TO_SUPPLIER",
        "cargo_status": "RETURNED",
        "received_date": None,
        "qty_mt": -pur_cns["qty_mt"],
        "native_currency": "AED",
        "net_native_amount": -pur_cns["net_credit_aed"],
        "net_purchases_aed": -pur_cns["net_credit_aed"],
        "input_vat_aed": -pur_cns["vat_credit_aed"],
        "gross_purchases_aed": -pur_cns["gross_credit_aed"],
        "import_usd_amount": 0.0,
    })
    fp_imp = pd.DataFrame({
        "proc_fact_id": ["IMP_" + str(i) for i in imp_ships["import_shipment_id"]],
        "txn_date": imp_ships["inv_date"],
        "document_no": imp_ships["mill_inv_no"].astype(str),
        "contract_key": imp_ships["contract_key"],
        "transaction_type": "Overseas Mill Import Shipment",
        "procurement_channel": "Overseas Direct Import",
        "party_id": imp_ships["supplier_party_id"],
        "origin_country": imp_ships["origin_country"],
        "origin_region": imp_ships["origin_country"],
        "product_category": imp_ships["product_category"],
        "stock_disposition": imp_ships["stock_disposition_tag"],
        "cargo_status": imp_ships["cargo_status"],
        "received_date": imp_ships["received_date"],
        "qty_mt": imp_ships["qty_mt"],
        "native_currency": "USD",
        "net_native_amount": imp_ships["inv_value_usd"],
        "net_purchases_aed": imp_ships["inv_value_aed_peg"],
        "input_vat_aed": 0.0,
        "gross_purchases_aed": imp_ships["inv_value_aed_peg"],
        "import_usd_amount": imp_ships["inv_value_usd"],
    })
    fact_proc = pd.concat([fp_dom, fp_cn, fp_imp], ignore_index=True)
    fact_proc.to_csv(PBI_DIR / "fact_procurement_unified.csv", index=False)

    # ------------------------------------------------------------------
    # 6. `fact_expenses_unified.csv` (Pages 1, 4 — Option A Payroll Aggregated!)
    # ------------------------------------------------------------------
    fe_sga = pd.DataFrame({
        "expense_fact_id": ["EXP_" + str(i) for i in expn["expense_id"]],
        "txn_date": expn["expense_date"],
        "document_no": expn["voucher_no"].fillna("PAYROLL_BATCH"),
        "party_id": expn["payee_anonymized_id"],
        "cost_pool": "SG&A, Payroll & Commissions",
        "expense_category": expn["expense_category"],
        "accounting_treatment": "VERIFIED_SG&A_OPEX",
        "payment_method": expn["payment_method"],
        "payment_status": expn["payment_status"],
        "raw_billed_net_aed": expn["amount_aed"],
        "verified_opex_aed": expn["amount_aed"],
        "passthrough_cargo_base_aed": 0.0,
        "capex_fixed_asset_aed": 0.0,
        "vat_aed": 0.0,
    })
    fe_srv = pd.DataFrame({
        "expense_fact_id": ["SRV_" + str(i) for i in srv_lines["service_line_id"]],
        "txn_date": srv_lines["inv_date"],
        "document_no": srv_lines["service_inv_no"].astype(str),
        "party_id": srv_lines["vendor_party_id"],
        "cost_pool": "Direct Logistics, Slitting & Clearing",
        "expense_category": srv_lines["service_category"],
        "accounting_treatment": srv_lines["accounting_treatment"],
        "payment_method": "Vendor Invoice / AP",
        "payment_status": "BILLED_TO_AP",
        "raw_billed_net_aed": srv_lines["raw_net_amount_aed"],
        "verified_opex_aed": srv_lines["opex_net_aed"],
        "passthrough_cargo_base_aed": srv_lines["passthrough_cargo_base_aed"],
        "capex_fixed_asset_aed": srv_lines["capex_net_aed"],
        "vat_aed": srv_lines["vat_amount_aed"],
    })
    fact_exp = pd.concat([fe_sga, fe_srv], ignore_index=True)
    fact_exp.to_csv(PBI_DIR / "fact_expenses_unified.csv", index=False)

    # ------------------------------------------------------------------
    # 7. `fact_payments_and_balances.csv` (Pages 1, 6)
    # ------------------------------------------------------------------
    # 7a. 2025 Customer Receivables (AR)
    fpb_ar = pd.DataFrame({
        "payment_fact_id": ["AR_" + str(i) for i in ar["ar_line_id"]],
        "txn_date": ar["receipt_date"].fillna(ar["inv_date"]),
        "inv_date": ar["inv_date"],
        "due_date": ar["due_date"],
        "has_contractual_due_date": 1,
        "flow_type": "Customer Receivable (2025 AR)",
        "subledger": "2025 Domestic AR",
        "party_id": ar["customer_party_id"],
        "document_no": ar["sales_inv_no"],
        "payment_method": ar["cheque_token"].notna().map({True: "Customer Cheque / PDC", False: "Direct Receipt / Bank"}),
        "settlement_status": ar["reconciled_collection_status"],
        "billed_obligation_aed": ar["billed_gross_tranche_aed"],
        "payments_received_aed": ar["received_posted_aed"],
        "payments_made_aed": 0.0,
        "outstanding_receivable_aed": (ar["billed_gross_tranche_aed"] - ar["received_posted_aed"]).round(2),
        "outstanding_payable_aed": 0.0,
    })

    # 7b. 2025 Domestic Payables (AP)
    fpb_ap = pd.DataFrame({
        "payment_fact_id": ["AP_" + str(i) for i in ap["ap_line_id"]],
        "txn_date": ap["cheque_date"].fillna(ap["inv_date"]),
        "inv_date": ap["inv_date"],
        "due_date": ap["due_date"],
        "has_contractual_due_date": 1,
        "flow_type": "Supplier Payable (2025 Domestic AP)",
        "subledger": "2025 AP - " + ap["source_ledger"],
        "party_id": ap["supplier_party_id"],
        "document_no": ap["supplier_inv_no"].astype(str),
        "payment_method": ap["payment_method"],
        "settlement_status": ap["reconciled_payment_status"],
        "billed_obligation_aed": ap["billed_net_of_cn_aed"],
        "payments_received_aed": 0.0,
        "payments_made_aed": ap["paid_reconciled_aed"],
        "outstanding_receivable_aed": 0.0,
        "outstanding_payable_aed": ap["invoice_balance_reconciled_aed"],
    })

    # 7c. Overseas Mill USD Wire Payments Made
    fpb_imp_pay = pd.DataFrame({
        "payment_fact_id": ["IMPPAY_" + str(i) for i in imp_pays["import_payment_id"]],
        "txn_date": imp_pays["payment_date"],
        "inv_date": imp_pays["payment_date"],
        "due_date": imp_pays["payment_date"],
        "has_contractual_due_date": 0,
        "flow_type": "Supplier Payment (Overseas Mill USD Wire)",
        "subledger": "Import Mill USD Wires",
        "party_id": imp_pays["supplier_party_id"],
        "document_no": imp_pays["contract_key"],
        "payment_method": "USD Bank Wire (" + imp_pays["payment_type"] + ")",
        "settlement_status": "WIRED_SETTLED",
        "billed_obligation_aed": imp_pays["payment_aed_peg"],
        "payments_received_aed": 0.0,
        "payments_made_aed": imp_pays["payment_aed_peg"],
        "outstanding_receivable_aed": 0.0,
        "outstanding_payable_aed": 0.0,
    })

    # 7d. Overseas Mill Open Contract Balances (Contract header minus wired payments)
    paid_by_cnt = imp_pays.groupby("contract_key", as_index=False)["payment_aed_peg"].sum()
    last_ship_dt = imp_ships.groupby("contract_key", as_index=False)["inv_date"].max().rename(columns={"inv_date": "mill_inv_date"})
    cnt_bal = imp_cnt.merge(paid_by_cnt, on="contract_key", how="left").merge(last_ship_dt, on="contract_key", how="left")
    cnt_bal["payment_aed_peg"] = cnt_bal["payment_aed_peg"].fillna(0.0)
    cnt_bal["open_aed"] = (cnt_bal["contract_value_aed_peg"] - cnt_bal["payment_aed_peg"]).round(2)
    cnt_open = cnt_bal[cnt_bal["open_aed"].abs() > 0.01].copy()
    fpb_imp_open = pd.DataFrame({
        "payment_fact_id": ["IMPOPEN_" + str(i + 1) for i in range(len(cnt_open))],
        "txn_date": cnt_open["mill_inv_date"].fillna(cnt_open["contract_date"]).fillna("2026-06-01"),
        "inv_date": cnt_open["mill_inv_date"].fillna(cnt_open["contract_date"]).fillna("2026-06-01"),
        "due_date": None,
        "has_contractual_due_date": 0,
        "flow_type": "Supplier Payable (Open Import Contract)",
        "subledger": "Import Mill Open Contracts",
        "party_id": cnt_open["supplier_party_id"],
        "document_no": cnt_open["contract_key"],
        "payment_method": "USD Bank Wire (Open Balance)",
        "settlement_status": cnt_open["open_aed"].map(
            lambda v: "OPEN_IMPORT_CONTRACT" if v > 10 else "FX_ROUNDING_RESIDUAL"
        ),
        "billed_obligation_aed": cnt_open["open_aed"],
        "payments_received_aed": 0.0,
        "payments_made_aed": 0.0,
        "outstanding_receivable_aed": 0.0,
        "outstanding_payable_aed": cnt_open["open_aed"],
    })

    # 7e. SG&A and Payroll Disbursements
    fpb_expn = pd.DataFrame({
        "payment_fact_id": ["EXPPAY_" + str(i) for i in expn["expense_id"]],
        "txn_date": expn["payment_date"].fillna(expn["expense_date"]),
        "inv_date": expn["expense_date"],
        "due_date": expn["expense_date"],
        "has_contractual_due_date": 0,
        "flow_type": "SG&A & Payroll Disbursement",
        "subledger": "Operating Expenses Register",
        "party_id": expn["payee_anonymized_id"],
        "document_no": expn["voucher_no"].fillna("PAYROLL_BATCH"),
        "payment_method": expn["payment_method"],
        "settlement_status": expn["payment_status"],
        "billed_obligation_aed": expn["amount_aed"],
        "payments_received_aed": 0.0,
        "payments_made_aed": expn.apply(lambda r: r["amount_aed"] if r["payment_status"] == "PAID" else 0.0, axis=1),
        "outstanding_receivable_aed": 0.0,
        "outstanding_payable_aed": 0.0,
    })

    fact_pay = pd.concat([fpb_ar, fpb_ap, fpb_imp_pay, fpb_imp_open, fpb_expn], ignore_index=True)
    fact_pay.to_csv(PBI_DIR / "fact_payments_and_balances.csv", index=False)

    # ------------------------------------------------------------------
    # 8. Strict Star-Schema Referential & Financial Conservation Assertions
    # ------------------------------------------------------------------
    cal_dates = set(cal["date"])
    cp_ids    = set(dim_cp_pbi["party_id"])
    prod_cats = set(dim_prod["product_category"])

    for name, df, dcol in [
        ("fact_sales_unified", fact_sales, "txn_date"),
        ("fact_procurement_unified", fact_proc, "txn_date"),
        ("fact_expenses_unified", fact_exp, "txn_date"),
        ("fact_payments_and_balances", fact_pay, "txn_date"),
    ]:
        assert set(df[dcol]).issubset(cal_dates), f"{name} date outside dim_calendar!"
        assert set(df["party_id"]).issubset(cp_ids), f"{name} party_id missing in dim_counterparty: {set(df['party_id']) - cp_ids}"
    assert set(fact_sales["product_category"]).issubset(prod_cats)
    assert set(fact_proc["product_category"]).issubset(prod_cats)

    # Dynamic conservation assertions against cleaned source CSVs (zero hardcoded totals)
    DATA_DIR = Path("data/processed")
    sal = pd.read_csv(DATA_DIR / "clean_domestic_sales.csv")
    sal_cn = pd.read_csv(DATA_DIR / "clean_sales_credit_notes.csv")
    exp = pd.read_csv(DATA_DIR / "clean_exports.csv")
    pur = pd.read_csv(DATA_DIR / "clean_purchases.csv")
    pur_cn = pd.read_csv(DATA_DIR / "clean_purchase_credit_notes.csv")
    imp_s = pd.read_csv(DATA_DIR / "clean_import_shipments.csv")
    srv = pd.read_csv(DATA_DIR / "clean_services.csv")
    expn = pd.read_csv(DATA_DIR / "clean_expenses.csv")
    ar = pd.read_csv(DATA_DIR / "clean_receivables_2025.csv")
    exp_sales_tot = round(sal["net_amount_aed"].sum() - sal_cn["net_credit_aed"].sum() + exp["net_amount_aed"].sum(), 2)
    exp_proc_tot = round(pur["net_amount_aed"].sum() - pur_cn["net_credit_aed"].sum() + imp_s["inv_value_aed_peg"].sum(), 2)
    exp_imp_usd = round(imp_s["inv_value_usd"].sum(), 2)
    exp_opex_tot = round(srv["opex_net_aed"].sum() + expn["amount_aed"].sum(), 2)
    exp_ar_recv = round(ar["received_posted_aed"].sum(), 2)
    exp_ar_out = round((ar["billed_gross_tranche_aed"] - ar["received_posted_aed"]).sum(), 2)
    assert abs(fact_sales["net_revenue_aed"].sum() - exp_sales_tot) <= 0.05
    assert abs(fact_proc["net_purchases_aed"].sum() - exp_proc_tot) <= 0.05
    assert abs(fact_proc["import_usd_amount"].sum() - exp_imp_usd) <= 0.05
    assert abs(fact_exp["verified_opex_aed"].sum() - exp_opex_tot) <= 0.05
    assert abs(fact_pay["payments_received_aed"].sum() - exp_ar_recv) <= 0.05
    assert abs(fact_pay["outstanding_receivable_aed"].sum() - exp_ar_out) <= 0.05

    print("[OK] Built & verified 7-table Power BI Star Schema in dashboard/powerbi_model/!")
    for p in sorted(PBI_DIR.glob("*.csv")):
        d = pd.read_csv(p)
        print(f"  - {p.name:<34} {len(d):>5} rows x {len(d.columns):>2} cols")


if __name__ == "__main__":
    main()
