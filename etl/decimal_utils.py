"""Strict Decimal utilities — ZERO float arithmetic for money, weights, or VAT."""

from __future__ import annotations

import hashlib
import json
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

Q_AED = Decimal("0.0001")
Q_AED_2 = Decimal("0.01")
Q_MT = Decimal("0.001")
Q_PCT = Decimal("0.0001")
ZERO = Decimal("0")


def to_decimal(val: Any, default: Decimal | None = None) -> Decimal | None:
    """Safely parse string/int/Decimal/float repr into strict Decimal without float math."""
    if val is None:
        return default
    if isinstance(val, Decimal):
        return val
    if isinstance(val, bool):
        return default
    s = str(val).strip().replace(",", "").replace("AED", "").replace("USD", "").strip()
    if s in ("", "-", "–", "—", "nan", "NaN", "None", "null", "N/A"):
        return default
    try:
        return Decimal(s)
    except InvalidOperation:
        return default


def q_aed(val: Decimal | None) -> Decimal:
    return (ZERO if val is None else val).quantize(Q_AED, rounding=ROUND_HALF_UP)


def q_aed2(val: Decimal | None) -> Decimal:
    return (ZERO if val is None else val).quantize(Q_AED_2, rounding=ROUND_HALF_UP)


def q_mt(val: Decimal | None) -> Decimal | None:
    if val is None:
        return None
    return val.quantize(Q_MT, rounding=ROUND_HALF_UP)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def json_safe(val: Any) -> Any:
    if isinstance(val, Decimal):
        return str(val)
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    return val


def dumps_canonical(obj: Any) -> str:
    return json.dumps(obj, default=json_safe, ensure_ascii=False, sort_keys=True)
