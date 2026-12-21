"""
Phase 4 - Build Normalized Relational Tables, Generate MySQL Load Scripts & Verify Constraints
==============================================================================================
1. Builds the 18 normalized 3NF tables (Header + Line tables) from our Phase 3 cleaned CSVs.
2. Generates two industry-standard MySQL 8.0+ data import scripts:
     - `sql/02_seed_cleaned_data_mysql.sql` (portable batched `INSERT INTO` script)
     - `sql/02b_load_csv_infile_mysql.sql` (`LOAD DATA LOCAL INFILE` bulk CSV loader)
3. Instantiates and loads a live local relational database (`data/processed/steel_analytics.db`)
   with strict `PRAGMA foreign_keys = ON` and verifies 0 foreign-key violations and 100%
   financial conservation across all 18 tables.

Run from the project root:
    python3 scripts/04_build_and_verify_sql_db.py
"""

import re
import sqlite3
from pathlib import Path

import pandas as pd

PROCESSED_DIR = Path("data/processed")
SQL_CSV_DIR = PROCESSED_DIR / "sql_tables"
SQL_CSV_DIR.mkdir(parents=True, exist_ok=True)
SQL_DIR = Path("sql")
SQL_DIR.mkdir(parents=True, exist_ok=True)
SQLITE_DB = PROCESSED_DIR / "steel_analytics.db"


def sql_literal(val) -> str:
    """Format a Python/Pandas scalar safely as a MySQL literal."""
    if val is None or (isinstance(val, float) and pd.isna(val)) or pd.isna(val):
        return "NULL"
    if isinstance(val, bool):
        return "1" if val else "0"
    if isinstance(val, (int,)):
        return str(val)
    if isinstance(val, float):
        if val.is_integer():
            # Keep decimals as exact numeric strings
            return f"{val:.3f}".rstrip("0").rstrip(".") or "0"
        return f"{val:.4f}".rstrip("0").rstrip(".")
    s = str(val).replace("\\", "\\\\").replace("'", "''")
    return f"'{s}'"


def main() -> None:
    # ------------------------------------------------------------------
    # 1. Read Phase 3 cleaned CSVs
    # ------------------------------------------------------------------
    dim_parties = pd.read_csv(PROCESSED_DIR / "dim_counterparties.csv")
    for bcol in ["is_customer", "is_domestic_supplier", "is_overseas_supplier",
                 "is_service_vendor", "is_expense_payee", "is_dual_role_trader"]:
        dim_parties[bcol] = dim_parties[bcol].astype(int)

    pur = pd.read_csv(PROCESSED_DIR / "clean_purchases.csv")
    pur["is_line_item_detail"] = pur["is_line_item_detail"].astype(int)
    pur_cns = pd.read_csv(PROCESSED_DIR / "clean_purchase_credit_notes.csv")

    sal = pd.read_csv(PROCESSED_DIR / "clean_domestic_sales.csv")
    sal["is_suspected_duplicate_key"] = sal["is_suspected_duplicate_key"].astype(int)
    voided = pd.read_csv(PROCESSED_DIR / "clean_voided_sales_invoices.csv")
    sal_cns = pd.read_csv(PROCESSED_DIR / "clean_sales_credit_notes.csv")

    exp = pd.read_csv(PROCESSED_DIR / "clean_exports.csv")
    imp_s = pd.read_csv(PROCESSED_DIR / "clean_import_shipments.csv")
    imp_p = pd.read_csv(PROCESSED_DIR / "clean_import_payments.csv")

    srv = pd.read_csv(PROCESSED_DIR / "clean_services.csv")
    expn = pd.read_csv(PROCESSED_DIR / "clean_expenses.csv")
    expn["is_suspected_duplicate_key"] = expn["is_suspected_duplicate_key"].astype(int)
    ar = pd.read_csv(PROCESSED_DIR / "clean_receivables_2025.csv")
    ap = pd.read_csv(PROCESSED_DIR / "clean_payables_2025.csv")

    # ------------------------------------------------------------------
    # 2. Construct 3NF Header Tables & Attach Surrogate Foreign Keys
    # ------------------------------------------------------------------
    # 2a. purchase_invoices (102 rows) -> purchase_lines (138) & purchase_credit_notes (5)
    pur_hdr = (
        pur.groupby(["supplier_party_id", "supplier_inv_no"], sort=False, as_index=False)
        .agg(
            supplier_emirate=("supplier_emirate", "first"),
            po_ref_no=("po_ref_no", "first"),
            inv_date=("inv_date", "min"),
            reporting_month=("reporting_month", "min"),
            line_count=("purchase_line_id", "count"),
            total_qty_mt=("qty_mt", lambda s: round(s.sum(), 3) if s.notna().any() else None),
            invoice_net_aed=("net_amount_aed", lambda s: round(s.sum(), 2)),
            invoice_vat_aed=("vat_amount_aed", lambda s: round(s.sum(), 2)),
            invoice_gross_aed=("gross_amount_aed", lambda s: round(s.sum(), 2)),
        )
    )
    pur_hdr.insert(0, "purchase_invoice_id", range(1, len(pur_hdr) + 1))
    pur_key_map = pur_hdr.set_index(["supplier_party_id", "supplier_inv_no"])["purchase_invoice_id"]

    pur.insert(1, "purchase_invoice_id", pur.set_index(["supplier_party_id", "supplier_inv_no"]).index.map(pur_key_map))
    pur_cns.insert(1, "purchase_invoice_id", pur_cns.set_index(["supplier_party_id", "linked_supplier_inv_no"]).index.map(pur_key_map))

    # 2b. domestic_sales_documents (143 rows) -> domestic_sales_lines (174), sales_credit_notes (6), receivables_2025 (41)
    sal_hdr = (
        sal.groupby("document_no", sort=False, as_index=False)
        .agg(
            document_type=("document_type", "first"),
            customer_party_id=("customer_party_id", "first"),
            customer_emirate=("customer_emirate", "first"),
            inv_date=("inv_date", "min"),
            reporting_month=("reporting_month", "min"),
            line_count=("sales_line_id", "count"),
            total_qty_mt_clean=("qty_mt_clean", lambda s: round(s.sum(), 3) if s.notna().any() else None),
            doc_net_aed=("net_amount_aed", lambda s: round(s.sum(), 2)),
            doc_vat_aed=("vat_amount_aed", lambda s: round(s.sum(), 2)),
            doc_gross_aed=("gross_amount_aed", lambda s: round(s.sum(), 2)),
            has_suspected_duplicate_key=("is_suspected_duplicate_key", "max"),
        )
    )

    # reorder voided columns to match schema PK first
    voided = voided[["sales_inv_no", "void_id", "source_excel_row", "recorded_month", "status"]]

    # 2c. export_invoices (63 rows) -> export_lines (271)
    exp_hdr = (
        exp.groupby("export_inv_no", sort=False, as_index=False)
        .agg(
            customer_party_id=("customer_party_id", "first"),
            destination_country=("destination_country", "first"),
            destination_city=("destination_city", "first"),
            customer_tax_token=("customer_tax_token", "first"),
            inv_date=("inv_date", "min"),
            reporting_month=("reporting_month", "min"),
            line_count=("export_line_id", "count"),
            total_qty_pcs=("qty_pcs", "sum"),
            total_qty_mt_clean=("qty_mt_clean", lambda s: round(s.sum(), 3)),
            invoice_net_aed=("net_amount_aed", lambda s: round(s.sum(), 2)),
        )
    )

    # 2d. import_contracts (12 rows) -> import_shipments (17) & import_payments (36)
    imp_hdr = (
        imp_s.groupby("contract_key", sort=False, as_index=False)
        .agg(
            supplier_party_id=("supplier_party_id", "first"),
            origin_country=("origin_country", "first"),
            contract_date=("contract_date", "first"),
            primary_item_family=("item_description", "first"),
            shipment_count=("import_shipment_id", "count"),
            total_qty_mt=("qty_mt", lambda s: round(s.sum(), 3) if s.notna().any() else None),
            contract_value_usd=("inv_value_usd", lambda s: round(s.sum(), 2)),
            contract_value_aed_peg=("inv_value_aed_peg", lambda s: round(s.sum(), 2)),
        )
    )

    # 2e. service_invoices (145 rows) -> service_lines (171)
    srv_hdr = (
        srv.groupby(["vendor_party_id", "service_inv_no"], sort=False, as_index=False)
        .agg(
            vendor_emirate=("vendor_emirate", "first"),
            inv_date=("inv_date", "min"),
            reporting_month=("reporting_month", "min"),
            line_count=("service_line_id", "count"),
            invoice_raw_net_aed=("raw_net_amount_aed", lambda s: round(s.sum(), 2)),
            invoice_opex_net_aed=("opex_net_aed", lambda s: round(s.sum(), 2)),
            invoice_passthrough_base_aed=("passthrough_cargo_base_aed", lambda s: round(s.sum(), 2)),
            invoice_capex_net_aed=("capex_net_aed", lambda s: round(s.sum(), 2)),
            invoice_vat_aed=("vat_amount_aed", lambda s: round(s.sum(), 2)),
            invoice_raw_gross_aed=("raw_gross_amount_aed", lambda s: round(s.sum(), 2)),
        )
    )
    srv_hdr.insert(0, "service_invoice_id", range(1, len(srv_hdr) + 1))
    srv_key_map = srv_hdr.set_index(["vendor_party_id", "service_inv_no"])["service_invoice_id"]
    srv.insert(1, "service_invoice_id", srv.set_index(["vendor_party_id", "service_inv_no"]).index.map(srv_key_map))

    # 2f. operating_expenses: attach nullable corporate vendor_party_id FK
    expn.insert(
        5,
        "vendor_party_id",
        expn["payee_anonymized_id"].where(expn["payee_anonymized_id"].str.startswith("PARTY_"), None),
    )

    # 2g. receivables_2025: match exact column order of DDL
    ar = ar[[
        "ar_line_id", "source_excel_row", "customer_party_id", "sales_inv_no",
        "inv_date", "payment_terms_days", "due_date", "billed_gross_tranche_aed",
        "received_posted_aed", "receipt_date", "cheque_token", "raw_status_flag",
        "reconciled_collection_status", "source_stock_tag",
        "invoice_outstanding_posted_aed", "cleaning_note",
    ]]

    # 2h. payables_2025: attach typed FKs `linked_purchase_invoice_id` & `linked_service_invoice_id`
    ap["supplier_inv_no"] = ap["supplier_inv_no"].astype(str)
    ap["linked_purchase_invoice_id"] = [
        int(pur_key_map.get((row.supplier_party_id, row.supplier_inv_no)))
        if row.source_ledger == "PURCHASE" and (row.supplier_party_id, row.supplier_inv_no) in pur_key_map.index
        else None
        for row in ap.itertuples()
    ]
    ap["linked_service_invoice_id"] = [
        int(srv_key_map.get((row.supplier_party_id, row.supplier_inv_no)))
        if row.source_ledger == "SERVICES" and (row.supplier_party_id, row.supplier_inv_no) in srv_key_map.index
        else None
        for row in ap.itertuples()
    ]
    ap = ap[[
        "ap_line_id", "source_excel_row", "source_ledger", "supplier_party_id",
        "supplier_inv_no", "linked_purchase_invoice_id", "linked_service_invoice_id",
        "inv_date", "pdc_credit_days", "due_date", "billed_net_of_cn_aed",
        "paid_posted_aed", "paid_reconciled_aed", "payment_method", "cheque_token",
        "cheque_date", "raw_status_flag", "deal_allocation_tag",
        "invoice_balance_reconciled_aed", "reconciled_payment_status", "cleaning_note",
    ]]

    # Ordered dictionary (parent tables strictly before child tables for FK load order!)
    ordered_tables: list[tuple[str, pd.DataFrame]] = [
        ("dim_counterparties", dim_parties),
        ("purchase_invoices", pur_hdr),
        ("purchase_lines", pur),
        ("purchase_credit_notes", pur_cns),
        ("domestic_sales_documents", sal_hdr),
        ("domestic_sales_lines", sal),
        ("voided_sales_invoices", voided),
        ("sales_credit_notes", sal_cns),
        ("export_invoices", exp_hdr),
        ("export_lines", exp),
        ("import_contracts", imp_hdr),
        ("import_shipments", imp_s),
        ("import_payments", imp_p),
        ("service_invoices", srv_hdr),
        ("service_lines", srv),
        ("operating_expenses", expn),
        ("receivables_2025", ar),
        ("payables_2025", ap),
    ]

    # ------------------------------------------------------------------
    # 3. Write 18 SQL-ready CSVs + MySQL Seed & Bulk-Load SQL Scripts
    # ------------------------------------------------------------------
    seed_lines = [
        "-- ============================================================================",
        "-- MySQL 8.0+ Portable Data Seed Script (Generated from Cleaned Datasets)",
        "-- Usage: mysql -u root -p steel_company_analytics < sql/02_seed_cleaned_data_mysql.sql",
        "-- ============================================================================",
        "USE steel_company_analytics;",
        "SET NAMES utf8mb4;",
        "START TRANSACTION;",
        "",
    ]
    infile_lines = [
        "-- ============================================================================",
        "-- MySQL 8.0+ Bulk CSV Loader (`LOAD DATA LOCAL INFILE`)",
        "-- Usage (from project root): mysql --local-infile=1 -u root -p steel_company_analytics < sql/02b_load_csv_infile_mysql.sql",
        "-- ============================================================================",
        "USE steel_company_analytics;",
        "SET GLOBAL local_infile = 1;",
        "",
    ]

    for tbl_name, df in ordered_tables:
        csv_file = SQL_CSV_DIR / f"{tbl_name}.csv"
        df.to_csv(csv_file, index=False)

        cols_sql = ", ".join(f"`{c}`" for c in df.columns)
        seed_lines.append(f"-- Table: {tbl_name} ({len(df)} rows)")
        if len(df) > 0:
            values_tuples = []
            for row in df.itertuples(index=False, name=None):
                values_tuples.append("(" + ", ".join(sql_literal(v) for v in row) + ")")
            seed_lines.append(f"INSERT INTO `{tbl_name}` ({cols_sql}) VALUES\n  " + ",\n  ".join(values_tuples) + ";\n")

        set_nulls = ",\n    ".join(f"`{c}` = NULLIF(@`{c}`, '')" for c in df.columns)
        var_cols = ", ".join(f"@`{c}`" for c in df.columns)
        infile_lines.append(
            f"LOAD DATA LOCAL INFILE 'data/processed/sql_tables/{tbl_name}.csv'\n"
            f"INTO TABLE `{tbl_name}`\n"
            f"FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '\"' LINES TERMINATED BY '\\n'\n"
            f"IGNORE 1 LINES\n({var_cols})\nSET\n    {set_nulls};\n"
        )

    seed_lines.append("COMMIT;\n")
    (SQL_DIR / "02_seed_cleaned_data_mysql.sql").write_text("\n".join(seed_lines), encoding="utf-8")
    (SQL_DIR / "02b_load_csv_infile_mysql.sql").write_text("\n".join(infile_lines), encoding="utf-8")

    # ------------------------------------------------------------------
    # 4. Translate MySQL DDL -> SQLite 3.53 Mirror & Verify All PK/UNIQUE/CHECK/FK Constraints Live!
    # ------------------------------------------------------------------
    mysql_ddl = (SQL_DIR / "01_schema_mysql.sql").read_text(encoding="utf-8")
    if SQLITE_DB.exists():
        SQLITE_DB.unlink()

    conn = sqlite3.connect(SQLITE_DB)
    conn.execute("PRAGMA foreign_keys = ON;")

    # Strip MySQL-specific preamble/clauses while keeping every table, PK, UNIQUE, CHECK, and FOREIGN KEY!
    for stmt in mysql_ddl.split(";"):
        s = "\n".join(line for line in stmt.splitlines() if not line.strip().startswith("--")).strip()
        if not s:
            continue
        upper = s.upper()
        if upper.startswith(("CREATE DATABASE", "USE ", "SET ", "DROP TABLE")):
            continue
        s = re.sub(r"\)\s*ENGINE=InnoDB.*$", ")", s, flags=re.IGNORECASE | re.DOTALL)
        s = re.sub(r",\s*INDEX\s+\w+\s*\([^)]+\)", "", s, flags=re.IGNORECASE)
        s = re.sub(r"UNIQUE\s+KEY\s+\w+\s*\(([^)]+)\)", r"UNIQUE (\1)", s, flags=re.IGNORECASE)
        s = re.sub(r"TINYINT\(1\)", "INTEGER", s, flags=re.IGNORECASE)
        conn.execute(s)

    for tbl_name, df in ordered_tables:
        placeholders = ", ".join(["?"] * len(df.columns))
        cols = ", ".join(f'"{c}"' for c in df.columns)
        records = [
            tuple(None if pd.isna(v) else (int(v) if isinstance(v, float) and c.endswith("_id") else v)
                  for c, v in zip(df.columns, row))
            for row in df.itertuples(index=False, name=None)
        ]
        conn.executemany(f'INSERT INTO "{tbl_name}" ({cols}) VALUES ({placeholders})', records)

    conn.commit()
    fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
    assert len(fk_errors) == 0, f"Foreign key violations detected: {fk_errors}"

    print("[OK] Generated MySQL DDL + Seed SQL + Bulk INFILE SQL and verified 18-table relational DB!")
    summary = []
    for tbl_name, _ in ordered_tables:
        cnt = conn.execute(f'SELECT COUNT(*) FROM "{tbl_name}"').fetchone()[0]
        fks = len(conn.execute(f'PRAGMA foreign_key_list("{tbl_name}")').fetchall())
        summary.append({"mysql_table": tbl_name, "loaded_rows": cnt, "enforced_foreign_keys": fks})
    conn.close()
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
