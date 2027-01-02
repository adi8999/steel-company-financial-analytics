"""CLI Orchestrator for the Production-Grade Layered Steel Warehouse ETL."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .config import RAW_WORKBOOK, SQLITE_WAREHOUSE_DB, WAREHOUSE_OUT_DIR
from .db_loader import load_sqlite_warehouse
from .decimal_utils import sha256_text
from .extract_stage import extract_workbook_to_staging
from .quarantine import QuarantineCollector
from .reconcile_28 import run_28_reconciliation_checks
from .transform_core_dw import build_warehouse_bundle


def write_reports(out_dir: Path, run_meta: dict, quarantine: QuarantineCollector, recon_results: list) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    # 1. Structured JSON reconciliation report
    recon_json = {
        "batch": run_meta,
        "quarantine_by_sheet": quarantine.summary_by_sheet(),
        "quarantine_by_rule": quarantine.summary_by_rule(),
        "checks": [r.__dict__ for r in recon_results],
    }
    (out_dir / "reconciliation_report_28.json").write_text(json.dumps(recon_json, indent=2), encoding="utf-8")

    # 2. Markdown reconciliation report
    lines = [
        "# Layered Warehouse ETL — 28-Check Reconciliation Report",
        "",
        f"- **Batch ID:** `{run_meta['batch_id']}`",
        f"- **Status:** **`{run_meta['status']}`** | **Atomic Mart Swapped:** `{run_meta['mart_swapped']}`",
        f"- **Rows:** Staging `{run_meta['stg_rows']}` · Quarantined `{run_meta['quarantined_rows']}` · Core (18 tbl) `{run_meta['core_rows']}` · DW (7+1 tbl) `{run_meta['dw_rows']}`",
        f"- **Checks:** **`{run_meta['checks_passed']} / {run_meta['checks_total']} PASS`** (Critical fails: `{run_meta['checks_failed']}`)",
        "",
        "| ID | Category | Check | Crit. | Source | Target | Variance | Status |",
        "| :-: | :--- | :--- | :-: | ---: | ---: | ---: | :-: |",
    ]
    for r in recon_results:
        lines.append(f"| `{r.check_id}` | {r.check_category} | {r.check_name} | {r.criticality} | {r.source_value} | {r.target_value} | {r.variance_value} | **{r.status}** |")
    lines += [
        "",
        "## Quarantine Summary (Zero Silent Drops)",
        "",
        "| Sheet:Rule (Severity) | Rows |",
        "| :--- | ---: |",
    ]
    for k, v in quarantine.summary_by_rule().items():
        lines.append(f"| `{k}` | {v} |")
    (out_dir / "reconciliation_report_28.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 3. Quarantine summary JSON (counts only — no raw PII dumped outside DB!)
    (out_dir / "quarantine_summary.json").write_text(
        json.dumps({"batch_id": run_meta["batch_id"], "total": len(quarantine.records), "by_sheet": quarantine.summary_by_sheet(), "by_rule": quarantine.summary_by_rule()}, indent=2),
        encoding="utf-8",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run layered Decimal-only Steel Warehouse ETL.")
    parser.add_argument("--engine", choices=("sqlite", "mysql"), default="sqlite")
    parser.add_argument("--workbook", type=Path, default=RAW_WORKBOOK)
    parser.add_argument("--db-path", type=Path, default=SQLITE_WAREHOUSE_DB)
    parser.add_argument("--out-dir", type=Path, default=WAREHOUSE_OUT_DIR)
    parser.add_argument("--batch-id", type=str, default=None, help="Optional fixed batch ID for idempotency testing")
    args = parser.parse_args(argv)

    if args.engine == "mysql":
        print("INFO: MySQL DDL is ready in sql/warehouse/01..06_*.sql.")
        print("INFO: Install pymysql (`pip install pymysql`) and run the SQL scripts against MySQL 8.0+ / 26.10.0.")
        print("INFO: Use `--engine sqlite` for zero-credential local execution.")
        return 0

    started = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    batch_id = args.batch_id or f"BATCH_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{sha256_text(started)[:6]}"
    quarantine = QuarantineCollector(batch_id=batch_id)

    wb_sha256, extracts = extract_workbook_to_staging(args.workbook, batch_id, quarantine)
    bundle = build_warehouse_bundle(batch_id)
    recon = run_28_reconciliation_checks(batch_id, extracts, quarantine, bundle)
    run_meta = load_sqlite_warehouse(
        db_path=args.db_path,
        batch_id=batch_id,
        wb_name=args.workbook.name,
        wb_sha256=wb_sha256,
        run_started_at=started,
        extracts=extracts,
        quarantine=quarantine,
        bundle=bundle,
        recon_results=recon,
        fail_fast_recon=True,
    )
    write_reports(args.out_dir, run_meta, quarantine, recon)

    print(f"Batch ID        : {run_meta['batch_id']}")
    print(f"Status          : {run_meta['status']} (mart_swapped={run_meta['mart_swapped']})")
    print(f"Staging Rows    : {run_meta['stg_rows']} | Quarantined: {run_meta['quarantined_rows']}")
    print(f"Core (18 tbl)   : {run_meta['core_rows']} | DW (7+1 tbl): {run_meta['dw_rows']}")
    print(f"Recon Checks    : {run_meta['checks_passed']} / {run_meta['checks_total']} PASS (Critical fails: {run_meta['checks_failed']})")
    print(f"DB Path         : {run_meta['db_path']}")
    print(f"Reports         : {args.out_dir}")
    return 0 if run_meta["checks_failed"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
