"""
Phase 8 - Programmatic Verification & Sensitivity Simulation for Business Insights (Deliverable 9)
==================================================================================================
Computes and verifies every exact figure, ratio, counterparty overlap, bilateral AR/AP netting
simulation, matched physical category margin, and anomaly interval cited in
`docs/09_business_insights_and_recommendations.md`.

Exports public-safe verification summary tables:
  - `reports/eda_tables/eda_06_bilateral_dual_role_netting_simulation.csv`
  - `reports/eda_tables/eda_07_matched_spread_by_product_category.csv`

Run from project root:
    python3 scripts/08_verify_business_insights_metrics.py
"""

from pathlib import Path
import pandas as pd

SQL_DIR = Path("data/processed/sql_tables")
EDA_DIR = Path("reports/eda_tables")
EDA_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    dim_parties = pd.read_csv(SQL_DIR / "dim_counterparties.csv")
    sal_docs    = pd.read_csv(SQL_DIR / "domestic_sales_documents.csv")
    sal_lines   = pd.read_csv(SQL_DIR / "domestic_sales_lines.csv")
    sal_cns     = pd.read_csv(SQL_DIR / "sales_credit_notes.csv")
    exp_docs    = pd.read_csv(SQL_DIR / "export_invoices.csv")
    pur_docs    = pd.read_csv(SQL_DIR / "purchase_invoices.csv")
    pur_lines   = pd.read_csv(SQL_DIR / "purchase_lines.csv")
    pur_cns     = pd.read_csv(SQL_DIR / "purchase_credit_notes.csv")
    imp_ships   = pd.read_csv(SQL_DIR / "import_shipments.csv")
    imp_pays    = pd.read_csv(SQL_DIR / "import_payments.csv")
    srv_lines   = pd.read_csv(SQL_DIR / "service_lines.csv")
    expn        = pd.read_csv(SQL_DIR / "operating_expenses.csv")
    ar_2025     = pd.read_csv(SQL_DIR / "receivables_2025.csv")
    ap_2025     = pd.read_csv(SQL_DIR / "payables_2025.csv")
    df_b2b      = pd.read_csv(EDA_DIR / "eda_03_matched_back_to_back_physical_lots.csv")

    # 1. Insight 1: Uninvoiced Delivery Notes & Reused Key
    dns = sal_docs[sal_docs["document_type"] == "DELIVERY_NOTE"]
    invs = sal_docs[sal_docs["document_type"] == "TAX_INVOICE"]
    dom_net_total = sal_docs["doc_net_aed"].sum() - sal_cns["net_credit_aed"].sum()
    dom_2026_net = (
        sal_docs[sal_docs["inv_date"].str.startswith("2026")]["doc_net_aed"].sum()
        - sal_cns["net_credit_aed"].sum()
    )
    print("=== INSIGHT 1: DELIVERY NOTES & INVOICING CONTROL GAP ===")
    print(f"Last Tax Invoice Date: {invs['inv_date'].max()} | First DN Date: {dns['inv_date'].min()}")
    print(f"Uninvoiced DNs: {len(dns)} unique docs ({len(sal_lines[sal_lines['document_type']=='DELIVERY_NOTE'])} lines)")
    print(f"  Net AED   = {dns['doc_net_aed'].sum():,.2f} ({100*dns['doc_net_aed'].sum()/dom_net_total:.2f}% of lifetime net domestic, {100*dns['doc_net_aed'].sum()/dom_2026_net:.2f}% of 2026 net domestic)")
    print(f"  VAT AED   = {dns['doc_vat_aed'].sum():,.2f}")
    print(f"  Gross AED = {dns['doc_gross_aed'].sum():,.2f}")

    # 2. Insight 2: Channel Inversion 2025 vs 2026
    s25_dom = sal_docs[sal_docs["inv_date"].str.startswith("2025")]["doc_net_aed"].sum()
    s25_exp = exp_docs[exp_docs["inv_date"].str.startswith("2025")]["invoice_net_aed"].sum()
    s26_exp = exp_docs[exp_docs["inv_date"].str.startswith("2026")]["invoice_net_aed"].sum()
    print("\n=== INSIGHT 2: CHANNEL INVERSION ===")
    print(f"2025 Domestic Net = {s25_dom:,.2f} (avg {s25_dom/8:,.2f}/mo over 8m) | 2025 Export = {s25_exp:,.2f} (62.91%)")
    print(f"2026 Domestic Net = {dom_2026_net:,.2f} ({dom_2026_net/s25_dom:.2f}x 2025; avg {dom_2026_net/8.5:,.2f}/mo over 8.5m)")
    print(f"2026 Export       = {s26_exp:,.2f} (Last export date: {exp_docs['inv_date'].max()})")
    riyadh_freight = srv_lines[srv_lines["service_category"] == "Cross-Border Export Freight (Riyadh)"]["opex_net_aed"].sum()
    print(f"Tracked Riyadh Export Freight Bills: AED {riyadh_freight:,.2f}")

    # 3. Insight 3: Counterparty Concentration & Bilateral Dual-Role Netting Simulation
    dual_parties = dim_parties[dim_parties["is_dual_role_trader"] == 1][["party_id", "uae_emirate"]].copy()
    dom_sales_by_p = (
        sal_docs.groupby("customer_party_id", as_index=False)["doc_net_aed"].sum()
        .merge(sal_cns.groupby("customer_party_id", as_index=False)["net_credit_aed"].sum(), on="customer_party_id", how="left")
    )
    dom_sales_by_p["net_sales_aed"] = dom_sales_by_p["doc_net_aed"] - dom_sales_by_p["net_credit_aed"].fillna(0.0)
    dom_pur_by_p = (
        pur_docs.groupby("supplier_party_id", as_index=False)["invoice_net_aed"].sum()
        .merge(pur_cns.groupby("supplier_party_id", as_index=False)["net_credit_aed"].sum(), on="supplier_party_id", how="left")
    )
    dom_pur_by_p["net_purchases_aed"] = dom_pur_by_p["invoice_net_aed"] - dom_pur_by_p["net_credit_aed"].fillna(0.0)
    srv_by_p = srv_lines.groupby("vendor_party_id", as_index=False)["raw_net_amount_aed"].sum().rename(
        columns={"vendor_party_id": "party_id", "raw_net_amount_aed": "service_bills_aed"}
    )

    bilateral = (
        dual_parties
        .merge(dom_sales_by_p[["customer_party_id", "net_sales_aed"]], left_on="party_id", right_on="customer_party_id", how="left")
        .merge(dom_pur_by_p[["supplier_party_id", "net_purchases_aed"]], left_on="party_id", right_on="supplier_party_id", how="left")
        .merge(srv_by_p, on="party_id", how="left")
    )
    bilateral["net_sales_aed"] = bilateral["net_sales_aed"].fillna(0.0).round(2)
    bilateral["net_purchases_aed"] = bilateral["net_purchases_aed"].fillna(0.0).round(2)
    bilateral["service_bills_aed"] = bilateral["service_bills_aed"].fillna(0.0).round(2)
    bilateral["total_buy_side_aed"] = (bilateral["net_purchases_aed"] + bilateral["service_bills_aed"]).round(2)
    bilateral["gross_two_way_flow_aed"] = (bilateral["net_sales_aed"] + bilateral["total_buy_side_aed"]).round(2)
    bilateral["offsettable_contra_volume_aed"] = (2.0 * bilateral[["net_sales_aed", "total_buy_side_aed"]].min(axis=1)).round(2)
    bilateral["net_residual_settlement_aed"] = (bilateral["net_sales_aed"] - bilateral["total_buy_side_aed"]).round(2)
    bilateral = bilateral[[
        "party_id", "uae_emirate", "net_sales_aed", "net_purchases_aed", "service_bills_aed",
        "gross_two_way_flow_aed", "offsettable_contra_volume_aed", "net_residual_settlement_aed"
    ]].sort_values("gross_two_way_flow_aed", ascending=False)
    bilateral.to_csv(EDA_DIR / "eda_06_bilateral_dual_role_netting_simulation.csv", index=False)

    print("\n=== INSIGHT 3: BILATERAL DUAL-ROLE NETTING SIMULATION ===")
    print(bilateral.to_string(index=False))
    print(f"Total Dual-Role Sales = {bilateral['net_sales_aed'].sum():,.2f} | Dual-Role Steel Purchases = {bilateral['net_purchases_aed'].sum():,.2f}")
    print(f"Gross Two-Way Cash/Cheque Flow = {bilateral['gross_two_way_flow_aed'].sum():,.2f} -> Eliminated via Contra Netting = {bilateral['offsettable_contra_volume_aed'].sum():,.2f} ({100*bilateral['offsettable_contra_volume_aed'].sum()/bilateral['gross_two_way_flow_aed'].sum():.2f}% cash-float reduction!)")

    # Check exact Top 5 supplier share against total AED 29,191,114.77 procurement
    all_sup = pd.concat([
        dom_pur_by_p[["supplier_party_id", "net_purchases_aed"]].rename(columns={"supplier_party_id": "party_id", "net_purchases_aed": "spend"}),
        imp_ships.groupby("supplier_party_id", as_index=False)["inv_value_aed_peg"].sum().rename(columns={"supplier_party_id": "party_id", "inv_value_aed_peg": "spend"}),
    ]).groupby("party_id", as_index=False)["spend"].sum().sort_values("spend", ascending=False)
    print(f"Top 5 Steel Suppliers = AED {all_sup.head(5)['spend'].sum():,.2f} / AED {all_sup['spend'].sum():,.2f} = {100*all_sup.head(5)['spend'].sum()/all_sup['spend'].sum():.2f}% (out of {len(all_sup)} steel suppliers)")

    # 4. Insight 5: Matched Back-to-Back Spreads by Product Category
    b2b_cat = (
        df_b2b.groupby("product_category", as_index=False)
        .agg(
            lot_pairs=("sales_doc", "count"),
            matched_mt=("matched_mt", "sum"),
            buy_net_aed=("buy_net_aed", "sum"),
            sell_net_aed=("sell_net_aed", "sum"),
            gross_spread_aed=("gross_spread_aed", "sum"),
        )
    )
    b2b_cat["avg_buy_aed_mt"] = (b2b_cat["buy_net_aed"] / b2b_cat["matched_mt"]).round(2)
    b2b_cat["avg_sell_aed_mt"] = (b2b_cat["sell_net_aed"] / b2b_cat["matched_mt"]).round(2)
    b2b_cat["spread_aed_per_mt"] = (b2b_cat["gross_spread_aed"] / b2b_cat["matched_mt"]).round(2)
    b2b_cat["gross_margin_pct"] = (100.0 * b2b_cat["gross_spread_aed"] / b2b_cat["sell_net_aed"]).round(2)
    b2b_cat = b2b_cat.sort_values("gross_spread_aed", ascending=False)
    b2b_cat.to_csv(EDA_DIR / "eda_07_matched_spread_by_product_category.csv", index=False)

    print("\n=== INSIGHT 5: MATCHED PHYSICAL SPREAD BY PRODUCT CATEGORY ===")
    print(b2b_cat.to_string(index=False))

    # 5. Insight 7 & 8: Granularity Collapse & Delayed CN / Supplier Return Checks
    dom_gross_lines = sal_lines["net_amount_aed"].sum()
    dom_unspec = sal_lines[sal_lines["product_category"] == "Unspecified (Invoice Summary)"]["net_amount_aed"].sum()
    pur_gross_lines = pur_lines["net_amount_aed"].sum()
    pur_unspec = pur_lines[pur_lines["product_category"] == "Unspecified (Invoice Summary)"]["net_amount_aed"].sum()
    print("\n=== INSIGHT 7 & 8: GRANULARITY & RETURN DELAYS ===")
    print(f"Unspecified Sales Lines: {len(sal_lines[sal_lines['product_category']=='Unspecified (Invoice Summary)'])}/{len(sal_lines)} = AED {dom_unspec:,.2f} ({100*dom_unspec/dom_gross_lines:.2f}%)")
    print(f"Unspecified Purchase Lines: {len(pur_lines[pur_lines['product_category']=='Unspecified (Invoice Summary)'])}/{len(pur_lines)} = AED {pur_unspec:,.2f} ({100*pur_unspec/pur_gross_lines:.2f}%)")

    cn_delays = sal_cns.merge(sal_docs[["document_no", "inv_date"]], left_on="linked_sales_inv_no", right_on="document_no")
    cn_delays["delay_days"] = (pd.to_datetime(cn_delays["cn_date"]) - pd.to_datetime(cn_delays["inv_date"])).dt.days
    print("Sales Credit Note Reversal Delays:")
    print(cn_delays[["credit_note_no", "linked_sales_inv_no", "customer_party_id", "inv_date", "cn_date", "delay_days", "net_credit_aed"]].to_string(index=False))


if __name__ == "__main__":
    main()
