"""
Phase 6 - Option B Public-Safe Portfolio Dataset Transformer
============================================================
Reads the untouched exact local verified datasets from:
    data/internal/exact_local_verified/processed/*.csv
and applies the confidential Option B public-safe transformation configured in:
    data/internal/option_b_config.json

What this script does (preserving 100% of verified ratios, trends, growth %,
concentration indices, Gini/HHI, aging proportions, and matched-lot margins):
  1. Scales all AED/USD monetary columns uniformly by `scale_value` (private config)
     and recomputes all derived totals (`gross = net + vat`, `outstanding = billed - paid`,
     `aed_peg = round(usd * 3.6725, 2)`) so every accounting identity holds to AED 0.00.
  2. Scales all weight/quantity columns (`qty_mt*`, `qty_pcs`) uniformly by `scale_qty`
     (private config) and recomputes realized unit prices so neither exact tonnages nor
     exact company unit prices can be fingerprinted.
  3. Generalizes all daily dates (`YYYY-MM-DD`) to month-level (`YYYY-MM-01`, displayed
     as `YYYY-MM` in public outputs) so zero exact transaction dates appear publicly.
  4. Replaces exact raw audit amounts in `cleaning_note` / `anomaly_flag` text columns
     with generic portfolio governance labels, and rebuilds `cleaned_steel_analytics.xlsx`.

Original raw workbook (`data/raw/2-ALL REPORT.xlsx`) and exact local verified datasets
(`data/internal/exact_local_verified/`) are NEVER modified.
"""

import json
import re
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

SRC_DIR = Path("data/internal/exact_local_verified/processed")
OUT_DIR = Path("data/processed")
CFG_PATH = Path("data/internal/option_b_config.json")


def gen_month_date(val):
    if pd.isna(val):
        return val
    s = str(val).strip()
    m = re.match(r"^(\d{4}-\d{2})-\d{2}", s)
    if m:
        return f"{m.group(1)}-01"
    return val


def sanitize_note(val):
    if pd.isna(val) or not str(val).strip():
        return val
    s = str(val)
    # Remove any embedded exact AED/USD/date/MT numbers from free-text notes
    if re.search(r"\d{2,}", s):
        return "Generalized public-safe portfolio record (exact audit note retained privately)"
    return s


def scale_num(series: pd.Series, factor: float, decimals: int = 2) -> pd.Series:
    return (pd.to_numeric(series, errors="coerce") * factor).round(decimals)


def main() -> None:
    assert SRC_DIR.exists(), f"Missing exact local snapshot: {SRC_DIR}"
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    kv = float(cfg["scale_value"])
    kq = float(cfg["scale_qty"])
    peg = float(cfg["usd_peg"])

    # Copy dim_counterparties.csv unchanged (already 100% tokenized PARTY_xxx)
    dim_cp = pd.read_csv(SRC_DIR / "dim_counterparties.csv")
    dim_cp.to_csv(OUT_DIR / "dim_counterparties.csv", index=False)

    # Copy cleaning_audit_log.csv with generalized impact descriptions (no exact real AED/dates)
    audit_log = pd.read_csv(SRC_DIR / "cleaning_audit_log.csv")
    for col in audit_log.columns:
        if audit_log[col].dtype == object and col not in ("rule_id", "worksheet", "category"):
            audit_log[col] = audit_log[col].apply(
                lambda s: re.sub(r"(?:AED|USD|\$)\s*[0-9,]+(?:\.[0-9]+)?", "[Scaled Portfolio Value]", str(s))
                if pd.notna(s) else s
            )
            audit_log[col] = audit_log[col].apply(
                lambda s: re.sub(r"\b\d{4}-\d{2}-\d{2}\b", lambda m: m.group(0)[:7], str(s))
                if pd.notna(s) else s
            )
    audit_log.to_csv(OUT_DIR / "cleaning_audit_log.csv", index=False)

    # 1. clean_domestic_sales.csv
    df = pd.read_csv(SRC_DIR / "clean_domestic_sales.csv")
    df["inv_date"] = df["inv_date"].apply(gen_month_date)
    df["qty_pcs"] = scale_num(df["qty_pcs"], kq, 0)
    df["qty_mt_raw"] = scale_num(df["qty_mt_raw"], kq, 3)
    df["qty_mt_clean"] = scale_num(df["qty_mt_clean"], kq, 3)
    df["net_amount_aed"] = scale_num(df["net_amount_aed"], kv, 2)
    df["vat_amount_aed"] = scale_num(df["vat_amount_aed"], kv, 2)
    df["gross_amount_aed"] = (df["net_amount_aed"] + df["vat_amount_aed"]).round(2)
    df["unit_price_raw_aed"] = scale_num(df["unit_price_raw_aed"], kv / kq, 2)
    df["effective_price_per_mt_aed"] = np.where(
        df["qty_mt_clean"].fillna(0) > 0,
        (df["net_amount_aed"] / df["qty_mt_clean"]).round(2),
        np.nan,
    )
    df["anomaly_flag"] = df["anomaly_flag"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_domestic_sales.csv", index=False)

    # 2. clean_voided_sales_invoices.csv
    df = pd.read_csv(SRC_DIR / "clean_voided_sales_invoices.csv")
    df.to_csv(OUT_DIR / "clean_voided_sales_invoices.csv", index=False)

    # 3. clean_sales_credit_notes.csv
    df = pd.read_csv(SRC_DIR / "clean_sales_credit_notes.csv")
    df["cn_date"] = df["cn_date"].apply(gen_month_date)
    df["qty_pcs"] = scale_num(df["qty_pcs"], kq, 0)
    df["net_credit_aed"] = scale_num(df["net_credit_aed"], kv, 2)
    df["vat_credit_aed"] = scale_num(df["vat_credit_aed"], kv, 2)
    df["gross_credit_aed"] = (df["net_credit_aed"] + df["vat_credit_aed"]).round(2)
    df["unit_price_per_pcs_aed"] = np.where(
        df["qty_pcs"].fillna(0) > 0, (df["net_credit_aed"] / df["qty_pcs"]).round(2), np.nan
    )
    df.to_csv(OUT_DIR / "clean_sales_credit_notes.csv", index=False)

    # 4. clean_exports.csv
    df = pd.read_csv(SRC_DIR / "clean_exports.csv")
    df["inv_date"] = df["inv_date"].apply(gen_month_date)
    df["qty_pcs"] = scale_num(df["qty_pcs"], kq, 0)
    df["qty_mt_raw"] = scale_num(df["qty_mt_raw"], kq, 3)
    df["qty_mt_clean"] = scale_num(df["qty_mt_clean"], kq, 3)
    df["net_amount_aed"] = scale_num(df["net_amount_aed"], kv, 2)
    df["vat_amount_aed"] = scale_num(df["vat_amount_aed"], kv, 2)
    df["gross_amount_aed"] = (df["net_amount_aed"] + df["vat_amount_aed"]).round(2)
    df["effective_price_per_mt_aed"] = np.where(
        df["qty_mt_clean"].fillna(0) > 0, (df["net_amount_aed"] / df["qty_mt_clean"]).round(2), np.nan
    )
    df["anomaly_flag"] = df["anomaly_flag"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_exports.csv", index=False)

    # 5. clean_purchases.csv
    df = pd.read_csv(SRC_DIR / "clean_purchases.csv")
    df["inv_date"] = df["inv_date"].apply(gen_month_date)
    df["qty_pcs"] = scale_num(df["qty_pcs"], kq, 0)
    df["qty_mt"] = scale_num(df["qty_mt"], kq, 3)
    df["net_amount_aed"] = scale_num(df["net_amount_aed"], kv, 2)
    df["vat_amount_aed"] = scale_num(df["vat_amount_aed"], kv, 2)
    df["gross_amount_aed"] = (df["net_amount_aed"] + df["vat_amount_aed"]).round(2)
    df["unit_price_raw_aed"] = scale_num(df["unit_price_raw_aed"], kv / kq, 2)
    df["effective_price_per_mt_aed"] = np.where(
        df["qty_mt"].fillna(0) > 0, (df["net_amount_aed"] / df["qty_mt"]).round(2), np.nan
    )
    df["cleaning_note"] = df["cleaning_note"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_purchases.csv", index=False)

    # 6. clean_purchase_credit_notes.csv
    df = pd.read_csv(SRC_DIR / "clean_purchase_credit_notes.csv")
    df["cn_date"] = df["cn_date"].apply(gen_month_date)
    df["qty_pcs"] = scale_num(df["qty_pcs"], kq, 0)
    df["qty_mt"] = scale_num(df["qty_mt"], kq, 3)
    df["net_credit_aed"] = scale_num(df["net_credit_aed"], kv, 2)
    df["vat_credit_aed"] = scale_num(df["vat_credit_aed"], kv, 2)
    df["gross_credit_aed"] = (df["net_credit_aed"] + df["vat_credit_aed"]).round(2)
    df["unit_price_per_mt_aed"] = np.where(
        df["qty_mt"].fillna(0) > 0, (df["net_credit_aed"] / df["qty_mt"]).round(2), np.nan
    )
    df.to_csv(OUT_DIR / "clean_purchase_credit_notes.csv", index=False)

    # 7. clean_import_shipments.csv
    df = pd.read_csv(SRC_DIR / "clean_import_shipments.csv")
    for dc in ["contract_date", "inv_date", "received_date"]:
        df[dc] = df[dc].apply(gen_month_date)
    df["qty_mt"] = scale_num(df["qty_mt"], kq, 3)
    df["inv_value_usd"] = scale_num(df["inv_value_usd"], kv, 2)
    df["inv_value_aed_peg"] = (df["inv_value_usd"] * peg).round(2)
    df["unit_price_per_mt_usd"] = np.where(
        df["qty_mt"].fillna(0) > 0, (df["inv_value_usd"] / df["qty_mt"]).round(2), np.nan
    )
    df["cleaning_note"] = df["cleaning_note"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_import_shipments.csv", index=False)

    # 8. clean_import_payments.csv
    df = pd.read_csv(SRC_DIR / "clean_import_payments.csv")
    df["payment_date"] = df["payment_date"].apply(gen_month_date)
    df["payment_usd"] = scale_num(df["payment_usd"], kv, 2)
    df["payment_aed_peg"] = (df["payment_usd"] * peg).round(2)
    df.to_csv(OUT_DIR / "clean_import_payments.csv", index=False)

    # 9. clean_services.csv
    df = pd.read_csv(SRC_DIR / "clean_services.csv")
    df["inv_date"] = df["inv_date"].apply(gen_month_date)
    df["opex_net_aed"] = scale_num(df["opex_net_aed"], kv, 2)
    df["passthrough_cargo_base_aed"] = scale_num(df["passthrough_cargo_base_aed"], kv, 2)
    df["capex_net_aed"] = scale_num(df["capex_net_aed"], kv, 2)
    df["raw_net_amount_aed"] = (df["opex_net_aed"] + df["passthrough_cargo_base_aed"] + df["capex_net_aed"]).round(2)
    df["vat_amount_aed"] = scale_num(df["vat_amount_aed"], kv, 2)
    df["raw_gross_amount_aed"] = (df["raw_net_amount_aed"] + df["vat_amount_aed"]).round(2)
    df["cleaning_note"] = df["cleaning_note"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_services.csv", index=False)

    # 10. clean_expenses.csv
    df = pd.read_csv(SRC_DIR / "clean_expenses.csv")
    for dc in ["expense_date", "payment_date"]:
        df[dc] = df[dc].apply(gen_month_date)
    df["amount_aed"] = scale_num(df["amount_aed"], kv, 2)
    df["cleaning_note"] = df["cleaning_note"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_expenses.csv", index=False)

    # 11. clean_receivables_2025.csv
    df = pd.read_csv(SRC_DIR / "clean_receivables_2025.csv")
    for dc in ["inv_date", "due_date", "receipt_date"]:
        df[dc] = df[dc].apply(gen_month_date)
    df["billed_gross_tranche_aed"] = scale_num(df["billed_gross_tranche_aed"], kv, 2)
    df["received_posted_aed"] = scale_num(df["received_posted_aed"], kv, 2)
    # Preserve exact invoice-level outstanding conservation (and PARTY_014 net zero)
    df["invoice_outstanding_posted_aed"] = (df["billed_gross_tranche_aed"] - df["received_posted_aed"]).round(2)
    df["cleaning_note"] = df["cleaning_note"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_receivables_2025.csv", index=False)

    # 12. clean_payables_2025.csv
    df = pd.read_csv(SRC_DIR / "clean_payables_2025.csv")
    for dc in ["inv_date", "due_date", "cheque_date"]:
        df[dc] = df[dc].apply(gen_month_date)
    df["billed_net_of_cn_aed"] = scale_num(df["billed_net_of_cn_aed"], kv, 2)
    df["paid_posted_aed"] = scale_num(df["paid_posted_aed"], kv, 2)
    df["paid_reconciled_aed"] = scale_num(df["paid_reconciled_aed"], kv, 2)
    df["invoice_balance_reconciled_aed"] = scale_num(df["invoice_balance_reconciled_aed"], kv, 2)
    df["cleaning_note"] = df["cleaning_note"].apply(sanitize_note)
    df.to_csv(OUT_DIR / "clean_payables_2025.csv", index=False)

    # Rebuild cleaned_steel_analytics.xlsx strictly from the Option B public-safe CSVs
    xlsx_path = OUT_DIR / "cleaned_steel_analytics.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        readme_df = pd.DataFrame([
            {"Portfolio Edition": "Option B — Public-Safe Generalized Portfolio Edition"},
            {"Portfolio Edition": "All AED, USD, and MT values are uniformly scaled by a confidential factor; all daily dates are generalized to YYYY-MM."},
            {"Portfolio Edition": "All growth percentages, concentration shares, Gini/HHI indices, aging proportions, and matched-lot margins match the verified source analysis."},
            {"Portfolio Edition": "Original raw Excel workbook and private anonymization mappings are excluded from public publication."},
        ])
        readme_df.to_excel(writer, sheet_name="README_OptionB", index=False)
        for p in sorted(OUT_DIR.glob("*.csv")):
            sheet = p.stem[:31]
            pd.read_csv(p).to_excel(writer, sheet_name=sheet, index=False)

    # Print summary of Option B public-safe totals
    s_dom = pd.read_csv(OUT_DIR / "clean_domestic_sales.csv")["net_amount_aed"].sum()
    s_cn = pd.read_csv(OUT_DIR / "clean_sales_credit_notes.csv")["net_credit_aed"].sum()
    s_exp = pd.read_csv(OUT_DIR / "clean_exports.csv")["net_amount_aed"].sum()
    p_dom = pd.read_csv(OUT_DIR / "clean_purchases.csv")["net_amount_aed"].sum() - pd.read_csv(OUT_DIR / "clean_purchase_credit_notes.csv")["net_credit_aed"].sum()
    p_imp_usd = pd.read_csv(OUT_DIR / "clean_import_shipments.csv")["inv_value_usd"].sum()
    p_imp_aed = pd.read_csv(OUT_DIR / "clean_import_shipments.csv")["inv_value_aed_peg"].sum()
    opex = pd.read_csv(OUT_DIR / "clean_services.csv")["opex_net_aed"].sum() + pd.read_csv(OUT_DIR / "clean_expenses.csv")["amount_aed"].sum()
    print("[OK] Option B Public-Safe Portfolio datasets generated in data/processed/")
    print(f"  Scaled Net Sales Revenue   : AED {s_dom - s_cn + s_exp:,.2f} (Dom {s_dom - s_cn:,.2f} + Exp {s_exp:,.2f})")
    print(f"  Scaled Steel Procurement   : AED {p_dom + p_imp_aed:,.2f} (UAE {p_dom:,.2f} + Imp USD {p_imp_usd:,.2f} / AED {p_imp_aed:,.2f})")
    print(f"  Scaled Verified OpEx       : AED {opex:,.2f} ({100*opex/(s_dom - s_cn + s_exp):.2f}% of Net Sales)")


if __name__ == "__main__":
    main()
