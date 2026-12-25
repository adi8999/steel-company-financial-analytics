"""
Phase 7 — Automated ETL, Schema, Missing-Value & Negative Rejection Tests
=========================================================================
Tests `scripts/13_advanced_etl_pipeline.py` on both actual Option B normalized
tables and synthetic malformed inputs to guarantee bad records never pass silently.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_etl_module():
    p = ROOT / "scripts" / "13_advanced_etl_pipeline.py"
    spec = importlib.util.spec_from_file_location("etl_mod", p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["etl_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_all_18_normalized_tables_pass_etl_checks():
    etl = load_etl_module()
    summary = etl.run_etl_validation_pipeline(full_refresh_from_excel=False)
    assert summary["status"] == "SUCCESS"
    assert summary["normalized_tables_validated"] == 18
    assert summary["normalized_rows_validated"] == 1595
    assert summary["checks_failed"] == 0
    assert summary["checks_passed"] >= 120


def test_etl_validator_rejects_duplicate_primary_keys():
    etl = load_etl_module()
    spec = next(s for s in etl.TABLE_SPECS if s.name == "export_invoices")
    df = pd.read_csv(ROOT / "data" / "processed" / "sql_tables" / "export_invoices.csv")
    corrupted = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    res = etl.validate_table_dataframe(corrupted, spec)
    pk_check = next(r for r in res if "PK" in r["check_name"])
    assert pk_check["status"] == "FAIL"


def test_etl_validator_rejects_malformed_dates_and_inverted_due_dates():
    etl = load_etl_module()
    spec = next(s for s in etl.TABLE_SPECS if s.name == "receivables_2025")
    df = pd.read_csv(ROOT / "data" / "processed" / "sql_tables" / "receivables_2025.csv")

    bad_date_df = df.copy()
    bad_date_df.loc[0, "inv_date"] = "2025-15-99"
    res_date = etl.validate_table_dataframe(bad_date_df, spec)
    dt_check = next(r for r in res_date if r["category"] == "Date Standardization")
    assert dt_check["status"] == "FAIL"

    inverted_df = df.copy()
    inverted_df.loc[0, "inv_date"] = "2025-10-01"
    inverted_df.loc[0, "due_date"] = "2025-09-01"
    res_inv = etl.validate_table_dataframe(inverted_df, spec)
    ord_check = next(r for r in res_inv if r["category"] == "Chronological Order")
    assert ord_check["status"] == "FAIL"


def test_etl_validator_rejects_critical_nulls_and_non_numeric_amounts():
    etl = load_etl_module()
    spec = next(s for s in etl.TABLE_SPECS if s.name == "domestic_sales_documents")
    df = pd.read_csv(ROOT / "data" / "processed" / "sql_tables" / "domestic_sales_documents.csv")

    null_df = df.copy()
    null_df.loc[0, "doc_net_aed"] = None
    res_null = etl.validate_table_dataframe(null_df, spec)
    null_check = next(r for r in res_null if r["category"] == "Missing Value Control")
    assert null_check["status"] == "FAIL"

    nan_str_df = df.astype(object).copy()
    nan_str_df.loc[0, "doc_net_aed"] = "INVALID_AED"
    res_num = etl.validate_table_dataframe(nan_str_df, spec)
    num_check = next(r for r in res_num if r["category"] == "Datatype Validation")
    assert num_check["status"] == "FAIL"


def test_hash_manifest_and_audit_lineage_exist():
    manifest = pd.read_csv(ROOT / "reports" / "etl_logs" / "dataset_hash_manifest.csv")
    audit = pd.read_csv(ROOT / "data" / "processed" / "cleaning_audit_log.csv")
    assert len(manifest) >= 39
    assert manifest["sha256_full"].str.len().eq(64).all()
    assert len(audit) == 23
    assert int(audit["rows_affected"].sum()) > 0
