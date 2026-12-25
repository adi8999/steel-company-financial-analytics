"""
Phase 7 — Automated SQL Schema, Views, Referential Integrity & Financial KPI Tests
==================================================================================
Validates the 18-table 3NF database, 5 reusable analytical SQL views, 28 SQL
queries (Q01-Q22 + V01-V04), MySQL-vs-SQLite parity exports, and mandatory
financial accounting guardrails.
"""

from __future__ import annotations

import datetime as dt
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQLITE_DB = ROOT / "data" / "processed" / "steel_analytics.db"
SQL_RES_DIR = ROOT / "reports" / "sql_results"
MYSQL_RES_DIR = ROOT / "reports" / "mysql_native_results"


def _connect_sqlite() -> sqlite3.Connection:
    conn = sqlite3.connect(SQLITE_DB)

    def _dd(d1, d2):
        if not d1 or not d2:
            return None
        return (dt.date.fromisoformat(str(d1)[:10]) - dt.date.fromisoformat(str(d2)[:10])).days

    conn.create_function("DATEDIFF", 2, _dd)
    conn.create_function("SUBSTRING", 3, lambda s, p, l: None if s is None else str(s)[int(p) - 1 : int(p) - 1 + int(l)])
    return conn


def test_18_tables_and_5_analytical_views_exist_with_1595_rows():
    conn = _connect_sqlite()
    try:
        objs = pd.read_sql_query("SELECT name, type FROM sqlite_master WHERE type IN ('table','view');", conn)
        tables = set(objs.loc[objs["type"] == "table", "name"]) - {"sqlite_sequence"}
        views = set(objs.loc[objs["type"] == "view", "name"])
        assert len(tables) == 18
        assert {
            "vw_monthly_financial_timeseries",
            "vw_customer_revenue_intelligence",
            "vw_supplier_procurement_intelligence",
            "vw_product_category_price_trends",
            "vw_ar_ap_settlement_and_timing",
        }.issubset(views)
        total_rows = sum(
            int(pd.read_sql_query(f"SELECT COUNT(*) AS c FROM {t};", conn).loc[0, "c"])
            for t in tables
        )
        assert total_rows == 1595
    finally:
        conn.close()


def test_monthly_timeseries_view_conserves_exact_option_b_totals():
    conn = _connect_sqlite()
    try:
        ts = pd.read_sql_query("SELECT * FROM vw_monthly_financial_timeseries ORDER BY reporting_month;", conn)
        assert len(ts) == 18
        assert int((ts["reporting_month"] == "2026-09").sum()) == 1
        assert int(ts.loc[ts["reporting_month"] == "2026-09", "is_complete_month"].iloc[0]) == 0
        assert abs(float(ts["total_net_revenue_aed"].sum()) - 19767273.22) <= 0.05
        assert abs(float(ts["net_output_vat_aed"].sum()) - 698807.28) <= 0.05
        assert abs(float(ts["total_gross_revenue_incl_vat_aed"].sum()) - 20466080.50) <= 0.05
        assert abs(float(ts["total_procurement_aed"].sum()) - 24812447.51) <= 0.05
        assert abs(float(ts["total_verified_opex_aed"].sum()) - 761262.82) <= 0.05
    finally:
        conn.close()


def test_financial_guardrails_separate_stock_vs_open_pos_and_null_fabricated_profit():
    imp = pd.read_csv(ROOT / "data" / "processed" / "sql_tables" / "import_shipments.csv")
    phys = imp[imp["stock_disposition_tag"] == "IN STOCK JAN-26"]
    opos = imp[imp["stock_disposition_tag"] == "OPEN_ORDER"]
    assert len(phys) == 9 and abs(float(phys["inv_value_aed_peg"].sum()) - 5815599.24) <= 0.05
    assert len(opos) == 2 and abs(float(opos["inv_value_aed_peg"].sum()) - 4045786.67) <= 0.05

    # Q22 must explicitly return NULL for unavailable GAAP Gross Profit, Net Profit & Working Capital
    q22_files = sorted(SQL_RES_DIR.glob("q22_*.csv"))
    assert q22_files, "Missing Q22 guardrail scorecard CSV"
    q22 = pd.read_csv(q22_files[0])
    for code in ("COMPANY_WIDE_GROSS_PROFIT", "COMPANY_WIDE_NET_PROFIT", "COMPLETE_BALANCE_SHEET_WORKING_CAPITAL"):
        row = q22[q22["metric_code"] == code].iloc[0]
        assert pd.isna(row["numeric_value"]), f"{code} must remain NULL rather than fabricated!"


def test_mysql_native_exports_match_sqlite_across_all_views_and_queries():
    my_files = sorted(MYSQL_RES_DIR.glob("*.csv"))
    assert len(my_files) >= 33, f"Expected >=33 MySQL native CSV exports, found {len(my_files)}"
    for mf in my_files:
        prefix = mf.name.split("_")[0] + "_"
        if mf.name.startswith("vw_"):
            sf = SQL_RES_DIR / mf.name
        else:
            matches = sorted(SQL_RES_DIR.glob(f"{prefix}*.csv"))
            assert matches, f"No matching SQLite result CSV for {mf.name}"
            sf = matches[0]
        df_my = pd.read_csv(mf)
        df_sq = pd.read_csv(sf)
        assert df_my.shape == df_sq.shape, f"Shape mismatch on {mf.name}: {df_my.shape} vs {df_sq.shape}"
        for col in df_my.columns:
            if pd.api.types.is_numeric_dtype(df_my[col]) and pd.api.types.is_numeric_dtype(df_sq[col]):
                diff = (df_my[col].fillna(0.0) - df_sq[col].fillna(0.0)).abs().max()
                assert diff <= 0.05, f"Numeric variance on {mf.name}.{col}: {diff}"
