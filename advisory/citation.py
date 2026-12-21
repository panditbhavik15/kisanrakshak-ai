"""Citation helpers."""

from __future__ import annotations


def format_citation(entry: dict) -> str:
    return str(entry.get("citation", "")).strip()
