"""Lightweight digital twin and causal explainability (illustrative)."""

import os
from typing import Any

import yaml


def load_config(path: str) -> dict:
    if not os.path.exists(path):
        raise ValueError(f"Config file not found: {path}")
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError("Config must be a mapping")
    ws = cfg.get("weather_window_size", 10)
    if not isinstance(ws, int) or ws <= 0:
        raise ValueError(f"weather_window_size must be positive int, got {ws}")
    return cfg
