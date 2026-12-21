"""Advisory audit log."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, List


class AdvisoryAuditLog:
    def __init__(self) -> None:
        self._records: List[dict] = []

    def append(self, response: Any, query: str, retriever_results: list) -> None:
        top_id = None
        top_score = 0.0
        if retriever_results:
            r0 = retriever_results[0]
            if isinstance(r0, dict):
                top_id = r0.get("entry_id")
                top_score = float(r0.get("score", 0.0))
        rec = {
            "response_id": getattr(response, "response_id", None) if not isinstance(response, dict) else response.get("response_id"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "language": getattr(response, "language", None) if not isinstance(response, dict) else response.get("language"),
            "urgency_tier": getattr(response, "urgency_tier", None) if not isinstance(response, dict) else response.get("urgency_tier"),
            "kb_entry_ids_used": getattr(response, "kb_entry_ids_used", []) if not isinstance(response, dict) else response.get("kb_entry_ids_used", []),
            "citations": getattr(response, "citations", []) if not isinstance(response, dict) else response.get("citations", []),
            "refusal": getattr(response, "refusal", False) if not isinstance(response, dict) else response.get("refusal", False),
            "refusal_reason": getattr(response, "refusal_reason", None) if not isinstance(response, dict) else response.get("refusal_reason"),
            "query": query,
            "top_retriever_entry_id": top_id,
            "top_retriever_score": top_score,
            "synthetic_note": "illustrative, synthetic",
        }
        self._records.append(rec)

    def write_jsonl(self, path: str) -> int:
        import os
        d=os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for r in self._records:
                f.write(json.dumps(r) + "\n")
        return len(self._records)
