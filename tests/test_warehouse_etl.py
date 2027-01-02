"""Automated pytest suite for the layered Decimal-only Steel Warehouse ETL & DAX pack."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from etl.config import RAW_WORKBOOK, SQLITE_WAREHOUSE_DB, WAREHOUSE_OUT_DIR
from etl.runner import main as etl_main

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_warehouse_sql_files_exist() -> None:
    expected = [
        "01_schemas_and_audit.sql",
        "02_stg_tables.sql",
        "03_core_18_tables.sql",
        "04_dw_star_schema_scd2.sql",
        "05_mart_atomic_swap.sql",
        "06_day2_debugging_queries.sql",
    ]
    for name in expected:
        p = REPO_ROOT / "sql" / "warehouse" / name
        assert p.exists() and p.stat().st_size > 200, f"Missing/empty SQL file: {p}"
    swap_sql = (REPO_ROOT / "sql" / "warehouse" / "05_mart_atomic_swap.sql").read_text(encoding="utf-8")
    assert "RENAME TABLE" in swap_sql and "_next" in swap_sql and "_prev" in swap_sql


def test_dax_has_exactly_49_measures_and_safe_divide() -> None:
    dax_path = REPO_ROOT / "powerbi" / "dax" / "49_measures_structured.dax"
    text = dax_path.read_text(encoding="utf-8")
    tags = re.findall(r"^//\s*M(\d{2})\s*$", text, flags=re.MULTILINE)
    assert len(tags) == 49, f"Expected 49 DAX measures, found {len(tags)}"
    assert "Data Quality Status Strip =" in text
    assert "DIVIDE(" in text
    assert "Physical Stock Value (AED Peg) =" in text
    assert "Open Purchase Orders (AED Peg) =" in text


def test_handoff_and_makefile_exist() -> None:
    handoff = REPO_ROOT / "docs" / "HANDOFF.md"
    makefile = REPO_ROOT / "Makefile"
    assert handoff.exists() and "SK = -1" in handoff.read_text(encoding="utf-8")
    assert makefile.exists() and "etl:" in makefile.read_text(encoding="utf-8")


def test_etl_28_checks_and_idempotency_local() -> None:
    """Skips gracefully in public CI where gitignored data/raw/ workbook is absent."""
    if not RAW_WORKBOOK.exists():
        return
    rc = etl_main(["--engine", "sqlite", "--batch-id", "BATCH_PYTEST_CHECK"])
    assert rc == 0

    recon = json.loads((WAREHOUSE_OUT_DIR / "reconciliation_report_28.json").read_text(encoding="utf-8"))
    assert len(recon["checks"]) == 28
    assert all(c["status"] == "PASS" for c in recon["checks"]), [c for c in recon["checks"] if c["status"] != "PASS"]
    assert recon["batch"]["mart_swapped"] is True

    conn = sqlite3.connect(SQLITE_WAREHOUSE_DB)
    try:
        # Verify SK = -1 fallback rows exist in all 3 dimensions
        assert conn.execute("SELECT COUNT(*) FROM dw_dim_calendar WHERE date_sk = '-1'").fetchone()[0] == 1
        assert conn.execute("SELECT COUNT(*) FROM dw_dim_counterparty WHERE counterparty_sk = '-1'").fetchone()[0] == 1
        assert conn.execute("SELECT COUNT(*) FROM dw_dim_product_category WHERE product_sk = '-1'").fetchone()[0] == 1
        # Verify SCD2 columns populated
        assert conn.execute("SELECT COUNT(*) FROM dw_dim_counterparty WHERE is_current = '1'").fetchone()[0] >= 98
        # Verify quarantine table populated (zero silent drops)
        assert conn.execute("SELECT COUNT(*) FROM audit_etl_quarantine_rows WHERE batch_id = 'BATCH_PYTEST_CHECK'").fetchone()[0] > 0
        # Verify blue/green _prev tables exist
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert "mart_monthly_executive_summary_prev" in tables
        assert "mart_counterparty_concentration_prev" in tables
        assert "mart_inventory_vs_open_orders_prev" in tables
    finally:
        conn.close()


def test_no_confidential_names_in_new_public_code() -> None:
    """Dynamically loads private sensitive tokens from gitignored data/internal/ (never hardcoded!)."""
    tok_file = REPO_ROOT / "data" / "internal" / "sensitive_audit_tokens.json"
    if not tok_file.exists():
        return
    data = json.loads(tok_file.read_text(encoding="utf-8"))
    forbidden = [
        str(x).strip()
        for key in ("extra_sensitive_tokens", "document_prefix_tokens")
        for x in data.get(key, [])
        if len(str(x).strip()) >= 4
    ]
    for folder in ("etl", "sql/warehouse", "powerbi"):
        for p in (REPO_ROOT / folder).rglob("*"):
            if p.is_file() and p.suffix in (".py", ".sql", ".dax", ".md"):
                txt = p.read_text(encoding="utf-8").upper()
                for tok in forbidden:
                    assert tok.upper() not in txt, f"Confidential token flagged in {p}"
