"""Image robustness corruptions and degradation evaluation (offline, PIL + NumPy).

Operates on real RGB PIL images or numpy uint8 arrays without paid APIs or
network downloads.
"""

from __future__ import annotations

import io
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


def ensure_pil_rgb(image: Image.Image | np.ndarray) -> Image.Image:
    """Convert a PIL image or uint8 RGB numpy array to RGB PIL Image."""
    if isinstance(image, Image.Image):
        return image.convert("RGB")
    arr = np.asarray(image)
    if arr.dtype != np.uint8:
        arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def apply_brightness(image: Image.Image, factor: float = 1.4) -> Image.Image:
    return ImageEnhance.Brightness(ensure_pil_rgb(image)).enhance(float(factor))


def apply_contrast(image: Image.Image, factor: float = 0.5) -> Image.Image:
    return ImageEnhance.Contrast(ensure_pil_rgb(image)).enhance(float(factor))


def apply_gaussian_blur(image: Image.Image, radius: float = 2.0) -> Image.Image:
    return ensure_pil_rgb(image).filter(ImageFilter.GaussianBlur(radius=float(radius)))


def apply_gaussian_noise(
    image: Image.Image, sigma: float = 15.0, seed: int = 42
) -> Image.Image:
    arr = np.asarray(ensure_pil_rgb(image), dtype=np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.normal(loc=0.0, scale=float(sigma), size=arr.shape)
    noisy = np.clip(arr + noise, 0.0, 255.0).astype(np.uint8)
    return Image.fromarray(noisy)


def apply_jpeg_compression(image: Image.Image, quality: int = 25) -> Image.Image:
    buf = io.BytesIO()
    q = int(max(1, min(95, quality)))
    ensure_pil_rgb(image).save(buf, format="JPEG", quality=q)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def apply_rotation(image: Image.Image, angle: float = 15.0) -> Image.Image:
    img = ensure_pil_rgb(image)
    return img.rotate(float(angle), resample=Image.BILINEAR, expand=False, fillcolor=(128, 128, 128))


def apply_center_crop(image: Image.Image, ratio: float = 0.75) -> Image.Image:
    img = ensure_pil_rgb(image)
    w, h = img.size
    r = max(0.2, min(1.0, float(ratio)))
    cw, ch = max(1, int(w * r)), max(1, int(h * r))
    left = (w - cw) // 2
    top = (h - ch) // 2
    cropped = img.crop((left, top, left + cw, top + ch))
    return cropped.resize((w, h), resample=Image.BILINEAR)


def apply_background_variation(
    image: Image.Image, strength: float = 0.5, seed: int = 42
) -> Image.Image:
    """Simulate field background shift by blending outer border region with
    a randomized soil/foliage tint while keeping the central leaf region clearer.
    """
    arr = np.asarray(ensure_pil_rgb(image), dtype=np.float32)
    h, w, _ = arr.shape
    yy, xx = np.ogrid[:h, :w]
    cy, cx = h / 2.0, w / 2.0
    dist = np.sqrt(((yy - cy) / max(cy, 1.0)) ** 2 + ((xx - cx) / max(cx, 1.0)) ** 2)
    # Mask approaches 1.0 near borders, 0.0 at center.
    border_mask = np.clip((dist - 0.35) / 0.65, 0.0, 1.0)[..., None]
    rng = np.random.default_rng(seed)
    # Soil/sky/shadow tint palette
    tint = np.array(
        [
            rng.uniform(70, 175),
            rng.uniform(65, 165),
            rng.uniform(45, 145),
        ],
        dtype=np.float32,
    ).reshape(1, 1, 3)
    s = max(0.0, min(1.0, float(strength)))
    out = arr * (1.0 - border_mask * s) + tint * (border_mask * s)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


CORRUPTION_REGISTRY: Dict[str, Callable[..., Image.Image]] = {
    "brightness": apply_brightness,
    "contrast": apply_contrast,
    "gaussian_blur": apply_gaussian_blur,
    "gaussian_noise": apply_gaussian_noise,
    "jpeg_compression": apply_jpeg_compression,
    "rotation": apply_rotation,
    "center_crop": apply_center_crop,
    "background_variation": apply_background_variation,
}


def default_corruption_specs() -> List[Dict[str, Any]]:
    """Default deterministic suite covering all required image variations."""
    return [
        {"name": "brightness_low", "fn": "brightness", "params": {"factor": 0.5}},
        {"name": "brightness_high", "fn": "brightness", "params": {"factor": 1.5}},
        {"name": "contrast_low", "fn": "contrast", "params": {"factor": 0.5}},
        {"name": "contrast_high", "fn": "contrast", "params": {"factor": 1.5}},
        {"name": "blur_mild", "fn": "gaussian_blur", "params": {"radius": 1.5}},
        {"name": "blur_strong", "fn": "gaussian_blur", "params": {"radius": 3.0}},
        {"name": "noise_mild", "fn": "gaussian_noise", "params": {"sigma": 12.0}},
        {"name": "noise_strong", "fn": "gaussian_noise", "params": {"sigma": 28.0}},
        {"name": "jpeg_q40", "fn": "jpeg_compression", "params": {"quality": 40}},
        {"name": "jpeg_q15", "fn": "jpeg_compression", "params": {"quality": 15}},
        {"name": "rotate_pos15", "fn": "rotation", "params": {"angle": 15.0}},
        {"name": "rotate_neg15", "fn": "rotation", "params": {"angle": -15.0}},
        {"name": "crop_80", "fn": "center_crop", "params": {"ratio": 0.8}},
        {"name": "crop_65", "fn": "center_crop", "params": {"ratio": 0.65}},
        {"name": "bg_shift_mild", "fn": "background_variation", "params": {"strength": 0.4}},
        {"name": "bg_shift_strong", "fn": "background_variation", "params": {"strength": 0.75}},
    ]


def apply_corruption(
    image: Image.Image | np.ndarray, fn_name: str, params: Optional[Dict[str, Any]] = None, seed: int = 42
) -> Image.Image:
    if fn_name not in CORRUPTION_REGISTRY:
        raise ValueError(f"Unknown corruption '{fn_name}'. Available: {sorted(CORRUPTION_REGISTRY)}")
    fn = CORRUPTION_REGISTRY[fn_name]
    kwargs = dict(params or {})
    if fn_name in ("gaussian_noise", "background_variation") and "seed" not in kwargs:
        kwargs["seed"] = seed
    return fn(ensure_pil_rgb(image), **kwargs)


def compute_classification_metrics(
    y_true: Sequence[str], y_pred: Sequence[str], confidences: Sequence[float]
) -> Dict[str, float]:
    n = len(y_true)
    if n == 0:
        return {"accuracy": 0.0, "macro_f1": 0.0, "mean_confidence": 0.0, "n": 0}
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    classes = sorted(set(y_true) | set(y_pred))
    f1s: List[float] = []
    for c in classes:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
        denom = 2 * tp + fp + fn
        f1s.append((2 * tp / denom) if denom > 0 else 0.0)
    return {
        "accuracy": float(correct / n),
        "macro_f1": float(sum(f1s) / len(f1s)) if f1s else 0.0,
        "mean_confidence": float(sum(confidences) / n) if confidences else 0.0,
        "n": n,
    }


def evaluate_corruption_suite(
    images: Sequence[Image.Image | np.ndarray],
    labels: Sequence[str],
    predict_batch_fn: Callable[[Sequence[Image.Image]], Tuple[List[str], List[float]]],
    specs: Optional[Sequence[Dict[str, Any]]] = None,
    seed: int = 42,
) -> Dict[str, Any]:
    """Evaluate a predictor on clean images and every corruption in specs.

    Returns clean metrics, per-corruption metrics, absolute/relative degradation,
    and mean corruption retention ratio.
    """
    if len(images) != len(labels):
        raise ValueError("images and labels must have equal length")
    clean_imgs = [ensure_pil_rgb(im) for im in images]
    clean_preds, clean_confs = predict_batch_fn(clean_imgs)
    clean_metrics = compute_classification_metrics(labels, clean_preds, clean_confs)

    corruption_specs = list(specs) if specs is not None else default_corruption_specs()
    results: List[Dict[str, Any]] = []
    for idx, spec in enumerate(corruption_specs):
        corrupted = [
            apply_corruption(im, spec["fn"], spec.get("params"), seed=seed + idx * 1000 + i)
            for i, im in enumerate(clean_imgs)
        ]
        preds, confs = predict_batch_fn(corrupted)
        m = compute_classification_metrics(labels, preds, confs)
        acc_drop = clean_metrics["accuracy"] - m["accuracy"]
        f1_drop = clean_metrics["macro_f1"] - m["macro_f1"]
        rel_retention = (m["accuracy"] / clean_metrics["accuracy"]) if clean_metrics["accuracy"] > 0 else 0.0
        results.append(
            {
                "name": spec["name"],
                "family": spec["fn"],
                "params": spec.get("params", {}),
                "accuracy": round(m["accuracy"], 4),
                "macro_f1": round(m["macro_f1"], 4),
                "mean_confidence": round(m["mean_confidence"], 4),
                "accuracy_drop": round(acc_drop, 4),
                "macro_f1_drop": round(f1_drop, 4),
                "relative_retention": round(rel_retention, 4),
                "n": m["n"],
            }
        )

    mean_corrupted_acc = (
        sum(r["accuracy"] for r in results) / len(results) if results else clean_metrics["accuracy"]
    )
    mean_retention = (
        sum(r["relative_retention"] for r in results) / len(results) if results else 1.0
    )

    return {
        "clean": {k: round(v, 4) if isinstance(v, float) else v for k, v in clean_metrics.items()},
        "corruptions": results,
        "summary": {
            "num_corruptions": len(results),
            "mean_corrupted_accuracy": round(mean_corrupted_acc, 4),
            "mean_accuracy_drop": round(clean_metrics["accuracy"] - mean_corrupted_acc, 4),
            "mean_relative_retention": round(mean_retention, 4),
            "worst_corruption": min(results, key=lambda r: r["accuracy"])["name"] if results else None,
        },
        "clean_predictions": {
            "preds": clean_preds,
            "confs": [float(c) for c in clean_confs],
        },
    }
