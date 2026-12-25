"""Failure analysis: error grouping, confusion patterns, gallery manifests,
and explicit separation between observed failures and hypothesized causes.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Sequence


def _hypothesize_cause(record: Dict[str, Any]) -> Dict[str, Any]:
    """Generate explicitly marked unverified hypotheses from observed tags.

    Never states a hypothesis as a verified ground-truth cause.
    """
    hints: List[str] = []
    corr = record.get("corruption", "clean")
    conf = float(record.get("confidence", 0.0))
    domain = record.get("domain", "unknown")

    if corr and corr != "clean":
        hints.append(f"Possible sensitivity to image perturbation '{corr}' (requires visual check).")
    if domain not in ("clean", "lab_source", "source"):
        hints.append(f"Possible domain-shift effect on '{domain}' relative to training distribution.")
    if conf >= 0.75:
        hints.append("High-confidence misclassification: possible overlapping visual cues or miscalibration.")
    else:
        hints.append("Low-confidence error: ambiguous visual features or borderline class boundary.")

    return {
        "status": "HYPOTHESIZED_UNVERIFIED",
        "possible_causes": hints,
    }


def analyze_failures(
    records: Sequence[Dict[str, Any]],
    high_conf_threshold: float = 0.75,
    max_gallery_items: int = 24,
) -> Dict[str, Any]:
    """Analyze real prediction records and separate observed facts from hypotheses.

    Each record requires: image_id, true_label, pred_label, confidence.
    Optional: domain, corruption, abstained, image_path.
    """
    total = len(records)
    failures: List[Dict[str, Any]] = []
    classes = sorted(
        set(r["true_label"] for r in records) | set(r["pred_label"] for r in records)
    )
    matrix: Dict[str, Dict[str, int]] = {
        t: {p: 0 for p in classes} for t in classes
    }
    by_class: Dict[str, int] = defaultdict(int)
    totals_by_class: Dict[str, int] = defaultdict(int)
    pair_counts: Counter[tuple[str, str]] = Counter()
    pair_confs: Dict[tuple[str, str], List[float]] = defaultdict(list)

    for r in records:
        t = str(r["true_label"])
        p = str(r["pred_label"])
        c = float(r["confidence"])
        matrix[t][p] += 1
        totals_by_class[t] += 1
        if t != p:
            by_class[t] += 1
            pair_counts[(t, p)] += 1
            pair_confs[(t, p)].append(c)
            failures.append(
                {
                    "image_id": r.get("image_id", ""),
                    "domain": r.get("domain", "unknown"),
                    "corruption": r.get("corruption", "clean"),
                    "true_label": t,
                    "pred_label": p,
                    "confidence": round(c, 4),
                    "high_confidence_error": c >= high_conf_threshold,
                    "abstained": bool(r.get("abstained", False)),
                    "image_path": r.get("image_path", ""),
                    "observed": {
                        "fact": f"Predicted '{p}' (conf={c:.3f}) for true label '{t}' in domain '{r.get('domain', 'unknown')}' ({r.get('corruption', 'clean')}).",
                        "is_high_confidence_error": c >= high_conf_threshold,
                    },
                    "hypothesized_cause": _hypothesize_cause(r),
                }
            )

    errors_by_class = [
        {
            "class_name": cls,
            "total": totals_by_class[cls],
            "errors": by_class[cls],
            "error_rate": round(by_class[cls] / totals_by_class[cls], 4)
            if totals_by_class[cls]
            else 0.0,
        }
        for cls in sorted(totals_by_class)
    ]

    top_confusions = [
        {
            "true_label": t,
            "pred_label": p,
            "count": int(cnt),
            "mean_confidence": round(sum(pair_confs[(t, p)]) / len(pair_confs[(t, p)]), 4),
        }
        for (t, p), cnt in pair_counts.most_common(12)
    ]

    # Prioritize high-confidence errors in the gallery
    gallery = sorted(
        failures,
        key=lambda x: (not x["high_confidence_error"], -x["confidence"]),
    )[:max_gallery_items]

    high_conf_errors = sum(1 for f in failures if f["high_confidence_error"])

    return {
        "total_records": total,
        "total_failures": len(failures),
        "error_rate": round(len(failures) / total, 4) if total else 0.0,
        "high_confidence_errors": high_conf_errors,
        "high_confidence_threshold": high_conf_threshold,
        "classes": classes,
        "confusion_matrix": matrix,
        "errors_by_class": errors_by_class,
        "top_confusion_pairs": top_confusions,
        "gallery": gallery,
        "failures": failures,
        "methodology_note": (
            "Observed failure records reflect actual model predictions and metadata. "
            "Hypothesized causes are automated heuristics marked HYPOTHESIZED_UNVERIFIED "
            "and require human/agronomic inspection before drawing causal conclusions."
        ),
    }


def export_failures_csv(failures: Sequence[Dict[str, Any]], out_path: str | Path) -> Path:
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "image_id",
        "domain",
        "corruption",
        "true_label",
        "pred_label",
        "confidence",
        "high_confidence_error",
        "abstained",
        "image_path",
        "observed_fact",
        "hypothesized_status",
        "hypothesized_causes",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in failures:
            hyp = item.get("hypothesized_cause", {})
            writer.writerow(
                {
                    "image_id": item.get("image_id", ""),
                    "domain": item.get("domain", ""),
                    "corruption": item.get("corruption", ""),
                    "true_label": item.get("true_label", ""),
                    "pred_label": item.get("pred_label", ""),
                    "confidence": item.get("confidence", 0.0),
                    "high_confidence_error": item.get("high_confidence_error", False),
                    "abstained": item.get("abstained", False),
                    "image_path": item.get("image_path", ""),
                    "observed_fact": item.get("observed", {}).get("fact", ""),
                    "hypothesized_status": hyp.get("status", "HYPOTHESIZED_UNVERIFIED"),
                    "hypothesized_causes": " | ".join(hyp.get("possible_causes", [])),
                }
            )
    return path


def export_gallery_json(gallery: Sequence[Dict[str, Any]], out_path: str | Path) -> Path:
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(list(gallery), f, indent=2)
    return path
