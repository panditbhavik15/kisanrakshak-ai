"""Classification and calibration metrics computed from actual labels."""

from __future__ import annotations

import math
from typing import Iterable, Sequence


def confusion_matrix(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str] | None = None
) -> tuple[list[list[int]], list[str]]:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length.")
    if labels is None:
        labels = sorted(set(y_true) | set(y_pred))
    labels = list(labels)
    index = {label: i for i, label in enumerate(labels)}
    matrix = [[0 for _ in labels] for _ in labels]
    for truth, pred in zip(y_true, y_pred):
        if truth in index and pred in index:
            matrix[index[truth]][index[pred]] += 1
    return matrix, labels


def classification_metrics(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str] | None = None
) -> dict:
    """Compute accuracy, macro precision/recall/F1 and per-class metrics.

    Macro metrics are averaged over the supplied labels (default: labels present
    in y_true). Predictions outside that label set lower accuracy and are
    reported as `predictions_outside_labels`.
    """
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length.")
    labels = list(labels) if labels is not None else sorted(set(y_true))
    n = len(y_true)
    per_class: list[dict] = []
    precision_values: list[float] = []
    recall_values: list[float] = []
    f1_values: list[float] = []

    for label in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == label and p == label)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != label and p == label)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == label and p != label)
        support = tp + fn
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        precision_values.append(precision)
        recall_values.append(recall)
        f1_values.append(f1)
        per_class.append(
            {
                "label": label,
                "support": support,
                "precision": round(precision, 6),
                "recall": round(recall, 6),
                "f1": round(f1, 6),
            }
        )

    macro_precision = sum(precision_values) / len(labels) if labels else 0.0
    macro_recall = sum(recall_values) / len(labels) if labels else 0.0
    macro_f1 = sum(f1_values) / len(labels) if labels else 0.0
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    label_set = set(labels)
    outside = sum(1 for p in y_pred if p not in label_set)
    return {
        "samples": n,
        "accuracy": round(correct / n, 6) if n else 0.0,
        "macro_precision": round(macro_precision, 6),
        "macro_recall": round(macro_recall, 6),
        "macro_f1": round(macro_f1, 6),
        "predictions_outside_labels": outside,
        "labels": labels,
        "per_class": per_class,
    }


def calibration_metrics(
    confidences: Sequence[float], correct: Sequence[bool], n_bins: int = 10
) -> dict:
    """Expected calibration error, NLL, Brier score and reliability bins."""
    if len(confidences) != len(correct):
        raise ValueError("confidences and correct must have the same length.")
    n = len(confidences)
    if n == 0:
        return {
            "samples": 0,
            "ece": 0.0,
            "nll": 0.0,
            "brier": 0.0,
            "reliability": [],
        }

    bins: list[list[tuple[float, bool]]] = [[] for _ in range(n_bins)]
    nll = 0.0
    brier = 0.0
    for confidence, is_correct in zip(confidences, correct):
        c = min(max(float(confidence), 0.0), 1.0)
        y = 1.0 if is_correct else 0.0
        bins[min(int(c * n_bins), n_bins - 1)].append((c, bool(is_correct)))
        p = min(max(c, 1e-12), 1.0 - 1e-12)
        nll -= y * math.log(p) + (1.0 - y) * math.log(1.0 - p)
        brier += (c - y) ** 2

    ece = 0.0
    reliability: list[dict] = []
    for i, bucket in enumerate(bins):
        if not bucket:
            continue
        avg_conf = sum(x[0] for x in bucket) / len(bucket)
        avg_acc = sum(1 for x in bucket if x[1]) / len(bucket)
        gap = abs(avg_conf - avg_acc)
        ece += (len(bucket) / n) * gap
        reliability.append(
            {
                "bin": i,
                "lower": round(i / n_bins, 4),
                "upper": round((i + 1) / n_bins, 4),
                "count": len(bucket),
                "mean_confidence": round(avg_conf, 6),
                "accuracy": round(avg_acc, 6),
                "gap": round(gap, 6),
            }
        )

    return {
        "samples": n,
        "ece": round(ece, 6),
        "nll": round(nll / n, 6),
        "brier": round(brier / n, 6),
        "reliability": reliability,
    }
