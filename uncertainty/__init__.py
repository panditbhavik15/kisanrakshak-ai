"""Calibrated uncertainty and bounded expert escalation (design-level, synthetic)."""

import os
from typing import Any

import yaml


def load_config(path: str) -> dict:
    if not os.path.exists(path):
        alt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), path)
        if os.path.exists(alt):
            path = alt
        else:
            raise ValueError(f"Config file not found: {path}")
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError("Config must be a mapping")
    # Validate.
    thr = cfg.get("threshold", 0.75)
    if not (0.0 <= float(thr) <= 1.0):
        raise ValueError(f"threshold must be in [0,1], got {thr}")
    b = cfg.get("budget", {}) or {}
    ws = b.get("window_size", 100)
    if not isinstance(ws, int) or ws <= 0:
        raise ValueError(f"window_size must be positive int, got {ws}")
    mr = b.get("max_reviews_per_window", 20)
    if not isinstance(mr, int) or mr < 0 or mr > ws:
        raise ValueError(f"max_reviews_per_window must be <= window_size, got {mr}")
    return cfg
