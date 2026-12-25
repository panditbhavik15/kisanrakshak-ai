"""Temperature scaling, entropy and abstention helpers."""

from __future__ import annotations

import math

import numpy as np

ABSTAIN_MESSAGE = (
    "Unable to provide a reliable disease prediction. Please consult an agricultural expert."
)


def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    values = np.asarray(logits, dtype=np.float64)
    if values.ndim == 1:
        values = values[None, :]
    t = max(float(temperature), 1e-6)
    scaled = values / t
    scaled = scaled - np.max(scaled, axis=1, keepdims=True)
    exp = np.exp(scaled)
    return exp / np.sum(exp, axis=1, keepdims=True)


def fit_temperature(logits: np.ndarray, y_true: list[str], classes: list[str]) -> float:
    """Fit one temperature scalar on held-out calibration logits by minimizing NLL."""
    logits = np.asarray(logits, dtype=np.float64)
    if logits.size == 0 or len(y_true) == 0:
        return 1.0
    if logits.ndim == 1:
        logits = logits[None, :]
    index = {label: i for i, label in enumerate(classes)}
    target = np.array([index[label] for label in y_true], dtype=np.int64)
    rows = np.arange(len(target))
    grid = np.geomspace(0.05, 20.0, 160)
    best_t = 1.0
    best_nll = float("inf")
    for t in grid:
        probs = softmax(logits, float(t))
        nll = -float(np.mean(np.log(np.clip(probs[rows, target], 1e-12, 1.0))))
        if nll < best_nll:
            best_nll = nll
            best_t = float(t)
    return round(best_t, 6)


def normalized_entropy(probabilities: np.ndarray) -> float:
    probs = np.asarray(probabilities, dtype=np.float64).ravel()
    probs = np.clip(probs, 1e-12, 1.0)
    entropy = -float(np.sum(probs * np.log(probs)))
    max_entropy = math.log(len(probs)) if len(probs) > 1 else 1.0
    return round(entropy / max_entropy, 6) if max_entropy > 0 else 0.0


def abstention_metrics(
    confidences: list[float], predictions: list[str], truths: list[str], threshold: float
) -> dict:
    n = len(confidences)
    if n == 0:
        return {
            "threshold": threshold,
            "abstention_rate": 0.0,
            "coverage": 0.0,
            "selective_accuracy": None,
            "accepted_samples": 0,
            "abstained_samples": 0,
        }
    accepted = [i for i, c in enumerate(confidences) if c >= threshold]
    abstained = n - len(accepted)
    selective_accuracy = None
    if accepted:
        selective_accuracy = round(
            sum(1 for i in accepted if predictions[i] == truths[i]) / len(accepted), 6
        )
    return {
        "threshold": round(threshold, 6),
        "abstention_rate": round(abstained / n, 6),
        "coverage": round(len(accepted) / n, 6),
        "selective_accuracy": selective_accuracy,
        "accepted_samples": len(accepted),
        "abstained_samples": abstained,
    }
