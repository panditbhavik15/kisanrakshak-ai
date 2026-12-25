"""Statistical validation: bootstrap CIs, per-class counts, paired tests.

All procedures are deterministic when given a seed and explicitly report
whether statistical test assumptions are satisfied.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Callable, Dict, List, Sequence, Tuple

import numpy as np
from scipy.stats import binomtest, chi2


def bootstrap_ci(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    metric_fn: Callable[[Sequence[Any], Sequence[Any]], float],
    n_resamples: int = 500,
    confidence_level: float = 0.95,
    seed: int = 42,
) -> Dict[str, float]:
    """Deterministic non-parametric percentile bootstrap confidence interval."""
    n = len(y_true)
    if n == 0 or len(y_true) != len(y_pred):
        return {
            "estimate": 0.0,
            "ci_low": 0.0,
            "ci_high": 0.0,
            "std_error": 0.0,
            "n": n,
            "n_resamples": 0,
            "confidence_level": confidence_level,
        }
    estimate = float(metric_fn(y_true, y_pred))
    rng = np.random.default_rng(seed)
    yt = np.asarray(y_true)
    yp = np.asarray(y_pred)
    samples = np.empty(n_resamples, dtype=np.float64)
    for i in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        samples[i] = float(metric_fn(yt[idx].tolist(), yp[idx].tolist()))
    alpha = (1.0 - confidence_level) / 2.0
    low = float(np.quantile(samples, alpha))
    high = float(np.quantile(samples, 1.0 - alpha))
    se = float(np.std(samples, ddof=1)) if n_resamples > 1 else 0.0
    return {
        "estimate": round(estimate, 4),
        "ci_low": round(low, 4),
        "ci_high": round(high, 4),
        "std_error": round(se, 4),
        "n": n,
        "n_resamples": int(n_resamples),
        "confidence_level": float(confidence_level),
    }


def accuracy_metric(y_true: Sequence[Any], y_pred: Sequence[Any]) -> float:
    if not y_true:
        return 0.0
    return sum(1 for a, b in zip(y_true, y_pred) if a == b) / len(y_true)


def macro_f1_metric(y_true: Sequence[str], y_pred: Sequence[str]) -> float:
    if not y_true:
        return 0.0
    classes = sorted(set(y_true) | set(y_pred))
    f1s: List[float] = []
    for c in classes:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
        denom = 2 * tp + fp + fn
        f1s.append((2 * tp / denom) if denom > 0 else 0.0)
    return sum(f1s) / len(f1s) if f1s else 0.0


def per_class_counts(
    y_true: Sequence[str], min_count_warning: int = 10
) -> List[Dict[str, Any]]:
    counts = Counter(y_true)
    return [
        {
            "class_name": cls,
            "count": int(cnt),
            "low_sample_warning": cnt < min_count_warning,
        }
        for cls, cnt in sorted(counts.items())
    ]


def paired_mcnemar_test(
    y_true: Sequence[Any],
    preds_a: Sequence[Any],
    preds_b: Sequence[Any],
    exact_threshold: int = 25,
) -> Dict[str, Any]:
    """Paired McNemar test comparing two classifiers on identical samples.

    Uses exact binomial test when discordant pairs (b + c) < exact_threshold,
    otherwise Edwards continuity-corrected chi-square. Explicitly reports
    assumptions_satisfied so callers avoid over-interpreting tiny samples.
    """
    if not (len(y_true) == len(preds_a) == len(preds_b)):
        raise ValueError("y_true, preds_a, preds_b must have equal length")
    both_correct = 0
    a_only = 0
    b_only = 0
    both_wrong = 0
    for y, pa, pb in zip(y_true, preds_a, preds_b):
        ca = pa == y
        cb = pb == y
        if ca and cb:
            both_correct += 1
        elif ca and not cb:
            a_only += 1
        elif not ca and cb:
            b_only += 1
        else:
            both_wrong += 1

    discordant = a_only + b_only
    if discordant == 0:
        return {
            "test_used": "none",
            "assumptions_satisfied": False,
            "a_only_correct": a_only,
            "b_only_correct": b_only,
            "both_correct": both_correct,
            "both_wrong": both_wrong,
            "discordant_pairs": 0,
            "statistic": 0.0,
            "p_value": 1.0,
            "note": "No discordant pairs; significance test is not informative.",
        }

    if discordant < exact_threshold:
        res = binomtest(k=min(a_only, b_only), n=discordant, p=0.5, alternative="two-sided")
        return {
            "test_used": "mcnemar_exact_binomial",
            "assumptions_satisfied": True,
            "a_only_correct": a_only,
            "b_only_correct": b_only,
            "both_correct": both_correct,
            "both_wrong": both_wrong,
            "discordant_pairs": discordant,
            "statistic": float(min(a_only, b_only)),
            "p_value": round(float(res.pvalue), 6),
            "note": f"Used exact binomial test because discordant pairs ({discordant}) < {exact_threshold}.",
        }

    stat = ((abs(a_only - b_only) - 1.0) ** 2) / discordant
    pval = float(1.0 - chi2.cdf(stat, df=1))
    return {
        "test_used": "mcnemar_chi2_continuity_corrected",
        "assumptions_satisfied": True,
        "a_only_correct": a_only,
        "b_only_correct": b_only,
        "both_correct": both_correct,
        "both_wrong": both_wrong,
        "discordant_pairs": discordant,
        "statistic": round(float(stat), 4),
        "p_value": round(pval, 6),
        "note": "Used continuity-corrected McNemar chi-square (discordant >= threshold).",
    }


def paired_bootstrap_diff(
    y_true: Sequence[Any],
    preds_a: Sequence[Any],
    preds_b: Sequence[Any],
    metric_fn: Callable[[Sequence[Any], Sequence[Any]], float] = accuracy_metric,
    n_resamples: int = 500,
    confidence_level: float = 0.95,
    seed: int = 42,
) -> Dict[str, float]:
    """Paired bootstrap CI for metric(A) - metric(B)."""
    n = len(y_true)
    if n == 0 or not (n == len(preds_a) == len(preds_b)):
        return {"diff": 0.0, "ci_low": 0.0, "ci_high": 0.0, "n": n}
    obs_diff = float(metric_fn(y_true, preds_a)) - float(metric_fn(y_true, preds_b))
    rng = np.random.default_rng(seed)
    yt = np.asarray(y_true)
    pa = np.asarray(preds_a)
    pb = np.asarray(preds_b)
    diffs = np.empty(n_resamples, dtype=np.float64)
    for i in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        diffs[i] = float(metric_fn(yt[idx].tolist(), pa[idx].tolist())) - float(
            metric_fn(yt[idx].tolist(), pb[idx].tolist())
        )
    alpha = (1.0 - confidence_level) / 2.0
    return {
        "diff": round(obs_diff, 4),
        "ci_low": round(float(np.quantile(diffs, alpha)), 4),
        "ci_high": round(float(np.quantile(diffs, 1.0 - alpha)), 4),
        "n": n,
        "n_resamples": int(n_resamples),
    }
