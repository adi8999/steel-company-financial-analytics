"""Row-level error quarantine collector (zero silent drops, idempotent IDs)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from .decimal_utils import dumps_canonical, sha256_text


@dataclass(frozen=True)
class QuarantineRecord:
    quarantine_id: str
    batch_id: str
    source_sheet: str
    source_row_num: int
    rule_id: str
    severity: str  # INFO_EXCLUDED | WARN_REVIEW | HIGH_INVALID | CRITICAL_DUPLICATE
    failure_reason: str
    raw_payload_json: str
    quarantined_at: str


@dataclass
class QuarantineCollector:
    batch_id: str
    records: list[QuarantineRecord] = field(default_factory=list)
    _seen_ids: set[str] = field(default_factory=set)

    def add(
        self,
        source_sheet: str,
        source_row_num: int,
        rule_id: str,
        severity: str,
        failure_reason: str,
        raw_payload: dict[str, Any],
    ) -> None:
        qid = sha256_text(f"{self.batch_id}|{source_sheet}|{source_row_num}|{rule_id}")[:32]
        if qid in self._seen_ids:
            return
        self._seen_ids.add(qid)
        self.records.append(
            QuarantineRecord(
                quarantine_id=qid,
                batch_id=self.batch_id,
                source_sheet=source_sheet,
                source_row_num=source_row_num,
                rule_id=rule_id,
                severity=severity,
                failure_reason=failure_reason[:500],
                raw_payload_json=dumps_canonical(raw_payload),
                quarantined_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            )
        )

    def summary_by_sheet(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in self.records:
            out[r.source_sheet] = out.get(r.source_sheet, 0) + 1
        return dict(sorted(out.items()))

    def summary_by_rule(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in self.records:
            key = f"{r.source_sheet}:{r.rule_id} ({r.severity})"
            out[key] = out.get(key, 0) + 1
        return dict(sorted(out.items()))
