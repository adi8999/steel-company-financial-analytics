"""Phase 1–2: Strict Decimal Transformer -> 18-Table Core + 7-Table DW (SK=-1, SCD2) + Marts."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from .config import (
    AGING_AS_OF_DATE,
    CLEAN_SQL_TABLES_DIR,
    CONCENTRATION_WARN_PCT,
    CORE_TABLES,
    PARTIAL_CUTOFF_DATE,
    PARTIAL_MONTH_YM,
    RECON_TOL_AED,
    USD_AED_PEG,
    VAT_RATE_PCT,
)
from .decimal_utils import ZERO, dumps_canonical, q_aed, q_aed2, q_mt, sha256_text, to_decimal


@dataclass
class WarehouseBundle:
    core_tables: dict[str, list[dict[str, Any]]]
    dw_config_rules: list[dict[str, Any]]
    dw_dim_calendar: list[dict[str, Any]]
    dw_dim_counterparty: list[dict[str, Any]]
    dw_dim_product_category: list[dict[str, Any]]
    dw_fact_sales: list[dict[str, Any]]
    dw_fact_procurement: list[dict[str, Any]]
    dw_fact_expenses: list[dict[str, Any]]
    dw_fact_balances: list[dict[str, Any]]


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _date_sk(date_str: str | None) -> int:
    if not date_str:
        return -1
    s = str(date_str).strip()[:10]
    if len(s) != 10 or s[4] != "-" or s[7] != "-":
        return -1
    return int(s.replace("-", ""))


def _aging_bucket(due_str: str | None, bal: Decimal) -> tuple[int | None, str]:
    if bal <= Decimal("0.005"):
        return 0, "SETTLED"
    if not due_str:
        return None, "NO_DUE_DATE"
    try:
        due = datetime.strptime(due_str[:10], "%Y-%m-%d").date()
    except ValueError:
        return None, "NO_DUE_DATE"
    days = (AGING_AS_OF_DATE - due).days
    if days <= 0:
        return days, "NOT_YET_DUE"
    if days <= 30:
        return days, "0_30"
    if days <= 60:
        return days, "31_60"
    if days <= 90:
        return days, "61_90"
    return days, "OVER_90"


def _build_dim_calendar(start: date = date(2025, 1, 1), end: date = date(2026, 12, 31)) -> list[dict[str, Any]]:
    rows = [
        {
            "date_sk": -1,
            "calendar_date": None,
            "year_num": None,
            "quarter_num": None,
            "quarter_label": "UNKNOWN",
            "month_num": None,
            "month_name": "Unknown",
            "year_month": "0000-00",
            "month_label": "Unknown",
            "is_partial_month": 0,
            "is_matched_yoy_month": 0,
        }
    ]
    d = start
    while d <= end:
        ym = d.strftime("%Y-%m")
        q = (d.month - 1) // 3 + 1
        is_partial = 1 if ym == PARTIAL_MONTH_YM else 0
        is_yoy = 1 if d.month in (5, 6, 7, 8) else 0
        rows.append(
            {
                "date_sk": int(d.strftime("%Y%m%d")),
                "calendar_date": d.isoformat(),
                "year_num": d.year,
                "quarter_num": q,
                "quarter_label": f"{d.year}-Q{q}" + ("*" if ym == PARTIAL_MONTH_YM else ""),
                "month_num": d.month,
                "month_name": d.strftime("%b"),
                "year_month": ym,
                "month_label": d.strftime("%b %Y") + ("*" if is_partial else ""),
                "is_partial_month": is_partial,
                "is_matched_yoy_month": is_yoy,
            }
        )
        d += timedelta(days=1)
    return rows


def build_warehouse_bundle(batch_id: str, core_dir: Path = CLEAN_SQL_TABLES_DIR) -> WarehouseBundle:
    """Load canonical 18-table core CSVs using strict Decimal & transform into 7-table DW."""
    core_tables: dict[str, list[dict[str, Any]]] = {}
    for tbl in CORE_TABLES:
        csv_path = core_dir / f"{tbl}.csv"
        if not csv_path.exists():
            raise FileNotFoundError(f"Missing core table CSV: {csv_path}")
        raw_rows = _read_csv(csv_path)
        for r in raw_rows:
            r["_batch_id"] = batch_id
        core_tables[tbl] = raw_rows

    # ── dw_config_rules ─────────────────────────────────────────────────────
    dw_config_rules = [
        {"rule_key": "vat_rate_pct", "rule_value_num": str(VAT_RATE_PCT), "rule_value_text": None, "rule_description": "Standard UAE Output/Input VAT rate (%)", "effective_from": "2018-01-01"},
        {"rule_key": "usd_aed_peg", "rule_value_num": str(USD_AED_PEG), "rule_value_text": None, "rule_description": "Official UAE Central Bank fixed USD->AED peg", "effective_from": "1997-11-22"},
        {"rule_key": "concentration_warn_pct", "rule_value_num": str(CONCENTRATION_WARN_PCT), "rule_value_text": None, "rule_description": "Top-5 concentration alert threshold (%)", "effective_from": "2025-01-01"},
        {"rule_key": "partial_cutoff_date", "rule_value_num": None, "rule_value_text": PARTIAL_CUTOFF_DATE, "rule_description": "Last recorded date inside partial month 2026-09*", "effective_from": PARTIAL_CUTOFF_DATE},
        {"rule_key": "aging_as_of_date", "rule_value_num": None, "rule_value_text": AGING_AS_OF_DATE.isoformat(), "rule_description": "AR/AP aging reference date (2025 domestic only)", "effective_from": AGING_AS_OF_DATE.isoformat()},
        {"rule_key": "reconciliation_tol_aed", "rule_value_num": str(RECON_TOL_AED), "rule_value_text": None, "rule_description": "Sub-cent 5% VAT rounding tolerance (AED)", "effective_from": "2025-01-01"},
    ]

    # ── 1. dim_calendar (SK = -1 + continuous daily 2025-01-01..2026-12-31) ─
    dw_dim_calendar = _build_dim_calendar()

    # ── 2. dim_counterparty (SK = -1 + SCD Type 2 versioning) ───────────────
    dw_dim_counterparty: list[dict[str, Any]] = [
        {
            "counterparty_sk": -1,
            "party_id": "UNKNOWN",
            "party_display_name": "Unknown / Unassigned Party",
            "primary_role": "UNKNOWN",
            "country": "UNKNOWN",
            "uae_emirate": "UNKNOWN",
            "is_customer": 0,
            "is_supplier": 0,
            "is_dual_role_trader": 0,
            "row_hash": "0" * 64,
            "valid_from": "1900-01-01",
            "valid_to": "9999-12-31",
            "is_current": 1,
        }
    ]
    party_sk_map: dict[str, int] = {}
    for idx, r in enumerate(sorted(core_tables["dim_counterparties"], key=lambda x: x["party_id"]), start=1):
        is_supp = 1 if (r.get("is_domestic_supplier") == "1" or r.get("is_overseas_supplier") == "1") else 0
        attrs = {
            "party_display_name": r.get("party_display_name", ""),
            "primary_role": r.get("primary_role", "UNKNOWN"),
            "country": r.get("country") or "UAE",
            "uae_emirate": r.get("uae_emirate") or "",
            "is_customer": int(r.get("is_customer") or 0),
            "is_supplier": is_supp,
            "is_dual_role_trader": int(r.get("is_dual_role_trader") or 0),
        }
        dw_dim_counterparty.append(
            {
                "counterparty_sk": idx,
                "party_id": r["party_id"],
                **attrs,
                "row_hash": sha256_text(dumps_canonical(attrs)),
                "valid_from": "2025-01-01",
                "valid_to": "9999-12-31",
                "is_current": 1,
            }
        )
        party_sk_map[r["party_id"]] = idx

    # ── 3. dim_product_category (SK = -1 + SCD Type 2 versioning) ───────────
    prod_keys: set[tuple[str, str]] = set()
    for tbl in ("domestic_sales_lines", "sales_credit_notes", "export_lines", "purchase_lines", "purchase_credit_notes", "import_shipments"):
        for r in core_tables[tbl]:
            cat = (r.get("product_category") or "Unspecified").strip() or "Unspecified"
            grd = (r.get("steel_grade") or "Unspecified").strip() or "Unspecified"
            prod_keys.add((cat, grd))

    dw_dim_product_category: list[dict[str, Any]] = [
        {
            "product_sk": -1,
            "product_nk": "UNKNOWN|UNKNOWN",
            "product_category": "Unspecified / Summary Line",
            "steel_grade": "Unspecified",
            "product_family": "UNKNOWN",
            "row_hash": "0" * 64,
            "valid_from": "1900-01-01",
            "valid_to": "9999-12-31",
            "is_current": 1,
        }
    ]
    prod_sk_map: dict[tuple[str, str], int] = {}
    for idx, (cat, grd) in enumerate(sorted(prod_keys), start=1):
        fam = "FLAT_HR" if "HR" in cat.upper() or "HOT-ROLLED" in cat.upper() else ("COATED_GI" if "GI" in cat.upper() or "GALV" in cat.upper() else ("MILD_STEEL" if "MILD" in cat.upper() else "OTHER_SUMMARY"))
        nk = f"{cat}|{grd}"
        attrs = {"product_category": cat, "steel_grade": grd, "product_family": fam}
        dw_dim_product_category.append(
            {
                "product_sk": idx,
                "product_nk": nk,
                **attrs,
                "row_hash": sha256_text(dumps_canonical(attrs)),
                "valid_from": "2025-01-01",
                "valid_to": "9999-12-31",
                "is_current": 1,
            }
        )
        prod_sk_map[(cat, grd)] = idx

    def _p_sk(r: dict[str, Any]) -> int:
        cat = (r.get("product_category") or "Unspecified").strip() or "Unspecified"
        grd = (r.get("steel_grade") or "Unspecified").strip() or "Unspecified"
        return prod_sk_map.get((cat, grd), -1)

    # ── 4. fact_sales_unified (Credit Notes signed NEGATIVE!) ───────────────
    dw_fact_sales: list[dict[str, Any]] = []
    for r in core_tables["domestic_sales_lines"]:
        net = q_aed(to_decimal(r["net_amount_aed"], ZERO))
        vat = q_aed(to_decimal(r["vat_amount_aed"], ZERO))
        gro = q_aed(to_decimal(r["gross_amount_aed"], ZERO))
        dw_fact_sales.append(
            {
                "sales_fact_id": f"DOM_{r['sales_line_id']}",
                "date_sk": _date_sk(r.get("inv_date") or r.get("reporting_month")),
                "counterparty_sk": party_sk_map.get(r.get("customer_party_id", ""), -1),
                "product_sk": _p_sk(r),
                "document_no": r["document_no"],
                "sales_stream": r["document_type"],  # TAX_INVOICE | DELIVERY_NOTE
                "market_type": "DOMESTIC_UAE",
                "destination_country": "UAE",
                "uae_emirate": r.get("customer_emirate") or "",
                "vat_rate_pct": str(VAT_RATE_PCT),
                "qty_mt": str(q_mt(to_decimal(r.get("qty_mt_clean")))) if to_decimal(r.get("qty_mt_clean")) is not None else None,
                "net_amount_aed": str(net),
                "vat_amount_aed": str(vat),
                "gross_amount_aed": str(gro),
                "is_suspected_dup_key": int(r.get("is_suspected_duplicate_key") or 0),
                "_batch_id": batch_id,
            }
        )
    for r in core_tables["sales_credit_notes"]:
        net = q_aed(-to_decimal(r["net_credit_aed"], ZERO))
        vat = q_aed(-to_decimal(r["vat_credit_aed"], ZERO))
        gro = q_aed(-to_decimal(r["gross_credit_aed"], ZERO))
        dw_fact_sales.append(
            {
                "sales_fact_id": f"SCN_{r['sales_cn_line_id']}",
                "date_sk": _date_sk(r.get("cn_date") or r.get("reporting_month")),
                "counterparty_sk": party_sk_map.get(r.get("customer_party_id", ""), -1),
                "product_sk": _p_sk(r),
                "document_no": r["credit_note_no"],
                "sales_stream": "SALES_CN",
                "market_type": "DOMESTIC_UAE",
                "destination_country": "UAE",
                "uae_emirate": r.get("customer_emirate") or "",
                "vat_rate_pct": str(VAT_RATE_PCT),
                "qty_mt": None,
                "net_amount_aed": str(net),
                "vat_amount_aed": str(vat),
                "gross_amount_aed": str(gro),
                "is_suspected_dup_key": 0,
                "_batch_id": batch_id,
            }
        )
    for r in core_tables["export_lines"]:
        net = q_aed(to_decimal(r["net_amount_aed"], ZERO))
        vat = q_aed(to_decimal(r["vat_amount_aed"], ZERO))
        gro = q_aed(to_decimal(r["gross_amount_aed"], ZERO))
        dw_fact_sales.append(
            {
                "sales_fact_id": f"EXP_{r['export_line_id']}",
                "date_sk": _date_sk(r.get("inv_date") or r.get("reporting_month")),
                "counterparty_sk": party_sk_map.get(r.get("customer_party_id", ""), -1),
                "product_sk": _p_sk(r),
                "document_no": r["export_inv_no"],
                "sales_stream": "EXPORT_0PCT",
                "market_type": "EXPORT_GCC",
                "destination_country": r.get("destination_country") or "Saudi Arabia",
                "uae_emirate": "",
                "vat_rate_pct": "0.000000",
                "qty_mt": str(q_mt(to_decimal(r.get("qty_mt_clean")))) if to_decimal(r.get("qty_mt_clean")) is not None else None,
                "net_amount_aed": str(net),
                "vat_amount_aed": str(vat),
                "gross_amount_aed": str(gro),
                "is_suspected_dup_key": 0,
                "_batch_id": batch_id,
            }
        )

    # ── 5. fact_procurement_unified (Physical Stock ≠ Open POs!) ────────────
    dw_fact_procurement: list[dict[str, Any]] = []
    for r in core_tables["purchase_lines"]:
        dw_fact_procurement.append(
            {
                "procurement_fact_id": f"PUR_{r['purchase_line_id']}",
                "date_sk": _date_sk(r.get("inv_date") or r.get("reporting_month")),
                "counterparty_sk": party_sk_map.get(r.get("supplier_party_id", ""), -1),
                "product_sk": _p_sk(r),
                "document_no": r["supplier_inv_no"],
                "procurement_stream": "LOCAL_PURCHASE",
                "inventory_bucket": "LOCAL_AED",
                "cargo_status": "RECEIVED",
                "origin_country": "UAE",
                "original_currency": "AED",
                "qty_mt": str(q_mt(to_decimal(r.get("qty_mt")))) if to_decimal(r.get("qty_mt")) is not None else None,
                "amount_usd": None,
                "net_amount_aed": str(q_aed(to_decimal(r["net_amount_aed"], ZERO))),
                "vat_amount_aed": str(q_aed(to_decimal(r["vat_amount_aed"], ZERO))),
                "gross_amount_aed": str(q_aed(to_decimal(r["gross_amount_aed"], ZERO))),
                "_batch_id": batch_id,
            }
        )
    for r in core_tables["purchase_credit_notes"]:
        mt_val = to_decimal(r.get("qty_mt"))
        dw_fact_procurement.append(
            {
                "procurement_fact_id": f"PCN_{r['purchase_cn_line_id']}",
                "date_sk": _date_sk(r.get("cn_date") or r.get("reporting_month")),
                "counterparty_sk": party_sk_map.get(r.get("supplier_party_id", ""), -1),
                "product_sk": _p_sk(r),
                "document_no": r["credit_note_no"],
                "procurement_stream": "PURCHASE_CN",
                "inventory_bucket": "LOCAL_AED",
                "cargo_status": "CREDIT_NOTE",
                "origin_country": "UAE",
                "original_currency": "AED",
                "qty_mt": str(q_mt(-mt_val)) if mt_val is not None else None,
                "amount_usd": None,
                "net_amount_aed": str(q_aed(-to_decimal(r["net_credit_aed"], ZERO))),
                "vat_amount_aed": str(q_aed(-to_decimal(r["vat_credit_aed"], ZERO))),
                "gross_amount_aed": str(q_aed(-to_decimal(r["gross_credit_aed"], ZERO))),
                "_batch_id": batch_id,
            }
        )
    for r in core_tables["import_shipments"]:
        tag = (r.get("stock_disposition_tag") or "").strip().upper()
        if tag == "IN STOCK JAN-26":
            bucket = "PHYSICAL_STOCK"
        elif tag == "OPEN_ORDER":
            bucket = "OPEN_ORDER"
        elif tag == "SOLD":
            bucket = "SOLD"
        else:
            bucket = "RECEIVED_UNSPECIFIED"
        usd = q_aed(to_decimal(r["inv_value_usd"], ZERO))
        aed = q_aed(to_decimal(r["inv_value_aed_peg"], ZERO))
        dw_fact_procurement.append(
            {
                "procurement_fact_id": f"IMP_{r['import_shipment_id']}",
                "date_sk": _date_sk(r.get("inv_date") or r.get("reporting_month") or r.get("contract_date")),
                "counterparty_sk": party_sk_map.get(r.get("supplier_party_id", ""), -1),
                "product_sk": _p_sk(r),
                "document_no": r.get("mill_inv_no") or r["contract_key"],
                "procurement_stream": "OVERSEAS_IMPORT",
                "inventory_bucket": bucket,
                "cargo_status": r.get("cargo_status") or "UNKNOWN",
                "origin_country": r.get("origin_country") or "Overseas",
                "original_currency": "USD",
                "qty_mt": str(q_mt(to_decimal(r.get("qty_mt")))) if to_decimal(r.get("qty_mt")) is not None else None,
                "amount_usd": str(usd),
                "net_amount_aed": str(aed),
                "vat_amount_aed": "0.0000",
                "gross_amount_aed": str(aed),
                "_batch_id": batch_id,
            }
        )

    # ── 6. fact_expenses_unified (OpEx ≠ Pass-Through ≠ CapEx!) ─────────────
    dw_fact_expenses: list[dict[str, Any]] = []
    for r in core_tables["operating_expenses"]:
        amt = q_aed(to_decimal(r["amount_aed"], ZERO))
        dw_fact_expenses.append(
            {
                "expense_fact_id": f"OPX_{r['expense_id']}",
                "date_sk": _date_sk(r.get("expense_date") or r.get("reporting_month")),
                "counterparty_sk": party_sk_map.get(r.get("vendor_party_id", ""), -1),
                "document_no": r.get("voucher_no") or "",
                "cost_stream": "DIRECT_OPEX",
                "expense_category": r.get("expense_category") or "General",
                "accounting_treatment": "VERIFIED_OPEX",
                "verified_opex_aed": str(amt),
                "passthrough_excluded_aed": "0.0000",
                "capex_excluded_aed": "0.0000",
                "raw_net_aed": str(amt),
                "_batch_id": batch_id,
            }
        )
    for r in core_tables["service_lines"]:
        acct = r.get("accounting_treatment") or "DIRECT_LOGISTICS_OPEX"
        opex = q_aed(to_decimal(r.get("opex_net_aed"), ZERO))
        pt = q_aed(to_decimal(r.get("passthrough_cargo_base_aed"), ZERO))
        capex = q_aed(to_decimal(r.get("capex_net_aed"), ZERO))
        raw = q_aed(to_decimal(r.get("raw_net_amount_aed"), ZERO))
        if acct == "CAPEX_FIXED_ASSET":
            treat = "CAPEX_EXCLUDED"
        elif acct == "OPEX_AND_PASSTHROUGH_CLEARING":
            treat = "PASSTHROUGH_SPLIT"
        else:
            treat = "VERIFIED_OPEX"
        dw_fact_expenses.append(
            {
                "expense_fact_id": f"SRV_{r['service_line_id']}",
                "date_sk": _date_sk(r.get("inv_date") or r.get("reporting_month")),
                "counterparty_sk": party_sk_map.get(r.get("vendor_party_id", ""), -1),
                "document_no": r.get("service_inv_no") or "",
                "cost_stream": "LOGISTICS_SERVICES",
                "expense_category": r.get("service_category") or "General Service",
                "accounting_treatment": treat,
                "verified_opex_aed": str(opex),
                "passthrough_excluded_aed": str(pt),
                "capex_excluded_aed": str(capex),
                "raw_net_aed": str(raw),
                "_batch_id": batch_id,
            }
        )

    # ── 7. fact_payments_and_balances (AR/AP 2025 + Import USD Wires) ───────
    dw_fact_balances: list[dict[str, Any]] = []
    for r in core_tables["receivables_2025"]:
        bal = q_aed(to_decimal(r["invoice_outstanding_posted_aed"], ZERO))
        days, bucket = _aging_bucket(r.get("due_date"), bal)
        dw_fact_balances.append(
            {
                "balance_fact_id": f"AR_{r['ar_line_id']}",
                "date_sk": _date_sk(r.get("inv_date")),
                "due_date_sk": _date_sk(r.get("due_date")),
                "counterparty_sk": party_sk_map.get(r.get("customer_party_id", ""), -1),
                "ledger_type": "AR_2025_DOMESTIC",
                "document_no": r["sales_inv_no"],
                "status_clean": r["reconciled_collection_status"],
                "aging_bucket": bucket,
                "days_past_due": days,
                "billed_aed": str(q_aed(to_decimal(r["billed_gross_tranche_aed"], ZERO))),
                "settled_aed": str(q_aed(to_decimal(r["received_posted_aed"], ZERO))),
                "outstanding_aed": str(bal),
                "payment_usd": None,
                "_batch_id": batch_id,
            }
        )
    for r in core_tables["payables_2025"]:
        bal = q_aed(to_decimal(r["invoice_balance_reconciled_aed"], ZERO))
        days, bucket = _aging_bucket(r.get("due_date"), bal)
        dw_fact_balances.append(
            {
                "balance_fact_id": f"AP_{r['ap_line_id']}",
                "date_sk": _date_sk(r.get("inv_date")),
                "due_date_sk": _date_sk(r.get("due_date")),
                "counterparty_sk": party_sk_map.get(r.get("supplier_party_id", ""), -1),
                "ledger_type": "AP_2025_DOMESTIC",
                "document_no": r["supplier_inv_no"],
                "status_clean": r["reconciled_payment_status"],
                "aging_bucket": bucket,
                "days_past_due": days,
                "billed_aed": str(q_aed(to_decimal(r["billed_net_of_cn_aed"], ZERO))),
                "settled_aed": str(q_aed(to_decimal(r["paid_reconciled_aed"], ZERO))),
                "outstanding_aed": str(bal),
                "payment_usd": None,
                "_batch_id": batch_id,
            }
        )
    for r in core_tables["import_payments"]:
        usd = q_aed(to_decimal(r["payment_usd"], ZERO))
        aed = q_aed(to_decimal(r["payment_aed_peg"], ZERO))
        dw_fact_balances.append(
            {
                "balance_fact_id": f"IMPW_{r['import_payment_id']}",
                "date_sk": _date_sk(r.get("payment_date") or r.get("reporting_month")),
                "due_date_sk": -1,
                "counterparty_sk": party_sk_map.get(r.get("supplier_party_id", ""), -1),
                "ledger_type": "IMPORT_WIRE_USD",
                "document_no": r["contract_key"],
                "status_clean": r.get("payment_type") or "WIRE_PAID",
                "aging_bucket": "SETTLED",
                "days_past_due": 0,
                "billed_aed": "0.0000",
                "settled_aed": str(aed),
                "outstanding_aed": "0.0000",
                "payment_usd": str(usd),
                "_batch_id": batch_id,
            }
        )

    return WarehouseBundle(
        core_tables=core_tables,
        dw_config_rules=dw_config_rules,
        dw_dim_calendar=dw_dim_calendar,
        dw_dim_counterparty=dw_dim_counterparty,
        dw_dim_product_category=dw_dim_product_category,
        dw_fact_sales=dw_fact_sales,
        dw_fact_procurement=dw_fact_procurement,
        dw_fact_expenses=dw_fact_expenses,
        dw_fact_balances=dw_fact_balances,
    )
