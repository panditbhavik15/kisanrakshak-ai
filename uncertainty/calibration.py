"""Calibration utilities.

Calibration fitted on synthetic/simulated labels only. No field calibration performed.
"""

import math
from typing import List


class TemperatureScaler:
    """Single-scalar temperature scaling.

    Calibration fitted on synthetic/simulated labels only. No field calibration performed.
    """

    def __init__(self):
        self.T = 1.0

    @staticmethod
    def _logit(p: float) -> float:
        p = min(max(p, 1e-12), 1 - 1e-12)
        return math.log(p / (1 - p))

    @staticmethod
    def _sigmoid(x: float) -> float:
        if x >= 0:
            z = math.exp(-x)
            return 1.0 / (1.0 + z)
        z = math.exp(x)
        return z / (1.0 + z)

    def fit(self, raw_confidences: List[float], labels: List[bool]) -> None:
        # Grid search over T minimizing binary cross-entropy (NLL).
        best_T = 1.0
        best_loss = float("inf")
        # coarse grid
        t = 0.05
        while t <= 10.0:
            loss = 0.0
            for p, y in zip(raw_confidences, labels):
                cal = self._sigmoid(self._logit(p) / t)
                yf = 1.0 if y else 0.0
                cal = min(max(cal, 1e-12), 1 - 1e-12)
                loss -= yf * math.log(cal) + (1 - yf) * math.log(1 - cal)
            if loss < best_loss:
                best_loss = loss
                best_T = t
            t += 0.01
        self.T = best_T if best_T > 0 else 1.0

    def transform(self, raw_confidence: float) -> float:
        out = self._sigmoid(self._logit(raw_confidence) / self.T)
        return float(min(max(out, 0.0), 1.0))


class ConformalGate:
    """Simple conformal gate (illustrative).

    Calibration fitted on synthetic/simulated labels only. No field calibration performed.
    """

    def __init__(self):
        self._threshold = 0.5

    def fit(self, scores, labels, alpha: float = 0.1) -> None:
        # Threshold = quantile of scores (illustrative).
        s = sorted(float(x) for x in scores)
        if not s:
            self._threshold = 0.5
            return
        idx = int(math.ceil((len(s) + 1) * (1 - alpha))) - 1
        idx = min(max(idx, 0), len(s) - 1)
        self._threshold = s[idx]

    def threshold(self) -> float:
        return float(self._threshold)

    def accept(self, score: float) -> bool:
        return float(score) >= self._threshold


def expected_calibration_error(confidences, labels, n_bins: int = 10) -> float:
    """ECE (illustrative, synthetic labels)."""
    if not confidences:
        return 0.0
    bins = [[] for _ in range(n_bins)]
    for c, y in zip(confidences, labels):
        idx = min(int(c * n_bins), n_bins - 1)
        bins[idx].append((c, bool(y)))
    ece = 0.0
    n = len(confidences)
    for b in bins:
        if not b:
            continue
        avg_conf = sum(x[0] for x in b) / len(b)
        avg_acc = sum(1 for x in b if x[1]) / len(b)
        ece += (len(b) / n) * abs(avg_conf - avg_acc)
    return float(ece)
