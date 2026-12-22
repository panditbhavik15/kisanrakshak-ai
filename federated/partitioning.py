"""Partition Phase 5 scenarios into synthetic clients."""

from __future__ import annotations

import os
import random
from collections import Counter
from typing import Any, Dict, List, Tuple

import yaml


def partition_scenario(scenario_path: str, n_clients: int, seed: int) -> Tuple[Dict[str, List[dict]], Dict[str, Any]]:
    if n_clients <= 0:
        raise ValueError("n_clients must be > 0")
    with open(scenario_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    timesteps = list(data.get("timesteps", []))
    # sort by crop_stage for non-IID contiguous chunks
    ordered = sorted(timesteps, key=lambda ts: str(ts.get("crop_stage", ts.get("records", {}).get("crop_stage", {}).get("stage", ""))))
    rng = random.Random(seed)
    rng.shuffle(ordered)  # deterministic shuffle then chunk? To keep non-IID, sort back by stage
    ordered = sorted(timesteps, key=lambda ts: str(ts.get("crop_stage", ts.get("records", {}).get("crop_stage", {}).get("stage", ""))))
    # distribute into contiguous chunks
    clients: Dict[str, List[dict]] = {f"client_{i}": [] for i in range(n_clients)}
    # chunk sizes
    base = len(ordered) // n_clients
    rem = len(ordered) % n_clients
    idx = 0
    for i in range(n_clients):
        size = base + (1 if i < rem else 0)
        clients[f"client_{i}"] = list(ordered[idx:idx + size])
        idx += size
    # partition report
    report: Dict[str, Any] = {}
    for cid, ts in clients.items():
        stages = Counter()
        for t in ts:
            stage = t.get("crop_stage")
            if stage is None:
                cs = t.get("records", {}).get("crop_stage", {})
                stage = cs.get("stage") if isinstance(cs, dict) else None
            stages[str(stage)] += 1
        report[cid] = {"total": len(ts), "crop_stages": dict(stages)}
    return clients, report
