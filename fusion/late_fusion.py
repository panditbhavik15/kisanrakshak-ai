"""Weighted late fusion strategy.

All per-modality scores are ILLUSTRATIVE placeholders derived from mock records.
No real disease probability is computed from raw pixels.
"""

import os
from typing import Any

import yaml

from .base import FusionStrategy

# ILLUSTRATIVE per-modality score mapping (score, confidence) in [0,1].
# These are placeholders, not learned or validated values.


def _leaf_image_score(record: dict) -> tuple[float, float]:
    # ILLUSTRATIVE: no model output in schema; constant placeholder.
    return 0.5, 0.6


def _pest_trap_score(record: dict) -> tuple[float, float]:
    # ILLUSTRATIVE: total count normalized by an arbitrary illustrative divisor.
    counts = record.get("counts_by_species", {}) or {}
    total = sum(int(v) for v in counts.values())
    score = min(1.0, max(0.0, total / 50.0))
    return score, 0.7


def _weather_score(record: dict) -> tuple[float, float]:
    # ILLUSTRATIVE: humidity fraction as a proxy score.
    humidity = float(record.get("humidity_pct", 0.0))
    score = min(1.0, max(0.0, humidity / 100.0))
    return score, 0.8


def _crop_stage_score(record: dict) -> tuple[float, float]:
    # ILLUSTRATIVE: susceptibility by growth stage.
    stage = str(record.get("stage", "")).lower()
    mapping = {
        "seedling": 0.3,
        "nursery": 0.3,
        "vegetative": 0.45,
        "flowering": 0.65,
        "fruiting": 0.85,
        "maturation": 0.55,
        "maturity": 0.55,
        "harvest": 0.4,
    }
    for key, value in mapping.items():
        if key in stage:
            return value, 0.7
    return 0.5, 0.6


def _outbreak_score(record: dict) -> tuple[float, float]:
    # ILLUSTRATIVE: severity to score.
    sev = str(record.get("severity", "low")).lower()
    mapping = {"low": 0.33, "medium": 0.66, "high": 1.0}
    return mapping.get(sev, 0.5), 0.7


SCORERS = {
    "leaf_image": _leaf_image_score,
    "pest_trap": _pest_trap_score,
    "weather": _weather_score,
    "crop_stage": _crop_stage_score,
    "outbreak": _outbreak_score,
}


def _load_config(config_path: str) -> dict:
    if not os.path.exists(config_path):
        # Fall back to path relative to this file's parent's parent (repo root).
        alt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), config_path)
        if os.path.exists(alt):
            config_path = alt
        else:
            raise ValueError(f"Config file not found: {config_path}")
    with open(config_path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError("Config must be a mapping")
    return cfg


class WeightedLateFusion(FusionStrategy):
    """Weighted late fusion over present modalities."""

    def __init__(self, config_path: str = "fusion/config.yaml"):
        self.config_path = config_path
        cfg = _load_config(config_path)
        weights = cfg.get("weights")
        if not isinstance(weights, dict):
            raise ValueError("Config 'weights' must be a mapping")
        for key, value in weights.items():
            if not isinstance(value, (int, float)):
                raise ValueError(f"Invalid weight for {key}: {value}")
            if value < 0:
                raise ValueError(f"Negative weight for {key}: {value}")
        if sum(weights.values()) <= 0:
            raise ValueError("Sum of weights must be greater than zero")
        self.weights = weights

    def fuse(self, records: dict[str, Any]) -> dict:
        scores: dict[str, float] = {}
        confidences: dict[str, float] = {}
        for modality, record in records.items():
            scorer = SCORERS.get(modality)
            if scorer is None:
                continue
            result = scorer(record if isinstance(record, dict) else {})
            if result is None:
                continue
            score, confidence = result
            scores[modality] = float(min(1.0, max(0.0, score)))
            confidences[modality] = float(min(1.0, max(0.0, confidence)))

        if not scores:
            raise ValueError("No modalities with contributing scores")

        present_weights = {m: float(self.weights.get(m, 0.0)) for m in scores}
        total_w = sum(present_weights.values())
        if total_w <= 0:
            raise ValueError("No positive weights for present modalities")
        norm = {m: w / total_w for m, w in present_weights.items()}

        risk_score = sum(norm[m] * scores[m] for m in scores)
        confidence = sum(norm[m] * confidences[m] for m in scores)
        risk_score = float(min(1.0, max(0.0, risk_score)))
        confidence = float(min(1.0, max(0.0, confidence)))

        return {
            "risk_score": risk_score,
            "confidence": confidence,
            "inputs_used": sorted(scores.keys()),
            "inputs_missing": [],
            "per_modality_scores": {m: scores[m] for m in sorted(scores.keys())},
            "notes": "illustrative, synthetic fusion output",
        }
