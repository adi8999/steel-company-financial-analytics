"""
Phase 9 - Final Repository-Wide Privacy & Integrity Audit
=========================================================
Run before every commit / publish:
    .venv/bin/python scripts/09_final_privacy_and_integrity_audit.py

Checks:
  1. The raw workbook is unchanged (SHA-256).
  2. No raw counterparty name, tax ID, cheque number, or confidential token
     (loaded strictly from gitignored `data/internal/` files) appears in ANY
     public file: code, docs, SQL, CSVs, notebook JSON, cleaned Excel workbook,
     interactive HTML preview, or the SQLite relational database.
"""

import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/2-ALL REPORT.xlsx")
EXPECTED_SHA = "27c3e0e441263d1435f9f1f88eeadd0c975d2943db8e3ddbb5aae6f33e1d0ca0"
PII_MAP = Path("data/internal/pii_anonymization_map.csv")
SENSITIVE_TOKENS_JSON = Path("data/internal/sensitive_audit_tokens.json")
PRIVATE_DIRS = ("data/raw", "data/internal", "reports/internal", "sales_dashboard_new", ".venv", ".git")
TEXT_SUFFIXES = {".md", ".py", ".sql", ".csv", ".dax", ".pq", ".json", ".html", ".txt", ".ipynb", ".gitignore"}


def build_patterns() -> list[tuple[str, re.Pattern]]:
    assert PII_MAP.exists(), f"Missing private PII map: {PII_MAP}"
    pii = pd.read_csv(PII_MAP)
    pats: list[tuple[str, re.Pattern]] = []
    for r in pii.itertuples():
        raw = str(r.canonical_raw_value).strip().upper()
        if r.entity_type in ("COUNTERPARTY", "TAX_ID") and len(raw) >= 4:
            pats.append((r.anonymized_id, re.compile(re.escape(raw))))
        elif r.entity_type == "CHEQUE_NO" and len(raw) >= 5:
            pats.append((r.anonymized_id, re.compile(r"\b" + re.escape(raw) + r"\b")))

    if SENSITIVE_TOKENS_JSON.exists():
        cfg = json.loads(SENSITIVE_TOKENS_JSON.read_text(encoding="utf-8"))
        extra_tokens = cfg.get("extra_sensitive_tokens", [])
        pats += [("SENSITIVE_TOKEN", re.compile(re.escape(t.upper()))) for t in extra_tokens]
        doc_tokens = cfg.get("document_prefix_tokens", [])
        pats += [("RAW_DOC_PREFIX", re.compile(re.escape(t.upper()))) for t in doc_tokens]
    return pats


def scan_text(label: str, text: str, pats, leaks: list) -> None:
    up = text.upper()
    for tag, pat in pats:
        if pat.search(up):
            leaks.append((label, tag))


def main() -> int:
    sha = hashlib.sha256(RAW.read_bytes()).hexdigest()
    assert sha == EXPECTED_SHA, "Raw workbook changed!"
    print(f"[OK] Raw workbook unchanged (SHA-256 {sha[:16]}...)")

    pats = build_patterns()
    leaks: list = []
    n_files = 0

    for p in sorted(Path(".").rglob("*")):
        if not p.is_file() or any(str(p).startswith(d) for d in PRIVATE_DIRS) or "__pycache__" in str(p):
            continue
        if p.suffix in TEXT_SUFFIXES or p.name == ".gitignore":
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if p.suffix == ".ipynb":
                txt = re.sub(r'"image/png":\s*"[^"]+"', '"image/png": ""', txt)
            scan_text(str(p), txt, pats, leaks)
            n_files += 1
        elif p.suffix == ".xlsx":
            for sheet, df in pd.read_excel(p, sheet_name=None).items():
                scan_text(f"{p}::{sheet}", df.to_csv(index=False), pats, leaks)
            n_files += 1
        elif p.suffix == ".db":
            con = sqlite3.connect(p)
            for (tbl,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'"):
                df = pd.read_sql_query(f'SELECT * FROM "{tbl}"', con)
                scan_text(f"{p}::{tbl}", df.to_csv(index=False), pats, leaks)
            con.close()
            n_files += 1

    if leaks:
        print(f"[FAIL] {len(leaks)} possible leaks (raw values hidden):")
        for loc, tag in sorted(set(leaks)):
            print(f"   {loc} -> {tag}")
        return 1

    print(f"[OK] 0 leaks across {n_files} public files ({len(pats)} confidential patterns checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
