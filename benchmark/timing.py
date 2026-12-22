"""Timing helpers."""

from __future__ import annotations
import time, contextlib, csv, json, os, sys
from typing import Any, Dict, List

try:
    import resource
except Exception:
    resource = None


class StageTimer:
    def __init__(self, name: str):
        self.name = name
        self.wall = 0.0
        self.peak_rss_kb = None

    def __enter__(self):
        self._start = time.perf_counter()
        if resource is not None:
            self._ru_before = resource.getrusage(resource.RUSAGE_SELF)
        return self

    def __exit__(self, *exc):
        self.wall = time.perf_counter() - self._start
        if resource is not None:
            ru = resource.getrusage(resource.RUSAGE_SELF)
            self.peak_rss_kb = int(ru.ru_maxrss)
            # on Linux maxrss is KB; on macOS bytes? note
        return False


def stage_timer(name: str):
    return StageTimer(name)


class BenchmarkRecorder:
    def __init__(self):
        self.rows: List[Dict[str, Any]] = []

    def record(self, name: str, wall: float, peak_rss_kb):
        self.rows.append({"stage": name, "wall_clock_seconds": wall, "peak_rss_kb": peak_rss_kb})

    def write_csv(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["stage", "wall_clock_seconds", "peak_rss_kb"])
            w.writeheader()
            w.writerows(self.rows)

    def write_json(self, path: str, metadata: dict = None):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = {"NOTE": "illustrative, synthetic", "metadata": metadata or {}, "rows": self.rows}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
