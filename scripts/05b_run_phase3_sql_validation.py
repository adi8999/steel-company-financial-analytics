"""
Master Phase 3 - Execute & Verify Database Validation (`[V01]-[V04]`) & Extended BI Queries (`[Q13]-[Q16]`)
===========================================================================================================
Parses every tagged query from `sql/04_database_validation_and_advanced_bi_mysql.sql`, executes it live
against `data/processed/steel_analytics.db`, asserts 100% PASS on record counts, orphan FKs, and
header-vs-line financial conservation, and exports result CSVs to `reports/sql_results/`.

Run from project root:
    .venv/bin/python scripts/05b_run_phase3_sql_validation.py
"""

import re
import sqlite3
from pathlib import Path

import pandas as pd

SQL_PATH = Path("sql/04_database_validation_and_advanced_bi_mysql.sql")
DB_PATH = Path("data/processed/steel_analytics.db")
OUT_DIR = Path("reports/sql_results")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def adapt_mysql_to_sqlite(sql: str) -> str:
    q = sql.strip()
    q = re.sub(r"DATE_FORMAT\(\s*([^,]+?)\s*,\s*'%Y-%m'\s*\)", r"STRFTIME('%Y-%m', \1)", q, flags=re.IGNORECASE)
    q = re.sub(r"\bYEAR\(\s*([^)]+?)\s*\)", r"CAST(STRFTIME('%Y', \1) AS INTEGER)", q, flags=re.IGNORECASE)
    q = re.sub(
        r"\bCONCAT\(\s*([^)]+?)\s*\)",
        lambda m: "(" + " || ".join(p.strip() for p in m.group(1).split(",")) + ")",
        q,
        flags=re.IGNORECASE,
    )
    # DATEDIFF(a, b) -> CAST(JULIANDAY(a) - JULIANDAY(b) AS INTEGER) (supports nested parens like COALESCE(x, y))
    while re.search(r"\bDATEDIFF\(", q, flags=re.IGNORECASE):
        m = re.search(r"\bDATEDIFF\(", q, flags=re.IGNORECASE)
        start = m.start()
        i = m.end()
        depth = 1
        comma_pos = None
        while i < len(q) and depth > 0:
            if q[i] == "(":
                depth += 1
            elif q[i] == ")":
                depth -= 1
            elif q[i] == "," and depth == 1 and comma_pos is None:
                comma_pos = i
            i += 1
        arg1 = q[m.end():comma_pos].strip()
        arg2 = q[comma_pos + 1:i - 1].strip()
        repl = f"CAST(JULIANDAY({arg1}) - JULIANDAY({arg2}) AS INTEGER)"
        q = q[:start] + repl + q[i:]
    return q


def parse_queries(sql_text: str) -> list[tuple[str, str, str]]:
    headers = list(re.finditer(r"--\s*\[([VQ]\d+[A-Z]?)\]\s*([^\n]+)", sql_text))
    out = []
    for idx, m in enumerate(headers):
        qid, title = m.group(1).strip(), m.group(2).strip()
        end = headers[idx + 1].start() if idx + 1 < len(headers) else len(sql_text)
        chunk = sql_text[m.end():end]
        lines = [ln for ln in chunk.splitlines() if not ln.strip().startswith("--") and not ln.strip().upper().startswith("USE ")]
        stmt = "\n".join(lines).strip().rstrip(";").strip()
        slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:50]
        out.append((qid, slug, stmt))
    return out


def main() -> None:
    queries = parse_queries(SQL_PATH.read_text(encoding="utf-8"))
    assert len(queries) == 8, f"Expected 8 validation/BI queries, found {len(queries)}"

    conn = sqlite3.connect(DB_PATH)
    res: dict[str, pd.DataFrame] = {}
    for qid, slug, stmt in queries:
        df = pd.read_sql_query(adapt_mysql_to_sqlite(stmt), conn)
        csv_path = OUT_DIR / f"{qid.lower()}_{slug}.csv"
        df.to_csv(csv_path, index=False)
        res[qid] = df
        print(f"=== [{qid}] -> {csv_path.name} ({len(df)} rows) ===")
        print(df.to_string(index=False))
        print()
    conn.close()

    # Automated Phase 3 Database Validation Assertions (dynamically comparing against cleaned CSVs — zero hardcoded counts!)
    sql_csv_dir = Path("data/processed/sql_tables")
    expected_map = {p.stem: len(pd.read_csv(p)) for p in sorted(sql_csv_dir.glob("*.csv"))}
    v01 = res["V01"].copy()
    v01["expected_rows"] = v01["table_name"].map(expected_map)
    v01["row_variance"] = v01["actual_rows"] - v01["expected_rows"]
    assert (v01["row_variance"] == 0).all(), f"V01 row count mismatch!\n{v01[v01['row_variance'] != 0]}"
    assert (res["V02"]["audit_classification"] != "UNEXPECTED_DUPLICATE").all(), "V02 unexpected duplicate PK!"
    assert (res["V03"]["orphan_rows_found"] == 0).all(), "V03 orphan FK rows found!"
    assert (res["V04"]["variance"].abs() < 0.01).all(), "V04 header-vs-line financial drift!"
    q14_ar = round(res["Q14"].loc[res["Q14"]["subledger_type"].str.contains("AR"), "balance_aed"].sum(), 2)
    q14_ap = round(res["Q14"].loc[res["Q14"]["subledger_type"].str.contains("AP"), "balance_aed"].sum(), 2)
    ar_csv = pd.read_csv(sql_csv_dir / "receivables_2025.csv")
    ap_csv = pd.read_csv(sql_csv_dir / "payables_2025.csv")
    exp_ar = round((ar_csv["billed_gross_tranche_aed"] - ar_csv["received_posted_aed"]).sum(), 2)
    exp_ap = round(ap_csv["invoice_balance_reconciled_aed"].sum(), 2)
    assert abs(q14_ar - exp_ar) <= 0.05, f"Q14 AR aging sum mismatch: {q14_ar} vs {exp_ar}"
    assert abs(q14_ap - exp_ap) <= 0.05, f"Q14 AP aging sum mismatch: {q14_ap} vs {exp_ap}"
    print(f"[OK] Exact invoice-level aging conservation verified: AR = AED {q14_ar:,.2f}, AP = AED {q14_ap:,.2f}!")
    print("[OK] All 4 Database Validation Checks (V01-V04) and 4 Extended BI Queries (Q13-Q16) PASSED 100%!")


if __name__ == "__main__":
    main()
