"""Laplace DP helpers."""

from __future__ import annotations
import random
from typing import Dict


def add_laplace_noise(value: float, epsilon: float, sensitivity: float, seed: int) -> float:
    """Laplace DP applied to aggregate counts. Illustrative; no formal privacy guarantee claimed."""
    rng = random.Random(seed)
    scale = sensitivity / max(epsilon, 1e-9)
    u = rng.random() - 0.5
    return float(value - scale * (1 if u >= 0 else -1) * (0 if u == 0 else __import__("math").log(1 - 2 * abs(u))))


def apply_dp_to_counts(counts: dict, epsilon: float, seed: int) -> dict:
    out = dict(counts)
    rng_seed = seed
    for k, v in list(out.items()):
        if isinstance(v, (int, float)):
            out[k] = add_laplace_noise(float(v), epsilon, 1.0, rng_seed)
            rng_seed += 1
    return out
