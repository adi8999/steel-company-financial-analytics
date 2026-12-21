"""
Phase 1 - Workbook Inspection
=============================
Profiles every worksheet of the ORIGINAL workbook WITHOUT modifying it.

Outputs (internal - contain real names, never publish):
    reports/internal/phase1/sheet_overview.csv
    reports/internal/phase1/row_classification.csv
    reports/internal/phase1/column_profile.csv
    reports/internal/phase1/text_issues.csv
    reports/internal/phase1/duplicate_rows.csv
    reports/internal/phase1/duplicate_keys.csv
    reports/internal/phase1/name_variants.csv
    reports/internal/phase1/amount_checks.csv

Run from the project root:
    python3 scripts/01_inspect_workbook.py
"""

import hashlib
import re
import warnings
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.utils import get_column_letter

warnings.filterwarnings("ignore")  # openpyxl warns about unsupported conditional formatting

# ---------------------------------------------------------------------------
# 1. Configuration
# ---------------------------------------------------------------------------
RAW_FILE = Path("data/raw/2-ALL REPORT.xlsx")
OUT_DIR = Path("reports/internal/phase1")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# The column that identifies a "real" record on each sheet (the party name).
# If this cell is empty, the row is a subtotal, a blank, or a follow-up row.
KEY_COLUMN = {
    "PURCHASE": "C",
    "CN PRIME": "C",
    "SALSE": "C",
    "CN PARTY": "C",
    "Services": "C",
    "Expenses": "B",
    "Export": "C",
    "Import": "B",
    "PAYMENT RECEIVABLE": "A",
    "PAYMENT PAYBLE": "B",
}

# Columns used to detect duplicated business keys (e.g., the same invoice twice).
BUSINESS_KEY = {
    "PURCHASE": ["SUPPLIER NAME", "INV.NO", "ITEM NAM"],
    "SALSE": ["INV NO"],
    "CN PRIME": ["TAX CREDIT NOTE NO", "ITEM NAM"],
    "CN PARTY": ["CREDIT NOTE NO", "ITEM NAM"],
    "Services": ["SUPPLIER NAME", "INV.NO", "NET AMOUNT"],
    "Expenses": ["PAID TO", "INV.NO"],
    "Export": ["INV NO", "ITEM NAME", "QTY NOS", "QTY MT"],
    "Import": ["CONTRACT NO"],
    "PAYMENT RECEIVABLE": ["LOCAL SALES  INV NO"],
    "PAYMENT PAYBLE": ["SUPPLIER NAME", "INV NO"],
}

# Columns holding party names - used to find spelling variants.
NAME_COLUMNS = {
    "PURCHASE": "SUPPLIER NAME", "CN PRIME": "BUTYERS NAME", "SALSE": "CUSTOMER NAME",
    "CN PARTY": "SUPPLIER NAME", "Services": "SUPPLIER NAME", "Export": "CUSTOMER NAME",
    "Import": "CUSTOMER NAME", "PAYMENT RECEIVABLE": "BUYER NAME",
    "PAYMENT PAYBLE": "SUPPLIER NAME",
}


# ---------------------------------------------------------------------------
# 2. Helper functions
# ---------------------------------------------------------------------------
def sha256(path: Path) -> str:
    """Fingerprint of the file - lets us prove later that the original never changed."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_formula(value) -> bool:
    return isinstance(value, str) and value.startswith("=")


def python_type(value) -> str:
    """Readable name for the type of a cell value."""
    if value is None or (isinstance(value, float) and pd.isna(value)) or value is pd.NaT:
        return "empty"
    if hasattr(value, "year"):
        return "date"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str) and value.strip() == "":
        return "blank-text"
    return "text"


def classify_row(sheet, excel_row, formula_row, value_row, header_labels):
    """Return one of: blank, header-repeat, transaction, subtotal, follow-up, placeholder."""
    non_empty = {k: v for k, v in formula_row.items() if v is not None}
    if not non_empty:
        return "blank"

    texts = {str(v).strip() for v in non_empty.values()}
    if len(texts) > 3 and texts.issubset({h.strip() for h in header_labels}):
        return "header-repeat"

    # Special case: on 'Import', multi-shipment contracts put CUSTOMER NAME (col B)
    # only on the first row, while sub-shipments still carry INV NO (col G).
    if sheet == "Import" and formula_row.get("G") not in (None, ""):
        return "transaction"

    # Special case: on 'PAYMENT RECEIVABLE', rows 58-120 are an accidental copy-paste block below Table1.
    if sheet == "PAYMENT RECEIVABLE" and excel_row == 59:
        return "duplicate-block"

    key_letter = KEY_COLUMN[sheet]
    if formula_row.get(key_letter) not in (None, ""):
        return "transaction"

    formulas = [v for v in non_empty.values() if is_formula(v)]
    if any("SUM(" in f.upper() for f in formulas):
        return "subtotal"
    # Only row-level formulas that evaluate to 0/None -> empty template rows
    if formulas and len(formulas) == len(non_empty) and all(
        value_row.get(k) in (0, None) for k in non_empty
    ) and sheet != "Import":
        return "placeholder"
    if formulas and len(formulas) == len(non_empty) and any(re.match(r"^=[A-Z]+\d+[-+]", f) for f in formulas):
        return "subtotal"
    return "follow-up"  # e.g., an extra payment instalment line or stray flag row


# ---------------------------------------------------------------------------
# 3. Read the workbook twice: once for formulas, once for calculated values
# ---------------------------------------------------------------------------
print(f"File: {RAW_FILE}  SHA-256: {sha256(RAW_FILE)}")
wb_formulas = openpyxl.load_workbook(RAW_FILE)                  # shows "=L2*K2"
wb_values = openpyxl.load_workbook(RAW_FILE, data_only=True)    # shows 43891.5

overview, row_class, col_profile = [], [], []
text_issues, dup_rows, dup_keys, amount_checks = [], [], [], []
name_values = []
transactions = {}   # sheet -> DataFrame of transaction rows (values)

for ws in wb_formulas.worksheets:
    name = ws.title
    wv = wb_values[name]

    # --- 3a. Header row (row 1). Columns with no header are labelled by letter.
    header = {}
    for cell in ws[1]:
        if cell.value is not None:
            header[cell.column_letter] = str(cell.value)
    header_labels = list(header.values())

    # --- 3b. Walk every row and classify it
    records = []
    for r in range(2, ws.max_row + 1):
        # get_column_letter(3) -> "C". (Merged cells have no .column_letter, so we compute it.)
        f_row = {get_column_letter(c): ws.cell(r, c).value for c in range(1, ws.max_column + 1)}
        v_row = {get_column_letter(c): wv.cell(r, c).value for c in range(1, ws.max_column + 1)}
        kind = classify_row(name, r, f_row, v_row, header_labels)
        row_class.append({"sheet": name, "excel_row": r, "row_type": kind})
        if kind == "transaction":
            rec = {"excel_row": r}
            for letter, value in v_row.items():
                col = header.get(letter, f"(no header) col {letter}")
                if col in rec:                       # duplicate header such as REMARKS twice
                    col = f"{col} [{letter}]"
                rec[col] = value
            records.append(rec)

    df = pd.DataFrame(records)
    # drop columns that are completely empty on transaction rows
    df = df.dropna(axis=1, how="all")
    transactions[name] = df

    counts = pd.Series([x["row_type"] for x in row_class if x["sheet"] == name]).value_counts()
    n_formulas = sum(is_formula(c.value) for row in ws.iter_rows() for c in row)
    overview.append({
        "sheet": name,
        "used_range": ws.dimensions,
        "excel_rows_incl_header": ws.max_row,
        "excel_columns": ws.max_column,
        "header_columns": len(header),
        "unnamed_columns_with_data": sum(1 for c in df.columns if str(c).startswith("(no header)")),
        "transaction_rows": int(counts.get("transaction", 0)),
        "subtotal_rows": int(counts.get("subtotal", 0)),
        "follow_up_rows": int(counts.get("follow-up", 0)),
        "blank_rows": int(counts.get("blank", 0)),
        "placeholder_rows": int(counts.get("placeholder", 0)),
        "header_repeat_rows": int(counts.get("header-repeat", 0)),
        "duplicate_block_rows": int(counts.get("duplicate-block", 0)),
        "formula_cells": n_formulas,
        "merged_ranges": ";".join(str(m) for m in ws.merged_cells.ranges),
        "excel_tables": ";".join(f"{t.name}({t.ref})" for t in ws.tables.values()),
    })

    # --- 3c. Column profile (transaction rows only)
    for col in df.columns:
        if col == "excel_row":
            continue
        s = df[col]
        kinds = s.map(python_type)
        types = kinds[kinds != "empty"].value_counts().to_dict()
        nums = pd.Series([float(v) for v, k in zip(s, kinds) if k == "number"], dtype=float)
        dates = pd.Series([pd.Timestamp(v) for v, k in zip(s, kinds) if k == "date"])
        col_profile.append({
            "sheet": name, "column": col, "rows": len(s),
            "missing": int((kinds == "empty").sum()),
            "missing_pct": round(100 * (kinds == "empty").mean(), 1),
            "unique_values": int(s.nunique(dropna=True)),
            "type_mix": "; ".join(f"{k}={v}" for k, v in types.items()),
            "min": nums.min() if len(nums) else (dates.min().date() if len(dates) else None),
            "max": nums.max() if len(nums) else (dates.max().date() if len(dates) else None),
            "negatives": int((nums < 0).sum()),
            "zeros": int((nums == 0).sum()),
        })

        # --- 3d. Text hygiene problems
        for idx, v in s.items():
            if isinstance(v, str):
                problems = []
                if "\t" in v: problems.append("tab")
                if "\n" in v: problems.append("line-break")
                if v != v.strip(): problems.append("leading/trailing space")
                if "  " in v.strip(): problems.append("double space")
                if v.strip().startswith('"'): problems.append("stray quote")
                if problems:
                    text_issues.append({"sheet": name, "excel_row": df.at[idx, "excel_row"],
                                        "column": col, "issue": ", ".join(problems), "value": repr(v)})

    # --- 3e. Exact duplicate rows (all columns except excel_row)
    cols = [c for c in df.columns if c != "excel_row"]
    if cols:
        d = df[df.duplicated(subset=cols, keep=False)]
        for _, row in d.iterrows():
            dup_rows.append({"sheet": name, "excel_row": row["excel_row"],
                             "signature": " | ".join(str(row[c]) for c in cols[:8])})

    # --- 3f. Duplicate business keys
    keys = [k for k in BUSINESS_KEY.get(name, []) if k in df.columns]
    if keys:
        clean = df[keys].astype(str).apply(lambda c: c.str.replace(r"\s+", " ", regex=True).str.strip())
        d = df[clean.duplicated(keep=False) & df[keys[0]].notna()]
        for _, row in d.iterrows():
            dup_keys.append({"sheet": name, "key_columns": "+".join(keys), "excel_row": row["excel_row"],
                             "key_value": " | ".join(str(row[k]).strip() for k in keys)})

    # --- 3g. Collect names for spelling-variant check
    if name in NAME_COLUMNS and NAME_COLUMNS[name] in df.columns:
        for v in df[NAME_COLUMNS[name]].dropna():
            name_values.append({"sheet": name, "raw_name": str(v)})

# ---------------------------------------------------------------------------
# 4. Amount checks: does NET x 5% = VAT and NET + VAT = TOTAL?
# ---------------------------------------------------------------------------
AMOUNT_COLS = {
    "PURCHASE": ("NET AMOUNT", "VAT 5%", "TOAL AMOUNT"),
    "SALSE": ("NET AMOUNT", "VAT 5%", "TOTAL AMOUNT"),
    "CN PRIME": ("NET AMOUNT", "VAT 5%", "TOAL AMOUNT"),
    "CN PARTY": ("NET AMOUNT", "VAT 5%", "TOAL AMOUNT"),
    "Services": ("NET AMOUNT", "VAT 5%", "TOAL AMOUNT"),
}
for sheet, (net_c, vat_c, tot_c) in AMOUNT_COLS.items():
    df = transactions[sheet]
    for _, r in df.iterrows():
        net = pd.to_numeric(r.get(net_c), errors="coerce")
        vat = pd.to_numeric(r.get(vat_c), errors="coerce")
        tot = pd.to_numeric(r.get(tot_c), errors="coerce")
        issue = []
        if pd.isna(net): issue.append("net missing")
        if pd.isna(tot): issue.append("total missing/non-numeric")
        if pd.notna(net) and pd.notna(vat) and net != 0:
            rate = round(vat / net, 4)
            if abs(rate - 0.05) > 0.001:
                issue.append(f"VAT rate {rate:.2%}")
        elif pd.isna(vat):
            issue.append("VAT blank")
        if pd.notna(net) and pd.notna(vat) and pd.notna(tot) and abs(net + vat - tot) > 0.01:
            issue.append("net+vat != total")
        if pd.notna(net) and net == 0: issue.append("zero amount")
        if issue:
            amount_checks.append({"sheet": sheet, "excel_row": r["excel_row"],
                                  "party": r.get(NAME_COLUMNS.get(sheet, ""), None),
                                  "net": net, "vat": vat, "total": tot, "issue": "; ".join(issue)})

# ---------------------------------------------------------------------------
# 5. Name variants: group names that become identical after normalising
# ---------------------------------------------------------------------------
def normalise(n: str) -> str:
    n = re.sub(r"\s+", " ", n.replace('"', "")).strip().upper()
    n = re.sub(r"[.,]", "", n)
    n = re.sub(r"\b(L ?L ?C|LLC|CO|COMPANY|FZE|FZCO|FZC|SP)\b", "", n)
    return re.sub(r"\s+", "", n)

names = pd.DataFrame(name_values)
names["normalised"] = names["raw_name"].map(normalise)
variants = (names.groupby("normalised")
                 .agg(spellings=("raw_name", lambda s: sorted({repr(x) for x in s})),
                      n_spellings=("raw_name", "nunique"),
                      sheets=("sheet", lambda s: sorted(set(s))),
                      rows=("raw_name", "size"))
                 .reset_index())
variants = variants[variants["n_spellings"] > 1].sort_values("n_spellings", ascending=False)

# ---------------------------------------------------------------------------
# 6. Save everything
# ---------------------------------------------------------------------------
pd.DataFrame(overview).to_csv(OUT_DIR / "sheet_overview.csv", index=False)
pd.DataFrame(row_class).to_csv(OUT_DIR / "row_classification.csv", index=False)
pd.DataFrame(col_profile).to_csv(OUT_DIR / "column_profile.csv", index=False)
pd.DataFrame(text_issues).to_csv(OUT_DIR / "text_issues.csv", index=False)
pd.DataFrame(dup_rows).to_csv(OUT_DIR / "duplicate_rows.csv", index=False)
pd.DataFrame(dup_keys).to_csv(OUT_DIR / "duplicate_keys.csv", index=False)
pd.DataFrame(amount_checks).to_csv(OUT_DIR / "amount_checks.csv", index=False)
variants.to_csv(OUT_DIR / "name_variants.csv", index=False)

pd.set_option("display.width", 220, "display.max_columns", 20)
print("\nSHEET OVERVIEW")
print(pd.DataFrame(overview).drop(columns=["merged_ranges", "excel_tables", "used_range"]).to_string(index=False))
print(f"\nText issues: {len(text_issues)} cells | exact duplicate rows: {len(dup_rows)} | "
      f"duplicate keys: {len(dup_keys)} | amount issues: {len(amount_checks)} | "
      f"names with >1 spelling: {len(variants)}")
print(f"Outputs written to {OUT_DIR}/")
