"""Calibration analysis reusing uncertainty.calibration primitives.

Adds Brier score, MCE, reliability-diagram binning, selective
confidence-vs-accuracy curves, and cross-model / cross-dataset comparison.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from uncertainty.calibration import (
    TemperatureScaler,
    expected_calibration_error,
)


def brier_score(confidences: Sequence[float], labels: Sequence[bool]) -> float:
    """Binary Brier score for top-1 confidence vs correctness."""
    if not confidences:
        return 0.0
    if len(confidences) != len(labels):
        raise ValueError("confidences and labels must have equal length")
    total = sum((float(c) - (1.0 if y else 0.0)) ** 2 for c, y in zip(confidences, labels))
    return float(total / len(confidences))


def multiclass_brier_score(prob_matrix: Sequence[Sequence[float]], true_indices: Sequence[int]) -> float:
    """Multiclass Brier score across full probability vectors."""
    if not prob_matrix:
        return 0.0
    if len(prob_matrix) != len(true_indices):
        raise ValueError("prob_matrix and true_indices must have equal length")
    total = 0.0
    for probs, y_idx in zip(prob_matrix, true_indices):
        for k, p in enumerate(probs):
            target = 1.0 if k == y_idx else 0.0
            total += (float(p) - target) ** 2
    return float(total / len(prob_matrix))


def reliability_diagram_bins(
    confidences: Sequence[float], labels: Sequence[bool], n_bins: int = 10
) -> List[Dict[str, Any]]:
    """Compute equal-width reliability diagram bins."""
    n = len(confidences)
    bins: List[List[tuple[float, bool]]] = [[] for _ in range(n_bins)]
    for c, y in zip(confidences, labels):
        c_clamped = min(max(float(c), 0.0), 1.0)
        idx = min(int(c_clamped * n_bins), n_bins - 1)
        bins[idx].append((c_clamped, bool(y)))

    out: List[Dict[str, Any]] = []
    for i, b in enumerate(bins):
        low = i / n_bins
        high = (i + 1) / n_bins
        if b:
            avg_conf = sum(x[0] for x in b) / len(b)
            avg_acc = sum(1 for x in b if x[1]) / len(b)
            gap = avg_conf - avg_acc
        else:
            avg_conf = (low + high) / 2.0
            avg_acc = 0.0
            gap = 0.0
        out.append(
            {
                "bin": f"{low:.1f}-{high:.1f}",
                "low": round(low, 2),
                "high": round(high, 2),
                "count": len(b),
                "weight": round(len(b) / n, 4) if n else 0.0,
                "avg_confidence": round(avg_conf, 4),
                "avg_accuracy": round(avg_acc, 4),
                "gap": round(gap, 4),
            }
        )
    return out


def confidence_accuracy_curve(
    confidences: Sequence[float],
    labels: Sequence[bool],
    thresholds: Optional[Sequence[float]] = None,
) -> List[Dict[str, Any]]:
    """Selective accuracy and coverage at confidence thresholds."""
    thrs = list(thresholds) if thresholds is not None else [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    n = len(confidences)
    rows: List[Dict[str, Any]] = []
    for t in thrs:
        kept = [(float(c), bool(y)) for c, y in zip(confidences, labels) if float(c) >= t]
        cov = (len(kept) / n) if n else 0.0
        acc = (sum(1 for _, y in kept if y) / len(kept)) if kept else 0.0
        risk = 1.0 - acc if kept else 0.0
        rows.append(
            {
                "threshold": round(float(t), 2),
                "coverage": round(cov, 4),
                "selective_accuracy": round(acc, 4),
                "selective_risk": round(risk, 4),
                "accepted_count": len(kept),
                "abstained_count": n - len(kept),
            }
        )
    return rows


def analyze_calibration(
    confidences: Sequence[float],
    labels: Sequence[bool],
    n_bins: int = 10,
    thresholds: Optional[Sequence[float]] = None,
    fit_temperature: bool = True,
) -> Dict[str, Any]:
    """Full calibration report reusing uncertainty.calibration.expected_calibration_error."""
    confs = [min(max(float(c), 0.0), 1.0) for c in confidences]
    lbls = [bool(y) for y in labels]
    n = len(confs)
    ece = expected_calibration_error(confs, lbls, n_bins=n_bins)
    brier = brier_score(confs, lbls)
    bins = reliability_diagram_bins(confs, lbls, n_bins=n_bins)
    mce = max((abs(b["gap"]) for b in bins if b["count"] > 0), default=0.0)
    mean_conf = (sum(confs) / n) if n else 0.0
    accuracy = (sum(1 for y in lbls if y) / n) if n else 0.0

    result: Dict[str, Any] = {
        "n": n,
        "ece": round(ece, 4),
        "mce": round(mce, 4),
        "brier_score": round(brier, 4),
        "mean_confidence": round(mean_conf, 4),
        "accuracy": round(accuracy, 4),
        "overconfidence_gap": round(mean_conf - accuracy, 4),
        "reliability_bins": bins,
        "confidence_accuracy_curve": confidence_accuracy_curve(confs, lbls, thresholds),
    }

    if fit_temperature and n >= 10:
        scaler = TemperatureScaler()
        scaler.fit(confs, lbls)
        scaled = [scaler.transform(c) for c in confs]
        result["temperature_scaling"] = {
            "temperature": round(scaler.T, 3),
            "ece_after": round(expected_calibration_error(scaled, lbls, n_bins=n_bins), 4),
            "brier_after": round(brier_score(scaled, lbls), 4),
        }
    return result


def compare_calibrations(
    named_runs: Dict[str, Dict[str, Sequence[Any]]], n_bins: int = 10
) -> List[Dict[str, Any]]:
    """Compare calibration metrics across models or datasets.

    Each entry maps run_name -> {"confidences": [...], "labels": [...]}.
    """
    rows: List[Dict[str, Any]] = []
    for name, payload in named_runs.items():
        report = analyze_calibration(
            payload["confidences"], payload["labels"], n_bins=n_bins, fit_temperature=True
        )
        rows.append(
            {
                "name": name,
                "n": report["n"],
                "accuracy": report["accuracy"],
                "mean_confidence": report["mean_confidence"],
                "ece": report["ece"],
                "mce": report["mce"],
                "brier_score": report["brier_score"],
                "overconfidence_gap": report["overconfidence_gap"],
                "ece_after_ts": (
                    report["temperature_scaling"]["ece_after"]
                    if "temperature_scaling" in report
                    else None
                ),
            }
        )
    return rows
