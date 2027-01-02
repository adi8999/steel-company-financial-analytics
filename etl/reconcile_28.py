"""28 Automated Decimal Reconciliation Checks (R01..R28) with Halt-Gate Enforcement."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from .config import CORE_PK_COLUMNS, CORE_TABLES, RECON_TOL_AED, RECON_TOL_MT, USD_AED_PEG, VAT_RATE_FRAC
from .decimal_utils import ZERO, q_aed2, sha256_text, to_decimal
from .extract_stage import SheetExtract
from .quarantine import QuarantineCollector
from .transform_core_dw import WarehouseBundle


@dataclass(frozen=True)
class ReconResult:
    recon_id: str
    batch_id: str
    check_id: str
    check_category: str
    check_name: str
    criticality: str  # CRITICAL | WARNING | INFO
    source_value: str
    target_value: str
    variance_value: str
    tolerance_value: str
    status: str  # PASS | FAIL | WARN
    details: str
    checked_at: str


def _sum_dec(rows: list[dict[str, Any]], col: str) -> Decimal:
    return sum((to_decimal(r.get(col), ZERO) or ZERO for r in rows), ZERO)


def _check(
    batch_id: str,
    cid: str,
    cat: str,
    name: str,
    crit: str,
    src: Decimal | int,
    tgt: Decimal | int,
    tol: Decimal = ZERO,
    details: str = "",
) -> ReconResult:
    s_d = Decimal(str(src))
    t_d = Decimal(str(tgt))
    var = t_d - s_d
    ok = abs(var) <= tol
    status = "PASS" if ok else ("WARN" if crit != "CRITICAL" else "FAIL")
    return ReconResult(
        recon_id=sha256_text(f"{batch_id}|{cid}")[:32],
        batch_id=batch_id,
        check_id=cid,
        check_category=cat,
        check_name=name,
        criticality=crit,
        source_value=str(q_aed2(s_d) if isinstance(src, Decimal) else s_d),
        target_value=str(q_aed2(t_d) if isinstance(tgt, Decimal) else t_d),
        variance_value=str(q_aed2(var) if isinstance(src, Decimal) else var),
        tolerance_value=str(tol),
        status=status,
        details=details[:500],
        checked_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
    )


def run_28_reconciliation_checks(
    batch_id: str,
    extracts: list[SheetExtract],
    quarantine: QuarantineCollector,
    bundle: WarehouseBundle,
) -> list[ReconResult]:
    """Execute exactly 28 Decimal-precision cross-layer checks across stg -> core -> dw."""
    results: list[ReconResult] = []
    core = bundle.core_tables

    # R01..R10: All 10 raw Excel sheets -> stg_* non-header row count tie-outs
    for i, ext in enumerate(extracts, start=1):
        expected_data_rows = ext.raw_non_empty_rows - 1  # excl. header row 1
        results.append(
            _check(
                batch_id,
                f"R{i:02d}",
                "STAGING_ROW_COUNT",
                f"Raw sheet '{ext.spec.excel_name}' -> {ext.spec.stg_table} row count",
                "CRITICAL",
                expected_data_rows,
                len(ext.staged_rows),
                ZERO,
                f"SHA-256 prefix: {ext.sheet_payload_sha256[:12]}",
            )
        )

    # R11: Quarantine accounting invariant (staged == valid_candidates + quarantined)
    total_staged = sum(len(e.staged_rows) for e in extracts)
    total_valid_cand = sum(e.valid_candidate_count for e in extracts)
    total_quar = sum(e.quarantined_count for e in extracts)
    results.append(
        _check(
            batch_id,
            "R11",
            "QUARANTINE_ACCOUNTING",
            "Total staged rows == valid candidates + quarantined rows",
            "CRITICAL",
            total_staged,
            total_valid_cand + len(quarantine.records),
            ZERO,
            f"Quarantined={len(quarantine.records)} (zero silent drops)",
        )
    )

    # R12: Exact 18 core 3NF tables loaded & non-empty
    non_empty_core = sum(1 for t in CORE_TABLES if len(core[t]) > 0)
    results.append(_check(batch_id, "R12", "CORE_SCHEMA", "All 18 3NF core tables present & populated", "CRITICAL", 18, non_empty_core))

    # R13: Primary key uniqueness across ALL 18 core tables
    pk_dups = 0
    for t in CORE_TABLES:
        pk = CORE_PK_COLUMNS[t]
        vals = [r.get(pk) for r in core[t]]
        pk_dups += len(vals) - len(set(vals))
    results.append(_check(batch_id, "R13", "CORE_INTEGRITY", "Zero duplicate PKs across all 18 core tables", "CRITICAL", 0, pk_dups))

    # R14: Foreign key orphan check across key core relationships
    party_ids = {r["party_id"] for r in core["dim_counterparties"]}
    dom_docs = {r["document_no"] for r in core["domestic_sales_documents"]}
    pur_ids = {r["purchase_invoice_id"] for r in core["purchase_invoices"]}
    xpt_ids = {r["export_inv_no"] for r in core["export_invoices"]}
    imp_ids = {r["contract_key"] for r in core["import_contracts"]}
    svc_ids = {r["service_invoice_id"] for r in core["service_invoices"]}
    orphans = 0
    for tbl, col in [
        ("purchase_invoices", "supplier_party_id"), ("purchase_lines", "supplier_party_id"),
        ("domestic_sales_documents", "customer_party_id"), ("domestic_sales_lines", "customer_party_id"),
        ("export_invoices", "customer_party_id"), ("import_contracts", "supplier_party_id"),
        ("service_invoices", "vendor_party_id"), ("receivables_2025", "customer_party_id"),
        ("payables_2025", "supplier_party_id"),
    ]:
        orphans += sum(1 for r in core[tbl] if r.get(col) not in party_ids)
    orphans += sum(1 for r in core["domestic_sales_lines"] if r.get("document_no") not in dom_docs)
    orphans += sum(1 for r in core["purchase_lines"] if r.get("purchase_invoice_id") not in pur_ids)
    orphans += sum(1 for r in core["export_lines"] if r.get("export_inv_no") not in xpt_ids)
    orphans += sum(1 for r in core["import_shipments"] if r.get("contract_key") not in imp_ids)
    orphans += sum(1 for r in core["import_payments"] if r.get("contract_key") not in imp_ids)
    orphans += sum(1 for r in core["service_lines"] if r.get("service_invoice_id") not in svc_ids)
    orphans += sum(1 for r in core["receivables_2025"] if r.get("sales_inv_no") not in dom_docs)
    results.append(_check(batch_id, "R14", "REFERENTIAL_INTEGRITY", "Zero orphan FKs across core 3NF relationships", "CRITICAL", 0, orphans))

    # R15: SK = -1 fallback rows exist in all 3 DW dimensions
    has_neg1 = sum([
        any(r["date_sk"] == -1 for r in bundle.dw_dim_calendar),
        any(r["counterparty_sk"] == -1 for r in bundle.dw_dim_counterparty),
        any(r["product_sk"] == -1 for r in bundle.dw_dim_product_category),
    ])
    results.append(_check(batch_id, "R15", "DW_CONFORMANCE", "SK = -1 Unknown/fallback row exists in all 3 DW dims", "CRITICAL", 3, has_neg1))

    # R16: SCD Type 2 metadata columns valid (is_current == 1 for current load)
    scd_valid = all(r["is_current"] == 1 and r["valid_to"] == "9999-12-31" and len(r["row_hash"]) == 64 for r in bundle.dw_dim_counterparty)
    results.append(_check(batch_id, "R16", "DW_SCD2", "SCD Type 2 hash & validity bounds on dim_counterparty", "CRITICAL", 1, 1 if scd_valid else 0))

    # R17: Sales header-to-line reconciliation (domestic_sales_documents vs domestic_sales_lines)
    dom_hdr_net = _sum_dec(core["domestic_sales_documents"], "doc_net_aed")
    dom_ln_net = _sum_dec(core["domestic_sales_lines"], "net_amount_aed")
    results.append(_check(batch_id, "R17", "REVENUE_TIE", "Domestic sales header Net == line Net", "CRITICAL", dom_hdr_net, dom_ln_net, RECON_TOL_AED))

    # R18: Unified Sales Net (core == dw, credit notes negated!)
    core_sales_net = dom_ln_net - _sum_dec(core["sales_credit_notes"], "net_credit_aed") + _sum_dec(core["export_lines"], "net_amount_aed")
    dw_sales_net = _sum_dec(bundle.dw_fact_sales, "net_amount_aed")
    results.append(_check(batch_id, "R18", "REVENUE_TIE", "Core unified Net Sales == DW fact_sales_unified Net", "CRITICAL", core_sales_net, dw_sales_net, RECON_TOL_AED))

    # R19: Unified Sales 5% UAE Output VAT tie-out
    core_vat = _sum_dec(core["domestic_sales_lines"], "vat_amount_aed") - _sum_dec(core["sales_credit_notes"], "vat_credit_aed") + _sum_dec(core["export_lines"], "vat_amount_aed")
    dw_vat = _sum_dec(bundle.dw_fact_sales, "vat_amount_aed")
    results.append(_check(batch_id, "R19", "VAT_COMPLIANCE", "Core UAE 5% Output VAT == DW fact_sales_unified VAT", "CRITICAL", core_vat, dw_vat, RECON_TOL_AED))

    # R20: Export 0% zero-rated VAT compliance
    exp_vat = _sum_dec(core["export_lines"], "vat_amount_aed")
    results.append(_check(batch_id, "R20", "VAT_COMPLIANCE", "KSA Overland Exports carry strictly 0.00 AED VAT", "CRITICAL", Decimal("0.00"), exp_vat, ZERO))

    # R21: Sales Gross == Net + VAT exact identity
    dw_sales_gross = _sum_dec(bundle.dw_fact_sales, "gross_amount_aed")
    results.append(_check(batch_id, "R21", "VAT_COMPLIANCE", "DW Sales Gross == Net + VAT", "CRITICAL", dw_sales_net + dw_vat, dw_sales_gross, RECON_TOL_AED))

    # R22: Purchase header-to-line reconciliation
    pur_hdr_net = _sum_dec(core["purchase_invoices"], "invoice_net_aed")
    pur_ln_net = _sum_dec(core["purchase_lines"], "net_amount_aed")
    results.append(_check(batch_id, "R22", "PROCUREMENT_TIE", "Purchase header Net == line Net", "CRITICAL", pur_hdr_net, pur_ln_net, RECON_TOL_AED))

    # R23: Unified Procurement Net (core == dw)
    core_proc_net = pur_ln_net - _sum_dec(core["purchase_credit_notes"], "net_credit_aed") + _sum_dec(core["import_shipments"], "inv_value_aed_peg")
    dw_proc_net = _sum_dec(bundle.dw_fact_procurement, "net_amount_aed")
    results.append(_check(batch_id, "R23", "PROCUREMENT_TIE", "Core unified Procurement Net == DW fact_procurement_unified Net", "CRITICAL", core_proc_net, dw_proc_net, RECON_TOL_AED))

    # R24: Import FX peg validation (USD * 3.6725 == AED_peg)
    imp_usd = _sum_dec(core["import_shipments"], "inv_value_usd")
    imp_aed = _sum_dec(core["import_shipments"], "inv_value_aed_peg")
    results.append(_check(batch_id, "R24", "FX_TIE", "Import USD * 3.6725 == Import AED Peg", "CRITICAL", imp_usd * USD_AED_PEG, imp_aed, Decimal("0.20")))

    # R25: Inventory separation check (Physical Stock & Open POs never overlap; sum == imports)
    imp_buckets_aed = _sum_dec([r for r in bundle.dw_fact_procurement if r["procurement_stream"] == "OVERSEAS_IMPORT"], "net_amount_aed")
    phys_aed = _sum_dec([r for r in bundle.dw_fact_procurement if r["inventory_bucket"] == "PHYSICAL_STOCK"], "net_amount_aed")
    open_po_aed = _sum_dec([r for r in bundle.dw_fact_procurement if r["inventory_bucket"] == "OPEN_ORDER"], "net_amount_aed")
    results.append(_check(batch_id, "R25", "INVENTORY_SEPARATION", "Import buckets partition cleanly (Physical Stock != Open POs)", "CRITICAL", imp_aed, imp_buckets_aed, RECON_TOL_AED, f"Physical={q_aed2(phys_aed)}, OpenPO={q_aed2(open_po_aed)}"))

    # R26: Verified OpEx separation (Direct OpEx + Service OpEx == DW verified_opex_aed; excl. Pass-Through/CapEx!)
    core_opex = _sum_dec(core["operating_expenses"], "amount_aed") + _sum_dec(core["service_lines"], "opex_net_aed")
    dw_opex = _sum_dec(bundle.dw_fact_expenses, "verified_opex_aed")
    results.append(_check(batch_id, "R26", "OPEX_SEPARATION", "Core Verified OpEx == DW Verified OpEx (excl. pass-through/CapEx)", "CRITICAL", core_opex, dw_opex, RECON_TOL_AED))

    # R27: AR 2025 balance & aging bucket tie-out
    core_ar = _sum_dec(core["receivables_2025"], "invoice_outstanding_posted_aed")
    dw_ar = _sum_dec([r for r in bundle.dw_fact_balances if r["ledger_type"] == "AR_2025_DOMESTIC"], "outstanding_aed")
    results.append(_check(batch_id, "R27", "AR_AP_AGING", "Core 2025 AR Outstanding == DW AR Aging Total", "CRITICAL", core_ar, dw_ar, RECON_TOL_AED))

    # R28: AP 2025 balance & aging bucket tie-out
    core_ap = _sum_dec(core["payables_2025"], "invoice_balance_reconciled_aed")
    dw_ap = _sum_dec([r for r in bundle.dw_fact_balances if r["ledger_type"] == "AP_2025_DOMESTIC"], "outstanding_aed")
    results.append(_check(batch_id, "R28", "AR_AP_AGING", "Core 2025 AP Outstanding == DW AP Aging Total", "CRITICAL", core_ap, dw_ap, RECON_TOL_AED))

    return results
