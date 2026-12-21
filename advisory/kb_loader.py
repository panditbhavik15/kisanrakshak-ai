"""Knowledge-base loader with citation validation."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional


class KnowledgeBase:
    def __init__(self) -> None:
        self._entries: List[Dict[str, Any]] = []

    def load(self, kb_dir: str) -> None:
        self._entries = []
        entries_dir = os.path.join(kb_dir, "entries")
        if not os.path.isdir(entries_dir):
            raise FileNotFoundError(f"KB entries directory not found: {entries_dir}")
        for name in sorted(os.listdir(entries_dir)):
            if not (name.endswith(".yaml") or name.endswith(".yml") or name.endswith(".md")):
                continue
            path = os.path.join(entries_dir, name)
            if not os.path.isfile(path):
                continue
            if name.endswith(".md"):
                continue
            import yaml
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            if not isinstance(data, dict):
                raise ValueError(f"Entry file {name} did not parse to a dict.")
            self._validate_entry(data, name)
            self._entries.append(data)

    def _validate_entry(self, entry: Dict[str, Any], filename: str) -> None:
        required = ["entry_id", "crop", "disease_or_pest", "summary",
                    "recommended_action", "urgency_tier", "citation", "source_type"]
        for field in required:
            if field not in entry or entry.get(field) in (None, ""):
                raise ValueError(
                    f"KB entry '{entry.get('entry_id', filename)}' missing required field: {field}"
                )
        if not str(entry.get("citation", "")).strip():
            raise ValueError(
                f"KB entry '{entry.get('entry_id', filename)}' missing citation"
            )
        for forbidden in ("probability", "accuracy"):
            text = (str(entry.get("summary", "")) + " " +
                    str(entry.get("recommended_action", ""))).lower()
            if forbidden in text:
                raise ValueError(
                    f"KB entry '{entry.get('entry_id', filename)}' contains forbidden numeric claim: {forbidden}"
                )

    def entries(self) -> List[Dict[str, Any]]:
        return list(self._entries)

    def get(self, entry_id: str) -> Optional[Dict[str, Any]]:
        for e in self._entries:
            if e.get("entry_id") == entry_id:
                return e
        return None
