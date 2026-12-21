"""Audit log for escalation decisions."""

import json
import os
from datetime import datetime, timezone
from typing import Any


class AuditLog:
    def __init__(self):
        self._records: list[dict] = []

    def append(self, decision: Any) -> None:
        rec = {
            "assessment_id": getattr(decision, "assessment_id", None),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "raw_confidence": getattr(decision, "raw_confidence", None),
            "calibrated_confidence": getattr(decision, "calibrated_confidence", None),
            "threshold": getattr(decision, "threshold", None),
            "budget_state_before": getattr(decision, "budget_state_before", None),
            "budget_state_after": getattr(decision, "budget_state_after", None),
            "escalate": getattr(decision, "escalate", None),
            "reason": getattr(decision, "reason", None),
            "note": "illustrative, synthetic",
        }
        self._records.append(rec)

    def records(self) -> list[dict]:
        return list(self._records)

    def write_jsonl(self, path: str) -> int:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for rec in self._records:
                f.write(json.dumps(rec, default=str) + "\n")
        return len(self._records)
