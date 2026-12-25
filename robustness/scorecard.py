"""Transparent Robustness Scorecard (no arbitrary rankings or letter grades).

Combines five explicitly weighted dimensions and reports raw metric values,
normalized [0, 1] component scores, explicit weights, and limitations.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


DEFAULT_WEIGHTS: Dict[str, float] = {
    "clean_performance": 0.25,
    "corruption_robustness": 0.25,
    "domain_generalization": 0.20,
    "calibration_quality": 0.15,
    "abstention_performance": 0.15,
}


def _clamp01(x: float) -> float:
    return float(max(0.0, min(1.0, x)))


def compute_scorecard(
    clean_accuracy: float,
    clean_macro_f1: float,
    mean_corruption_retention: float,
    domain_retention_ratio: float,
    ece: float,
    brier_score: float,
    selective_accuracy: float,
    coverage: float,
    weights: Optional[Dict[str, float]] = None,
    limitations: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Compute an explicit, weighted research scorecard.

    No arbitrary scientific rankings or grades are assigned. Every weight,
    formula, and raw input metric is returned verbatim.
    """
    w = dict(weights or DEFAULT_WEIGHTS)
    weight_sum = sum(w.values())
    if abs(weight_sum - 1.0) > 1e-6:
        raise ValueError(f"Scorecard weights must sum to 1.0, got {weight_sum:.6f}")

    comp_clean = _clamp01(0.5 * clean_accuracy + 0.5 * clean_macro_f1)
    comp_corruption = _clamp01(mean_corruption_retention)
    comp_domain = _clamp01(domain_retention_ratio)
    comp_calibration = _clamp01(0.5 * (1.0 - ece) + 0.5 * (1.0 - brier_score))
    # Abstention utility balances selective accuracy and coverage cleanly.
    comp_abstention = _clamp01(selective_accuracy * (0.5 + 0.5 * coverage))

    components = [
        {
            "key": "clean_performance",
            "label": "Clean-data Performance",
            "formula": "0.5 * accuracy + 0.5 * macro_f1",
            "raw_metrics": {
                "accuracy": round(float(clean_accuracy), 4),
                "macro_f1": round(float(clean_macro_f1), 4),
            },
            "score": round(comp_clean, 4),
            "weight": round(float(w["clean_performance"]), 4),
            "weighted_contribution": round(comp_clean * w["clean_performance"], 4),
        },
        {
            "key": "corruption_robustness",
            "label": "Corruption Robustness",
            "formula": "clamp01(mean(corrupted_acc / clean_acc))",
            "raw_metrics": {
                "mean_relative_retention": round(float(mean_corruption_retention), 4),
            },
            "score": round(comp_corruption, 4),
            "weight": round(float(w["corruption_robustness"]), 4),
            "weighted_contribution": round(comp_corruption * w["corruption_robustness"], 4),
        },
        {
            "key": "domain_generalization",
            "label": "Cross-Dataset Generalization",
            "formula": "clamp01(target_acc / source_acc)",
            "raw_metrics": {
                "domain_retention_ratio": round(float(domain_retention_ratio), 4),
            },
            "score": round(comp_domain, 4),
            "weight": round(float(w["domain_generalization"]), 4),
            "weighted_contribution": round(comp_domain * w["domain_generalization"], 4),
        },
        {
            "key": "calibration_quality",
            "label": "Calibration Quality",
            "formula": "0.5 * (1 - ECE) + 0.5 * (1 - Brier)",
            "raw_metrics": {
                "ece": round(float(ece), 4),
                "brier_score": round(float(brier_score), 4),
            },
            "score": round(comp_calibration, 4),
            "weight": round(float(w["calibration_quality"]), 4),
            "weighted_contribution": round(comp_calibration * w["calibration_quality"], 4),
        },
        {
            "key": "abstention_performance",
            "label": "Abstention Performance",
            "formula": "selective_accuracy * (0.5 + 0.5 * coverage)",
            "raw_metrics": {
                "selective_accuracy": round(float(selective_accuracy), 4),
                "coverage": round(float(coverage), 4),
            },
            "score": round(comp_abstention, 4),
            "weight": round(float(w["abstention_performance"]), 4),
            "weighted_contribution": round(comp_abstention * w["abstention_performance"], 4),
        },
    ]

    composite = sum(c["weighted_contribution"] for c in components)
    return {
        "composite_score": round(float(composite), 4),
        "ranking_disclaimer": (
            "Weights are explicit research defaults for side-by-side comparison only. "
            "No arbitrary letter grade, certification, or scientific ranking is assigned."
        ),
        "components": components,
        "limitations": limitations
        or [
            "Composite score depends directly on chosen weights; inspect individual component metrics.",
            "Results reflect the evaluated dataset/fixtures only and do not establish field deployment readiness.",
        ],
    }
