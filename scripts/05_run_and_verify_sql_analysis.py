"""
Phase 5 - Execute & Verify MySQL 8.0+ Analytical Queries Against Relational Mirror
==================================================================================
1. Parses every tagged analytical query (`[Q01]` .. `[Q12B]`) directly from
   `sql/03_analytical_queries_mysql.sql`.
2. Adapts only the 3 MySQL scalar helper functions (`DATE_FORMAT`, `YEAR`, `CONCAT`)
   to SQLite 3.53 syntax so the exact JOINs, CTEs, CASE rules, HAVING filters, and
   Window Functions execute live against `data/processed/steel_analytics.db`.
3. Asserts strict accounting & zero-fan-out invariants across all query outputs.
4. Exports anonymized query result CSVs to `reports/sql_results/`.

Run from the project root:
    python3 scripts/05_run_and_verify_sql_analysis.py
"""

import re
import sqlite3
from pathlib import Path

import pandas as pd

SQL_SCRIPT_PATH = Path("sql/03_analytical_queries_mysql.sql")
SQLITE_DB_PATH = Path("data/processed/steel_analytics.db")
RESULTS_DIR = Path("reports/sql_results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def adapt_mysql_to_sqlite(mysql_query: str) -> str:
    """Translate MySQL date/string scalar helpers to SQLite 3.53 without altering SQL logic."""
    q = mysql_query.strip()
    # DATE_FORMAT(expr, '%Y-%m') -> STRFTIME('%Y-%m', expr)
    q = re.sub(
        r"DATE_FORMAT\(\s*([^,]+?)\s*,\s*'%Y-%m'\s*\)",
        r"STRFTIME('%Y-%m', \1)",
        q,
        flags=re.IGNORECASE,
    )
    # YEAR(expr) -> CAST(STRFTIME('%Y', expr) AS INTEGER)
    q = re.sub(
        r"\bYEAR\(\s*([^)]+?)\s*\)",
        r"CAST(STRFTIME('%Y', \1) AS INTEGER)",
        q,
        flags=re.IGNORECASE,
    )
    # CONCAT(a, b) -> (a || b)
    q = re.sub(
        r"\bCONCAT\(\s*([^,]+?)\s*,\s*([^)]+?)\s*\)",
        r"(\1 || \2)",
        q,
        flags=re.IGNORECASE,
    )
    return q


def parse_tagged_queries(sql_text: str) -> list[tuple[str, str, str]]:
    """Extract `(query_id, title_slug, sql_statement)` blocks from the SQL script."""
    pattern = re.compile(
        r"--\s*\[(?P<qid>Q\d+[A-Z]?)\]\s*(?P<title>[^\n]+)\n(?P<body>.*?)(?=--\s*===\n--\s*\[Q|\Z)",
        flags=re.DOTALL,
    )
    # Simpler block split on `-- [Qxx]`
    headers = list(re.finditer(r"--\s*\[(Q\d+[A-Z]?)\]\s*([^\n]+)", sql_text))
    extracted: list[tuple[str, str, str]] = []
    for idx, match in enumerate(headers):
        qid = match.group(1).strip()
        raw_title = match.group(2).strip()
        start = match.end()
        end = headers[idx + 1].start() if idx + 1 < len(headers) else len(sql_text)
        chunk = sql_text[start:end]
        # Strip comment lines at top of chunk and trailing semicolons
        sql_lines = [
            ln for ln in chunk.splitlines()
            if not ln.strip().startswith("--") and not ln.strip().upper().startswith("USE ")
        ]
        stmt = "\n".join(sql_lines).strip().rstrip(";").strip()
        slug = re.sub(r"[^a-z0-9]+", "_", raw_title.lower()).strip("_")[:55]
        extracted.append((qid, slug, stmt))
    return extracted


def main() -> None:
    assert SQL_SCRIPT_PATH.exists(), f"Missing {SQL_SCRIPT_PATH}"
    assert SQLITE_DB_PATH.exists(), f"Missing {SQLITE_DB_PATH}"

    sql_text = SQL_SCRIPT_PATH.read_text(encoding="utf-8")
    queries = parse_tagged_queries(sql_text)
    assert len(queries) == 14, f"Expected 14 tagged analytical queries, found {len(queries)}"

    conn = sqlite3.connect(SQLITE_DB_PATH)
    results: dict[str, pd.DataFrame] = {}

    print(f"Executing {len(queries)} analytical SQL queries from {SQL_SCRIPT_PATH}...\n")
    for qid, slug, mysql_stmt in queries:
        sqlite_stmt = adapt_mysql_to_sqlite(mysql_stmt)
        df = pd.read_sql_query(sqlite_stmt, conn)
        out_csv = RESULTS_DIR / f"{qid.lower()}_{slug}.csv"
        df.to_csv(out_csv, index=False)
        results[qid] = df
        print(f"=== [{qid}] -> {out_csv.name} ({len(df)} rows) ===")
        print(df.to_string(index=False))
        print()

    conn.close()

    # ------------------------------------------------------------------
    # Strict Accounting & Zero-Fan-Out Reconciliation Assertions
    # ------------------------------------------------------------------
    q01 = results["Q01"].set_index("kpi_code")["amount"].to_dict()
    assert round(q01["KPI_01_TOTAL"], 2) == 23255615.52, f"Q01 Net Revenue mismatch: {q01['KPI_01_TOTAL']}"
    assert round(q01["KPI_02A"], 2) == 13742157.06, f"Q01 Net Domestic Purchases mismatch: {q01['KPI_02A']}"
    assert round(q01["KPI_02B_USD"], 2) == 4206659.69, f"Q01 Import USD mismatch: {q01['KPI_02B_USD']}"
    assert round(q01["KPI_03_TOTAL"], 2) == 895603.27, f"Q01 Total OpEx mismatch: {q01['KPI_03_TOTAL']}"
    assert round(q01["KPI_10"], 2) == 1362085.64, f"Q01 AR Collected mismatch: {q01['KPI_10']}"
    assert round(q01["KPI_12"], 2) == 1868750.72, f"Q01 AR Outstanding mismatch: {q01['KPI_12']}"

    # Q02, Q03, and Q05 must all conserve exact Total Net Revenue (AED 23,255,615.52) with zero fan-out!
    assert round(results["Q02"]["total_net_revenue_aed"].sum(), 2) == 23255615.52
    assert round(results["Q03"]["net_revenue_aed"].sum(), 2) == 23255615.52
    assert round(results["Q05"]["total_net_revenue_aed"].sum(), 2) == 23255615.52

    # Q04 must conserve net domestic purchases (13,742,157.06) and import USD (4,206,659.69)
    assert round(results["Q04"]["net_domestic_purchases_aed"].sum(), 2) == 13742157.06
    assert round(results["Q04"]["import_value_usd"].sum(), 2) == 4206659.69

    # Q08 must conserve true OpEx (895,603.27), pass-through base (2,088,782.43), and vehicle CapEx (133,500.00)
    assert round(results["Q08"]["total_true_opex_aed"].sum(), 2) == 895603.27
    assert round(results["Q08"]["memo_excluded_cargo_base_aed"].sum(), 2) == 2088782.43
    assert round(results["Q08"]["memo_excluded_vehicle_capex_aed"].sum(), 2) == 133500.00

    # Q09 & Q09B must conserve export revenue (6,813,092.82) and import CIF USD (4,206,659.69)
    assert round(results["Q09"]["export_aed_ksa"].sum(), 2) == 6813092.82
    assert round(results["Q09B"]["total_cif_usd"].sum(), 2) == 4206659.69

    # Q11, Q12A, and Q12B must conserve exact outstanding balances without fan-out!
    assert round(results["Q11"]["net_unposted_balance_aed"].sum(), 2) == 1868750.72
    assert round(results["Q12A"]["total_outstanding_ap_aed"].sum(), 2) == 1141297.46
    assert round(results["Q12B"]["invoiced_usd"].sum(), 2) == 4206659.69
    assert round(results["Q12B"]["total_paid_usd"].sum(), 2) == 3520988.54
    assert round(results["Q12B"]["outstanding_balance_usd"].sum(), 2) == 685671.15

    print("[OK] All 14 SQL queries executed cleanly and passed 100% of financial & zero-fan-out assertions!")


if __name__ == "__main__":
    main()
