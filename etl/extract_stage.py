"""Phase 1: Raw Excel -> Staging Extractor with Row-Level Quarantine Routing."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import openpyxl

from .config import RAW_SHEETS, SheetSpec
from .decimal_utils import dumps_canonical, sha256_file, sha256_text, to_decimal
from .quarantine import QuarantineCollector


@dataclass
class SheetExtract:
    spec: SheetSpec
    raw_max_row: int
    raw_max_col: int
    raw_non_empty_rows: int
    staged_rows: list[dict[str, Any]]
    valid_candidate_count: int
    quarantined_count: int
    sheet_payload_sha256: str


def _cell_str(v: Any) -> str | None:
    if v is None:
        return None
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(v, date):
        return v.isoformat()
    return str(v)


def _classify_row_quarantine(spec: SheetSpec, row_num: int, row_vals: list[str | None], seen_sigs: set[str]) -> tuple[str, str, str] | None:
    """Inspect a raw staging row; return (rule_id, severity, reason) if quarantined."""
    joined_upper = " ".join(v.strip().upper() for v in row_vals if v and v.strip())
    # 1. Voided sales placeholders (SALSE)
    if spec.excel_name == "SALSE" and "INV-CANCELLED" in joined_upper:
        return ("SAL_CANCELLED", "INFO_EXCLUDED", "Cancelled invoice placeholder (zero value, no invoice date)")

    # 2. Accidental copy-paste block below Table1 in PAYMENT RECEIVABLE (rows 58..120)
    if spec.excel_name == "PAYMENT RECEIVABLE" and row_num >= 58:
        return ("AR_COPY_PASTE_BLOCK", "HIGH_INVALID", "Trailing duplicate copy-paste block below AR Table1 (rows 58-120)")

    # 3. Subtotal / Total rows
    first_cells = " ".join((v or "").strip().upper() for v in row_vals[:5])
    if any(kw in first_cells for kw in spec.subtotal_keywords):
        return ("SUBTOTAL_ROW", "INFO_EXCLUDED", "Embedded worksheet subtotal/grand-total row (prevents double-counting)")

    # 4. Purely numeric-only footer row with empty entity & invoice cols
    if len(row_vals) >= 4:
        id_text = " ".join((v or "").strip() for v in row_vals[:6])
        has_alpha = any(ch.isalpha() for ch in id_text)
        has_num = any(to_decimal(v) is not None for v in row_vals[4:])
        if not has_alpha and has_num:
            return ("ORPHAN_SUMMARY_FOOTER", "INFO_EXCLUDED", "Summary total row lacking entity/document identifiers")

    # 5. Exact cell-for-cell duplicate row inside same sheet (e.g., SALSE Row 196)
    sig = sha256_text("|".join((v or "").strip() for v in row_vals))
    if sig in seen_sigs:
        return ("EXACT_DUPLICATE_ROW", "CRITICAL_DUPLICATE", "Exact cell-for-cell duplicate of an earlier row in same worksheet")
    seen_sigs.add(sig)

    # 6. Negative or malformed text in monetary column check (soft flag only for SALSE/PURCHASE/Expenses)
    if spec.excel_name in ("SALSE", "PURCHASE", "Export") and row_num > 1:
        # Locate probable net amount cell
        idx = 10 if spec.excel_name in ("SALSE", "Export") else 12
        if idx < len(row_vals) and row_vals[idx] is not None and row_vals[idx].strip() not in ("", "-", "–"):
            if to_decimal(row_vals[idx]) is None:
                return ("MALFORMED_MONEY_TEXT", "HIGH_INVALID", f"Non-numeric text in monetary column col[{idx+1}]: {row_vals[idx]!r}")

    return None


def extract_workbook_to_staging(
    workbook_path: Path,
    batch_id: str,
    quarantine: QuarantineCollector,
) -> tuple[str, list[SheetExtract]]:
    """Extract all 10 confirmed raw sheets verbatim into staging payloads + quarantine."""
    if not workbook_path.exists():
        raise FileNotFoundError(f"Raw workbook not found: {workbook_path}")

    wb_sha256 = sha256_file(workbook_path)
    loaded_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    wb = openpyxl.load_workbook(workbook_path, read_only=True, data_only=True)

    missing_sheets = [s.excel_name for s in RAW_SHEETS if s.excel_name not in wb.sheetnames]
    if missing_sheets:
        raise ValueError(f"Missing expected Excel worksheets: {missing_sheets}")

    extracts: list[SheetExtract] = []
    for spec in RAW_SHEETS:
        ws = wb[spec.excel_name]
        raw_non_empty = 0
        staged_rows: list[dict[str, Any]] = []
        valid_candidates = 0
        q_count = 0
        seen_sigs: set[str] = set()
        headers: list[str] = []

        for r_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
            vals = [_cell_str(x) for x in row]
            if not any(v is not None and v.strip() != "" for v in vals):
                continue
            raw_non_empty += 1
            if r_idx == 1:
                headers = [(v.strip().replace("\n", " ") if v and v.strip() else f"col_{i+1}") for i, v in enumerate(vals)]
                continue

            payload = {
                (headers[i] if i < len(headers) else f"col_{i+1}"): (vals[i] if i < len(vals) else None)
                for i in range(max(len(headers), len(vals)))
            }
            raw_json = dumps_canonical(payload)
            staged_rows.append(
                {
                    "_source_sha256": wb_sha256,
                    "_source_row_num": r_idx,
                    "_batch_id": batch_id,
                    "_source_file": workbook_path.name,
                    "_loaded_at": loaded_at,
                    "_raw_payload_json": raw_json,
                }
            )

            q_hit = _classify_row_quarantine(spec, r_idx, vals, seen_sigs)
            if q_hit is not None:
                rule_id, sev, reason = q_hit
                quarantine.add(spec.excel_name, r_idx, rule_id, sev, reason, payload)
                q_count += 1
            else:
                valid_candidates += 1

        sheet_hash = sha256_text(dumps_canonical([r["_raw_payload_json"] for r in staged_rows]))
        extracts.append(
            SheetExtract(
                spec=spec,
                raw_max_row=ws.max_row or 0,
                raw_max_col=ws.max_column or 0,
                raw_non_empty_rows=raw_non_empty,
                staged_rows=staged_rows,
                valid_candidate_count=valid_candidates,
                quarantined_count=q_count,
                sheet_payload_sha256=sheet_hash,
            )
        )

    wb.close()
    return wb_sha256, extracts
