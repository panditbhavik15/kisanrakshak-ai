"""Domain shift analysis: image distribution descriptors, shift distances,
domain-wise performance tables, and generalization gap reporting.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image
from scipy.stats import wasserstein_distance

from .calibration import analyze_calibration
from .corruptions import compute_classification_metrics, ensure_pil_rgb


def extract_image_stats(image: Image.Image | np.ndarray) -> Dict[str, float]:
    """Compute interpretable visual distribution features for a single RGB image."""
    arr = np.asarray(ensure_pil_rgb(image), dtype=np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    max_c = np.maximum(np.maximum(r, g), b)
    min_c = np.minimum(np.minimum(r, g), b)
    sat = np.where(max_c > 1e-6, (max_c - min_c) / np.maximum(max_c, 1e-6), 0.0)
    # Lightweight sharpness proxy via gradient magnitude
    gx = np.abs(np.diff(lum, axis=1))
    gy = np.abs(np.diff(lum, axis=0))
    sharpness = 0.5 * (float(gx.mean()) + float(gy.mean()))
    return {
        "r_mean": float(r.mean()),
        "g_mean": float(g.mean()),
        "b_mean": float(b.mean()),
        "r_std": float(r.std()),
        "g_std": float(g.std()),
        "b_std": float(b.std()),
        "luminance_mean": float(lum.mean()),
        "luminance_std": float(lum.std()),
        "saturation_mean": float(sat.mean()),
        "sharpness": sharpness,
    }


def summarize_domain_distribution(images: Sequence[Image.Image | np.ndarray]) -> Dict[str, Any]:
    """Aggregate image descriptor distributions across a domain."""
    if not images:
        return {"n_images": 0, "features": {}}
    per_img = [extract_image_stats(im) for im in images]
    keys = list(per_img[0].keys())
    summary: Dict[str, Dict[str, float]] = {}
    raw: Dict[str, List[float]] = {}
    for k in keys:
        vals = np.array([row[k] for row in per_img], dtype=np.float64)
        summary[k] = {
            "mean": round(float(vals.mean()), 4),
            "std": round(float(vals.std()), 4),
            "min": round(float(vals.min()), 4),
            "max": round(float(vals.max()), 4),
        }
        raw[k] = vals.tolist()
    return {"n_images": len(images), "features": summary, "raw_vectors": raw}


def population_stability_index(source: Sequence[float], target: Sequence[float], bins: int = 8) -> float:
    """PSI measuring covariate distribution shift between source and target."""
    if not source or not target:
        return 0.0
    src = np.asarray(source, dtype=np.float64)
    tgt = np.asarray(target, dtype=np.float64)
    low = min(float(src.min()), float(tgt.min()))
    high = max(float(src.max()), float(tgt.max()))
    if high - low < 1e-12:
        return 0.0
    edges = np.linspace(low, high, bins + 1)
    s_hist, _ = np.histogram(src, bins=edges)
    t_hist, _ = np.histogram(tgt, bins=edges)
    eps = 1e-6
    s_pct = np.clip(s_hist / max(len(src), 1), eps, 1.0)
    t_pct = np.clip(t_hist / max(len(tgt), 1), eps, 1.0)
    psi = float(np.sum((t_pct - s_pct) * np.log(t_pct / s_pct)))
    return round(psi, 4)


def class_cosine_similarity(y_source: Sequence[str], y_target: Sequence[str]) -> float:
    """Cosine similarity between source and target class frequency vectors."""
    if not y_source or not y_target:
        return 0.0
    cs = Counter(y_source)
    ct = Counter(y_target)
    classes = sorted(set(cs) | set(ct))
    vs = np.array([cs[c] for c in classes], dtype=np.float64)
    vt = np.array([ct[c] for c in classes], dtype=np.float64)
    denom = float(np.linalg.norm(vs) * np.linalg.norm(vt))
    return round(float(np.dot(vs, vt) / denom), 4) if denom > 0 else 0.0


def evaluate_domain_shift(
    domains: Dict[str, Dict[str, Any]],
    predict_batch_fn: Callable[[Sequence[Image.Image]], Tuple[List[str], List[float]]],
    source_domain: Optional[str] = None,
    abstention_threshold: float = 0.65,
    n_bins: int = 10,
    limitations: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Compare model performance and image distributions across datasets/domains.

    domains maps domain_name -> {"images": [...], "labels": [...], "description": "..."}.
    """
    if not domains:
        return {"source_domain": None, "domains": [], "shifts": [], "limitations": limitations or []}

    src_name = source_domain if source_domain in domains else next(iter(domains))
    domain_rows: List[Dict[str, Any]] = []
    dist_cache: Dict[str, Dict[str, Any]] = {}
    label_cache: Dict[str, List[str]] = {}
    pred_cache: Dict[str, Dict[str, Any]] = {}

    for name, payload in domains.items():
        imgs = [ensure_pil_rgb(im) for im in payload["images"]]
        labels = list(payload["labels"])
        preds, confs = predict_batch_fn(imgs)
        cls_metrics = compute_classification_metrics(labels, preds, confs)
        correctness = [p == t for p, t in zip(preds, labels)]
        cal = analyze_calibration(confs, correctness, n_bins=n_bins, fit_temperature=False)
        abstained = sum(1 for c in confs if c < abstention_threshold)
        abstain_rate = (abstained / len(confs)) if confs else 0.0

        dist = summarize_domain_distribution(imgs)
        dist_cache[name] = dist
        label_cache[name] = labels
        pred_cache[name] = {"preds": preds, "confs": [float(c) for c in confs]}

        domain_rows.append(
            {
                "domain": name,
                "description": payload.get("description", ""),
                "n": cls_metrics["n"],
                "accuracy": round(cls_metrics["accuracy"], 4),
                "macro_f1": round(cls_metrics["macro_f1"], 4),
                "mean_confidence": round(cls_metrics["mean_confidence"], 4),
                "ece": cal["ece"],
                "brier_score": cal["brier_score"],
                "abstention_rate": round(abstain_rate, 4),
                "luminance_mean": dist["features"].get("luminance_mean", {}).get("mean", 0.0),
                "saturation_mean": dist["features"].get("saturation_mean", {}).get("mean", 0.0),
                "sharpness": dist["features"].get("sharpness", {}).get("mean", 0.0),
            }
        )

    src_row = next(r for r in domain_rows if r["domain"] == src_name)
    src_vecs = dist_cache[src_name].get("raw_vectors", {})
    shift_rows: List[Dict[str, Any]] = []
    for row in domain_rows:
        name = row["domain"]
        if name == src_name:
            continue
        tgt_vecs = dist_cache[name].get("raw_vectors", {})
        w_dists: Dict[str, float] = {}
        psi_vals: Dict[str, float] = {}
        for feat in ("luminance_mean", "saturation_mean", "sharpness", "r_mean", "g_mean", "b_mean"):
            if feat in src_vecs and feat in tgt_vecs and src_vecs[feat] and tgt_vecs[feat]:
                w_dists[feat] = round(float(wasserstein_distance(src_vecs[feat], tgt_vecs[feat])), 4)
                psi_vals[feat] = population_stability_index(src_vecs[feat], tgt_vecs[feat])
        mean_w = sum(w_dists.values()) / len(w_dists) if w_dists else 0.0
        mean_psi = sum(psi_vals.values()) / len(psi_vals) if psi_vals else 0.0
        gap = src_row["accuracy"] - row["accuracy"]
        retention = (row["accuracy"] / src_row["accuracy"]) if src_row["accuracy"] > 0 else 0.0
        shift_rows.append(
            {
                "source": src_name,
                "target": name,
                "accuracy_gap": round(gap, 4),
                "retention_ratio": round(retention, 4),
                "mean_wasserstein": round(mean_w, 4),
                "mean_psi": round(mean_psi, 4),
                "class_cosine_similarity": class_cosine_similarity(label_cache[src_name], label_cache[name]),
                "feature_wasserstein": w_dists,
                "feature_psi": psi_vals,
            }
        )

    default_limitations = limitations or [
        "Visual shift metrics (Wasserstein, PSI) summarize low-level RGB/luminance/gradient statistics only and do not capture semantic crop pathology differences.",
        "Synthetic or proxy domains indicate pipeline sensitivity, not verified field generalization across real agro-climatic regions.",
    ]

    return {
        "source_domain": src_name,
        "domains": domain_rows,
        "shifts": shift_rows,
        "limitations": default_limitations,
        "predictions_by_domain": pred_cache,
    }
