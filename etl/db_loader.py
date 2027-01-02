"""Idempotent Warehouse Loader (SQLite mirror + SQLAlchemy/PyMySQL MySQL support)."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from .decimal_utils import ZERO, q_aed, q_aed2, to_decimal
from .extract_stage import SheetExtract
from .quarantine import QuarantineCollector
from .reconcile_28 import ReconResult
from .transform_core_dw import WarehouseBundle


def _ensure_table(conn: sqlite3.Connection, table_name: str, cols: list[str], pk_cols: list[str]) -> None:
    col_defs = ", ".join(f'"{c}" TEXT' for c in cols)
    quoted_pks = ", ".join(f'"{c}"' for c in pk_cols)
    pk_sql = f", PRIMARY KEY ({quoted_pks})" if pk_cols else ""
    conn.execute(f'CREATE TABLE IF NOT EXISTS "{table_name}" ({col_defs}{pk_sql})')


def _upsert_rows(conn: sqlite3.Connection, table_name: str, rows: list[dict[str, Any]], pk_cols: list[str]) -> int:
    if not rows:
        return 0
    cols = list(rows[0].keys())
    _ensure_table(conn, table_name, cols, pk_cols)
    placeholders = ", ".join("?" for _ in cols)
    col_list = ", ".join(f'"{c}"' for c in cols)
    sql = f'INSERT OR REPLACE INTO "{table_name}" ({col_list}) VALUES ({placeholders})'
    data = [tuple(None if r.get(c) is None else str(r.get(c)) for c in cols) for r in rows]
    conn.executemany(sql, data)
    return len(data)


def _atomic_swap_sqlite_marts(conn: sqlite3.Connection, bundle: WarehouseBundle) -> None:
    """Build *_next tables using Decimal aggregation & swap atomically via SQLite transaction."""
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

    cal_map = {r["date_sk"]: r for r in bundle.dw_dim_calendar}
    cp_map = {r["counterparty_sk"]: r for r in bundle.dw_dim_counterparty}
    prod_map = {r["product_sk"]: r for r in bundle.dw_dim_product_category}

    # 1. mart_monthly_executive_summary
    m_agg: dict[str, dict[str, Any]] = {}
    def _m_slot(ym: str, cal: dict[str, Any]) -> dict[str, Any]:
        if ym not in m_agg:
            m_agg[ym] = {
                "year_month": ym,
                "quarter_label": cal["quarter_label"],
                "is_partial_month": cal["is_partial_month"],
                "net_sales_aed": ZERO, "vat_output_aed": ZERO, "gross_sales_aed": ZERO,
                "domestic_net_sales_aed": ZERO, "export_net_sales_aed": ZERO,
                "sales_qty_mt": ZERO, "procurement_net_aed": ZERO, "verified_opex_aed": ZERO,
                "refreshed_at": now_iso,
            }
        return m_agg[ym]

    for r in bundle.dw_fact_sales:
        cal = cal_map.get(r["date_sk"], cal_map[-1])
        if cal["date_sk"] == -1:
            continue
        s = _m_slot(cal["year_month"], cal)
        net = to_decimal(r["net_amount_aed"], ZERO) or ZERO
        s["net_sales_aed"] += net
        s["vat_output_aed"] += to_decimal(r["vat_amount_aed"], ZERO) or ZERO
        s["gross_sales_aed"] += to_decimal(r["gross_amount_aed"], ZERO) or ZERO
        if r["market_type"] == "DOMESTIC_UAE":
            s["domestic_net_sales_aed"] += net
        else:
            s["export_net_sales_aed"] += net
        s["sales_qty_mt"] += to_decimal(r["qty_mt"], ZERO) or ZERO

    for r in bundle.dw_fact_procurement:
        cal = cal_map.get(r["date_sk"], cal_map[-1])
        if cal["date_sk"] == -1:
            continue
        _m_slot(cal["year_month"], cal)["procurement_net_aed"] += to_decimal(r["net_amount_aed"], ZERO) or ZERO

    for r in bundle.dw_fact_expenses:
        cal = cal_map.get(r["date_sk"], cal_map[-1])
        if cal["date_sk"] == -1:
            continue
        _m_slot(cal["year_month"], cal)["verified_opex_aed"] += to_decimal(r["verified_opex_aed"], ZERO) or ZERO

    mart_monthly = [
        {k: (str(q_aed(v)) if isinstance(v, Decimal) else v) for k, v in row.items()}
        for _, row in sorted(m_agg.items())
    ]

    # 2. mart_counterparty_concentration
    def _rank_scope(rows: list[dict[str, Any]], scope: str) -> list[dict[str, Any]]:
        totals: dict[str, Decimal] = {}
        mts: dict[str, Decimal] = {}
        names: dict[str, str] = {}
        for r in rows:
            cp = cp_map.get(r["counterparty_sk"], cp_map[-1])
            pid = cp["party_id"]
            totals[pid] = totals.get(pid, ZERO) + (to_decimal(r["net_amount_aed"], ZERO) or ZERO)
            mts[pid] = mts.get(pid, ZERO) + (to_decimal(r["qty_mt"], ZERO) or ZERO)
            names[pid] = cp["party_display_name"]
        grand = sum(totals.values(), ZERO)
        out = []
        cum = ZERO
        for rank_num, (pid, val) in enumerate(sorted(totals.items(), key=lambda kv: kv[1], reverse=True), start=1):
            share = (Decimal("100") * val / grand) if grand != ZERO else ZERO
            cum += share
            out.append({
                "role_scope": scope, "party_id": pid, "party_display_name": names[pid],
                "total_net_aed": str(q_aed(val)), "total_qty_mt": str(mts[pid]),
                "share_pct": str(q_aed(share)), "rank_num": rank_num,
                "cumulative_share_pct": str(q_aed(cum)), "refreshed_at": now_iso,
            })
        return out

    mart_conc = _rank_scope(bundle.dw_fact_sales, "CUSTOMER") + _rank_scope(bundle.dw_fact_procurement, "SUPPLIER")

    # 3. mart_inventory_vs_open_orders
    inv_agg: dict[tuple[str, str], dict[str, Any]] = {}
    for r in bundle.dw_fact_procurement:
        if r["procurement_stream"] != "OVERSEAS_IMPORT":
            continue
        p = prod_map.get(r["product_sk"], prod_map[-1])
        key = (r["inventory_bucket"], p["product_category"])
        slot = inv_agg.setdefault(key, {
            "inventory_bucket": key[0], "product_category": key[1], "shipment_lines": 0,
            "total_qty_mt": ZERO, "total_value_usd": ZERO, "total_value_aed_peg": ZERO, "refreshed_at": now_iso,
        })
        slot["shipment_lines"] += 1
        slot["total_qty_mt"] += to_decimal(r["qty_mt"], ZERO) or ZERO
        slot["total_value_usd"] += to_decimal(r["amount_usd"], ZERO) or ZERO
        slot["total_value_aed_peg"] += to_decimal(r["net_amount_aed"], ZERO) or ZERO
    mart_inv = [
        {k: (str(q_aed(v)) if isinstance(v, Decimal) else v) for k, v in row.items()}
        for _, row in sorted(inv_agg.items())
    ]

    # Transactional blue/green swap in SQLite
    for base_name, rows, pks in [
        ("mart_monthly_executive_summary", mart_monthly, ["year_month"]),
        ("mart_counterparty_concentration", mart_conc, ["role_scope", "party_id"]),
        ("mart_inventory_vs_open_orders", mart_inv, ["inventory_bucket", "product_category"]),
    ]:
        next_t = f"{base_name}_next"
        prev_t = f"{base_name}_prev"
        conn.execute(f'DROP TABLE IF EXISTS "{next_t}"')
        _upsert_rows(conn, next_t, rows, pks)
        conn.execute(f'DROP TABLE IF EXISTS "{prev_t}"')
        # Check if live table exists
        exists = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (base_name,)).fetchone()
        if exists:
            conn.execute(f'ALTER TABLE "{base_name}" RENAME TO "{prev_t}"')
        conn.execute(f'ALTER TABLE "{next_t}" RENAME TO "{base_name}"')


def load_sqlite_warehouse(
    db_path: Path,
    batch_id: str,
    wb_name: str,
    wb_sha256: str,
    run_started_at: str,
    extracts: list[SheetExtract],
    quarantine: QuarantineCollector,
    bundle: WarehouseBundle,
    recon_results: list[ReconResult],
    fail_fast_recon: bool = True,
) -> dict[str, Any]:
    """Idempotently load stg -> audit -> core -> dw -> (gated atomic mart swap) in SQLite."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("BEGIN")

        # 1. Staging mirror tables
        stg_total = 0
        manifest_rows = []
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        for ext in extracts:
            stg_total += _upsert_rows(conn, ext.spec.stg_table, ext.staged_rows, ["_source_sha256", "_source_row_num"])
            manifest_rows.append({
                "manifest_id": f"{batch_id}|{ext.spec.excel_name}",
                "batch_id": batch_id,
                "sheet_name": ext.spec.excel_name,
                "raw_max_row": ext.raw_max_row,
                "raw_max_col": ext.raw_max_col,
                "raw_non_empty_rows": ext.raw_non_empty_rows,
                "staged_data_rows": len(ext.staged_rows),
                "sheet_payload_sha256": ext.sheet_payload_sha256,
                "captured_at": now_iso,
            })
        _upsert_rows(conn, "audit_etl_source_manifests", manifest_rows, ["manifest_id"])

        # 2. Quarantine rows
        q_rows = [r.__dict__ for r in quarantine.records]
        _upsert_rows(conn, "audit_etl_quarantine_rows", q_rows, ["quarantine_id"])

        # 3. Core 18 tables (prefixed core_ for clean multi-layer isolation in SQLite)
        core_total = 0
        for tbl, rows in bundle.core_tables.items():
            if not rows:
                continue
            pk_col = next(iter(rows[0].keys()))  # PK is always column 0 in canonical CSVs
            core_total += _upsert_rows(conn, f"core_{tbl}", rows, [pk_col])

        # 4. DW 7-table Star Schema + dw_config_rules
        dw_total = 0
        dw_total += _upsert_rows(conn, "dw_config_rules", bundle.dw_config_rules, ["rule_key"])
        dw_total += _upsert_rows(conn, "dw_dim_calendar", bundle.dw_dim_calendar, ["date_sk"])
        dw_total += _upsert_rows(conn, "dw_dim_counterparty", bundle.dw_dim_counterparty, ["counterparty_sk"])
        dw_total += _upsert_rows(conn, "dw_dim_product_category", bundle.dw_dim_product_category, ["product_sk"])
        dw_total += _upsert_rows(conn, "dw_fact_sales_unified", bundle.dw_fact_sales, ["sales_fact_id"])
        dw_total += _upsert_rows(conn, "dw_fact_procurement_unified", bundle.dw_fact_procurement, ["procurement_fact_id"])
        dw_total += _upsert_rows(conn, "dw_fact_expenses_unified", bundle.dw_fact_expenses, ["expense_fact_id"])
        dw_total += _upsert_rows(conn, "dw_fact_payments_and_balances", bundle.dw_fact_balances, ["balance_fact_id"])

        # 5. Reconciliation results (28 checks)
        r_rows = [r.__dict__ for r in recon_results]
        _upsert_rows(conn, "audit_etl_reconciliation_results", r_rows, ["recon_id"])
        passed = sum(1 for r in recon_results if r.status == "PASS")
        crit_failed = sum(1 for r in recon_results if r.status == "FAIL" and r.criticality == "CRITICAL")

        # 6. Gate atomic mart swap on 0 CRITICAL reconciliation failures!
        mart_swapped = 0
        status = "PASS"
        err_msg = None
        if crit_failed > 0 and fail_fast_recon:
            status = "FAILED_RECON_GATE"
            err_msg = f"Halted mart swap: {crit_failed} critical reconciliation check(s) failed."
        else:
            _atomic_swap_sqlite_marts(conn, bundle)
            mart_swapped = 1

        # 7. Batch run log
        finished_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        _upsert_rows(
            conn,
            "audit_etl_batch_runs",
            [{
                "batch_id": batch_id,
                "pipeline_name": "steel_layered_warehouse_etl",
                "engine_mode": "sqlite",
                "source_workbook": wb_name,
                "source_sha256": wb_sha256,
                "run_started_at": run_started_at,
                "run_finished_at": finished_at,
                "status": status,
                "stg_rows_loaded": stg_total,
                "quarantined_rows": len(quarantine.records),
                "core_rows_loaded": core_total,
                "dw_rows_loaded": dw_total,
                "mart_swapped": mart_swapped,
                "checks_total": len(recon_results),
                "checks_passed": passed,
                "checks_failed": crit_failed,
                "error_message": err_msg,
            }],
            ["batch_id"],
        )

        # DQ status strip view
        conn.execute("""
            CREATE VIEW IF NOT EXISTS mart_vw_etl_dq_status_strip AS
            SELECT batch_id, status, run_finished_at, checks_passed, checks_failed,
                   checks_total, quarantined_rows, mart_swapped
            FROM audit_etl_batch_runs
            ORDER BY run_started_at DESC
            LIMIT 1
        """)

        conn.commit()
        return {
            "batch_id": batch_id,
            "status": status,
            "stg_rows": stg_total,
            "quarantined_rows": len(quarantine.records),
            "core_rows": core_total,
            "dw_rows": dw_total,
            "mart_swapped": bool(mart_swapped),
            "checks_total": len(recon_results),
            "checks_passed": passed,
            "checks_failed": crit_failed,
            "db_path": str(db_path),
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
