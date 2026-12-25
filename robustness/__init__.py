"""KisanRakshak AI — Phase 2 Advanced Research Validation & Robustness Engine."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import yaml

from .calibration import (
    analyze_calibration,
    brier_score,
    compare_calibrations,
    confidence_accuracy_curve,
    multiclass_brier_score,
    reliability_diagram_bins,
)
from .corruptions import (
    CORRUPTION_REGISTRY,
    apply_corruption,
    compute_classification_metrics,
    default_corruption_specs,
    evaluate_corruption_suite,
)
from .domain_shift import (
    class_cosine_similarity,
    evaluate_domain_shift,
    extract_image_stats,
    population_stability_index,
    summarize_domain_distribution,
)
from .experiments import ExperimentManager, collect_reproducibility_metadata
from .failure_analysis import analyze_failures, export_failures_csv, export_gallery_json
from .scorecard import DEFAULT_WEIGHTS, compute_scorecard
from .stats import (
    accuracy_metric,
    bootstrap_ci,
    macro_f1_metric,
    paired_bootstrap_diff,
    paired_mcnemar_test,
    per_class_counts,
)


def load_config(path: str | Path = "robustness/config.yaml") -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        p = Path(__file__).resolve().parent / "config.yaml"
    with p.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError("Robustness config must be a YAML mapping")
    weights = cfg.get("scorecard", {}).get("weights", DEFAULT_WEIGHTS)
    if abs(sum(weights.values()) - 1.0) > 1e-6:
        raise ValueError(f"Scorecard weights must sum to 1.0, got {sum(weights.values())}")
    return cfg


__all__ = [
    "load_config",
    "CORRUPTION_REGISTRY",
    "apply_corruption",
    "default_corruption_specs",
    "compute_classification_metrics",
    "evaluate_corruption_suite",
    "extract_image_stats",
    "summarize_domain_distribution",
    "population_stability_index",
    "class_cosine_similarity",
    "evaluate_domain_shift",
    "brier_score",
    "multiclass_brier_score",
    "reliability_diagram_bins",
    "confidence_accuracy_curve",
    "analyze_calibration",
    "compare_calibrations",
    "analyze_failures",
    "export_failures_csv",
    "export_gallery_json",
    "DEFAULT_WEIGHTS",
    "compute_scorecard",
    "bootstrap_ci",
    "accuracy_metric",
    "macro_f1_metric",
    "per_class_counts",
    "paired_mcnemar_test",
    "paired_bootstrap_diff",
    "ExperimentManager",
    "collect_reproducibility_metadata",
]
