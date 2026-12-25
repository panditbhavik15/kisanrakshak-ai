"""CLI & offline end-to-end runner for KisanRakshak AI Phase 2 Robustness Engine.

Executes all evaluations on actual image pixels using lightweight offline
scikit-learn baselines (no paid APIs, no network downloads, no hardcoded metrics).
Supports either built-in synthetic leaf-image fixtures saved to disk or a custom
folder layout (--dataset-dir <dir>/<domain>/<class>/*.png|jpg).

Usage:
    py -m robustness.runner --out eval/outputs/robustness --export-ui src/data/robustnessReport.json
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from . import load_config
from .calibration import analyze_calibration, compare_calibrations
from .corruptions import (
    apply_brightness,
    apply_contrast,
    apply_gaussian_blur,
    apply_gaussian_noise,
    apply_jpeg_compression,
    ensure_pil_rgb,
    evaluate_corruption_suite,
)
from .domain_shift import evaluate_domain_shift
from .experiments import ExperimentManager
from .failure_analysis import analyze_failures, export_failures_csv, export_gallery_json
from .scorecard import compute_scorecard
from .stats import (
    accuracy_metric,
    bootstrap_ci,
    macro_f1_metric,
    paired_bootstrap_diff,
    paired_mcnemar_test,
    per_class_counts,
)

CLASSES = ["healthy", "early_blight", "late_blight", "yellow_rust"]


def _make_leaf_fixture(
    class_name: str, rng: np.random.Generator, size: int = 64, domain: str = "lab_source"
) -> Image.Image:
    """Create a synthetic RGB leaf-like test image on disk for offline validation."""
    if domain == "lab_source":
        bg = (int(rng.integers(220, 240)), int(rng.integers(220, 240)), int(rng.integers(215, 235)))
    elif domain == "field_lighting":
        bg = (int(rng.integers(85, 130)), int(rng.integers(78, 120)), int(rng.integers(55, 90)))
    else:
        bg = (int(rng.integers(150, 200)), int(rng.integers(145, 195)), int(rng.integers(125, 175)))

    img = Image.new("RGB", (size, size), bg)
    draw = ImageDraw.Draw(img)

    # Base leaf ellipse
    leaf_g = int(rng.integers(115, 160))
    leaf_r = int(rng.integers(45, 85))
    leaf_b = int(rng.integers(35, 70))
    margin = int(rng.integers(8, 14))
    draw.ellipse((margin, margin + 2, size - margin, size - margin - 2), fill=(leaf_r, leaf_g, leaf_b))
    # Central vein
    draw.line((size // 2, margin + 4, size // 2, size - margin - 4), fill=(leaf_r + 20, min(255, leaf_g + 25), leaf_b + 15), width=2)

    if class_name == "early_blight":
        # Concentric dark brown spots
        for _ in range(int(rng.integers(4, 8))):
            cx = int(rng.integers(margin + 6, size - margin - 6))
            cy = int(rng.integers(margin + 6, size - margin - 6))
            rad = int(rng.integers(3, 6))
            draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(110, 72, 34))
            draw.ellipse((cx - rad + 2, cy - rad + 2, cx + rad - 2, cy + rad - 2), fill=(68, 42, 22))
    elif class_name == "late_blight":
        # Larger irregular dark olive/brown necrotic patches
        for _ in range(int(rng.integers(2, 5))):
            cx = int(rng.integers(margin + 8, size - margin - 8))
            cy = int(rng.integers(margin + 8, size - margin - 8))
            rx = int(rng.integers(5, 11))
            ry = int(rng.integers(5, 10))
            draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(58, 52, 38))
    elif class_name == "yellow_rust":
        # Scattered yellow-orange pustule stripes/dots
        for _ in range(int(rng.integers(10, 18))):
            cx = int(rng.integers(margin + 5, size - margin - 5))
            cy = int(rng.integers(margin + 5, size - margin - 5))
            rad = int(rng.integers(1, 3))
            draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(215, 178, 38))

    # Mild sensor/texture noise so samples are never identical
    arr = np.asarray(img, dtype=np.float32) + rng.normal(0.0, 5.0, size=(size, size, 3))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    # Apply realistic domain imaging conditions
    if domain == "field_lighting":
        img = apply_brightness(img, float(rng.uniform(0.75, 1.28)))
        img = apply_contrast(img, float(rng.uniform(0.78, 1.18)))
        img = apply_gaussian_blur(img, float(rng.uniform(0.3, 0.9)))
    elif domain == "smartphone_compressed":
        img = apply_gaussian_noise(img, float(rng.uniform(6.0, 14.0)), seed=int(rng.integers(1, 100000)))
        img = apply_jpeg_compression(img, int(rng.integers(22, 48)))

    return img


def build_or_load_fixtures(
    fixture_dir: Path, seed: int = 42, per_class_train: int = 36, per_class_eval: int = 24
) -> Dict[str, Dict[str, Any]]:
    """Save synthetic RGB leaf images to disk and load them back as real image files."""
    rng = np.random.default_rng(seed)
    splits = {
        "train": (per_class_train, "lab_source"),
        "lab_source": (per_class_eval, "lab_source"),
        "field_lighting": (per_class_eval, "field_lighting"),
        "smartphone_compressed": (per_class_eval, "smartphone_compressed"),
    }
    loaded: Dict[str, Dict[str, Any]] = {}
    for split_name, (count, domain_style) in splits.items():
        images: List[Image.Image] = []
        labels: List[str] = []
        paths: List[str] = []
        for cls in CLASSES:
            cls_dir = fixture_dir / split_name / cls
            cls_dir.mkdir(parents=True, exist_ok=True)
            for i in range(count):
                fp = cls_dir / f"{cls}_{i:03d}.png"
                if not fp.exists():
                    im = _make_leaf_fixture(cls, rng, domain=domain_style)
                    im.save(fp, format="PNG")
                img_loaded = Image.open(fp).convert("RGB")
                images.append(img_loaded)
                labels.append(cls)
                paths.append(str(fp))
        loaded[split_name] = {"images": images, "labels": labels, "paths": paths}
    return loaded


def load_custom_dataset(dataset_dir: Path) -> Dict[str, Dict[str, Any]]:
    """Load real images from <dataset_dir>/<domain>/<class>/*.png|jpg|jpeg."""
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    loaded: Dict[str, Dict[str, Any]] = {}
    for dom_dir in sorted(p for p in dataset_dir.iterdir() if p.is_dir()):
        images: List[Image.Image] = []
        labels: List[str] = []
        paths: List[str] = []
        for cls_dir in sorted(p for p in dom_dir.iterdir() if p.is_dir()):
            for fp in sorted(cls_dir.iterdir()):
                if fp.suffix.lower() in exts:
                    images.append(Image.open(fp).convert("RGB"))
                    labels.append(cls_dir.name)
                    paths.append(str(fp))
        if images:
            loaded[dom_dir.name] = {"images": images, "labels": labels, "paths": paths}
    return loaded


def extract_features(images: Sequence[Image.Image]) -> np.ndarray:
    """Compact color + central-region + gradient features for offline baselines."""
    feats: List[List[float]] = []
    for im in images:
        arr = np.asarray(ensure_pil_rgb(im).resize((48, 48)), dtype=np.float32) / 255.0
        # Focus slightly more on center leaf region to separate from border background
        c = arr[10:38, 10:38, :]
        r, g, b = c[..., 0], c[..., 1], c[..., 2]
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        gx = np.abs(np.diff(lum, axis=1)).mean()
        gy = np.abs(np.diff(lum, axis=0)).mean()
        # Color ratios informative for chlorosis/blight/rust
        brown_mask = ((r > 0.32) & (g > 0.16) & (g < 0.42) & (b < 0.28)).mean()
        dark_mask = (lum < 0.27).mean()
        yellow_mask = ((r > 0.65) & (g > 0.52) & (b < 0.30)).mean()
        green_mask = ((g > r * 1.15) & (g > b * 1.15)).mean()
        feats.append(
            [
                float(r.mean()), float(g.mean()), float(b.mean()),
                float(r.std()), float(g.std()), float(b.std()),
                float(lum.mean()), float(lum.std()),
                float(np.quantile(r, 0.85)), float(np.quantile(g, 0.20)),
                float(gx), float(gy),
                float(brown_mask), float(dark_mask), float(yellow_mask), float(green_mask),
            ]
        )
    return np.asarray(feats, dtype=np.float64)


class ColorTextureLogRegModel:
    """Model A: Standardized multinomial logistic regression over image features."""

    def __init__(self, seed: int = 42):
        self.scaler = StandardScaler()
        self.clf = LogisticRegression(max_iter=500, random_state=seed)
        self.classes_: List[str] = []

    def fit(self, images: Sequence[Image.Image], labels: Sequence[str]) -> None:
        X = self.scaler.fit_transform(extract_features(images))
        self.clf.fit(X, labels)
        self.classes_ = list(self.clf.classes_)

    def predict_batch(self, images: Sequence[Image.Image]) -> Tuple[List[str], List[float]]:
        X = self.scaler.transform(extract_features(images))
        probs = self.clf.predict_proba(X)
        idxs = np.argmax(probs, axis=1)
        preds = [self.classes_[int(i)] for i in idxs]
        confs = [float(probs[r, int(i)]) for r, i in enumerate(idxs)]
        return preds, confs


class RGBCentroidBaseline:
    """Model B: Simple nearest-centroid classifier over mean/std RGB features."""

    def __init__(self):
        self.centroids: Dict[str, np.ndarray] = {}
        self.classes_: List[str] = []

    @staticmethod
    def _rgb_vec(images: Sequence[Image.Image]) -> np.ndarray:
        return extract_features(images)[:, :6]

    def fit(self, images: Sequence[Image.Image], labels: Sequence[str]) -> None:
        X = self._rgb_vec(images)
        self.classes_ = sorted(set(labels))
        for c in self.classes_:
            mask = np.array([y == c for y in labels])
            self.centroids[c] = X[mask].mean(axis=0)

    def predict_batch(self, images: Sequence[Image.Image]) -> Tuple[List[str], List[float]]:
        X = self._rgb_vec(images)
        C = np.stack([self.centroids[c] for c in self.classes_], axis=0)
        preds: List[str] = []
        confs: List[float] = []
        for row in X:
            dists = np.linalg.norm(C - row, axis=1)
            logits = -dists * 10.0
            logits -= logits.max()
            exps = np.exp(logits)
            probs = exps / exps.sum()
            idx = int(np.argmax(probs))
            preds.append(self.classes_[idx])
            confs.append(float(probs[idx]))
        return preds, confs


def _save_plots(report: Dict[str, Any], out_dir: Path) -> List[str]:
    saved: List[str] = []
    # 1. Corruption degradation plot
    corrs = report["corruption_suite"]["corruptions"]
    clean_acc = report["corruption_suite"]["clean"]["accuracy"]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    names = [c["name"] for c in corrs]
    accs = [c["accuracy"] for c in corrs]
    ax.bar(names, accs, color="#2e6f40", alpha=0.85, label="Corrupted accuracy")
    ax.axhline(clean_acc, color="#a93c30", linestyle="--", linewidth=1.5, label=f"Clean ({clean_acc:.3f})")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Accuracy")
    ax.set_title("Image Robustness: Clean vs Corrupted Accuracy")
    ax.tick_params(axis="x", rotation=40)
    ax.legend(loc="lower left")
    fig.tight_layout()
    p1 = out_dir / "corruption_degradation.png"
    fig.savefig(p1, dpi=140)
    plt.close(fig)
    saved.append(str(p1))

    # 2. Domain shift plot
    doms = report["domain_shift"]["domains"]
    fig, ax = plt.subplots(figsize=(7, 4))
    dnames = [d["domain"] for d in doms]
    daccs = [d["accuracy"] for d in doms]
    df1s = [d["macro_f1"] for d in doms]
    x = np.arange(len(dnames))
    w = 0.35
    ax.bar(x - w / 2, daccs, w, label="Accuracy", color="#2e6f40")
    ax.bar(x + w / 2, df1s, w, label="Macro F1", color="#b4791c")
    ax.set_xticks(x)
    ax.set_xticklabels(dnames)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Score")
    ax.set_title("Cross-Domain Performance Comparison")
    ax.legend()
    fig.tight_layout()
    p2 = out_dir / "domain_shift.png"
    fig.savefig(p2, dpi=140)
    plt.close(fig)
    saved.append(str(p2))

    # 3. Reliability diagram
    bins = report["calibration"]["overall"]["reliability_bins"]
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.plot([0, 1], [0, 1], linestyle="--", color="#666", label="Perfect calibration")
    non_empty = [b for b in bins if b["count"] > 0]
    confs = [b["avg_confidence"] for b in non_empty]
    accs_b = [b["avg_accuracy"] for b in non_empty]
    ax.plot(confs, accs_b, marker="o", color="#2e6f40", label=f"Model (ECE={report['calibration']['overall']['ece']:.3f})")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Mean Predicted Confidence")
    ax.set_ylabel("Empirical Accuracy")
    ax.set_title("Reliability Diagram (Pooled Domains)")
    ax.legend(loc="upper left")
    fig.tight_layout()
    p3 = out_dir / "reliability_diagram.png"
    fig.savefig(p3, dpi=140)
    plt.close(fig)
    saved.append(str(p3))
    return saved


def run_pipeline(
    out_dir: Path,
    dataset_dir: Optional[Path] = None,
    export_ui_path: Optional[Path] = None,
    seed: int = 42,
) -> Dict[str, Any]:
    cfg = load_config()
    out_dir.mkdir(parents=True, exist_ok=True)
    n_bins = int(cfg["calibration"]["n_bins"])
    abstain_thr = float(cfg["calibration"]["abstention_threshold"])
    high_conf_thr = float(cfg["failure_analysis"]["high_confidence_threshold"])
    n_boot = int(cfg["statistics"]["bootstrap_resamples"])
    ci_level = float(cfg["statistics"]["confidence_level"])
    weights = cfg["scorecard"]["weights"]

    if dataset_dir is not None and dataset_dir.exists():
        data = load_custom_dataset(dataset_dir)
        data_origin = "CUSTOM_USER_DATASET"
        train_key = "train" if "train" in data else next(iter(data))
        source_key = "lab_source" if "lab_source" in data else next(k for k in data if k != train_key or len(data) == 1)
    else:
        fixture_dir = out_dir / "fixtures"
        data = build_or_load_fixtures(fixture_dir, seed=seed)
        data_origin = "SYNTHETIC_IMAGE_FIXTURE"
        train_key = "train"
        source_key = "lab_source"

    eval_domains = {
        k: {
            "images": v["images"],
            "labels": v["labels"],
            "paths": v["paths"],
            "description": f"Domain '{k}' ({data_origin})",
        }
        for k, v in data.items()
        if k != train_key or len(data) == 1
    }

    # Train two real offline baseline models on training image pixels
    model_a = ColorTextureLogRegModel(seed=seed)
    model_a.fit(data[train_key]["images"], data[train_key]["labels"])

    model_b = RGBCentroidBaseline()
    model_b.fit(data[train_key]["images"], data[train_key]["labels"])

    # 1. Image robustness suite (source domain)
    corr_suite = evaluate_corruption_suite(
        eval_domains[source_key]["images"],
        eval_domains[source_key]["labels"],
        model_a.predict_batch,
        seed=seed,
    )

    # 2. Domain shift analysis (Model A)
    domain_report = evaluate_domain_shift(
        eval_domains,
        model_a.predict_batch,
        source_domain=source_key,
        abstention_threshold=abstain_thr,
        n_bins=n_bins,
    )
    preds_by_dom_a = domain_report.pop("predictions_by_domain")

    # Collect pooled predictions across all eval domains for A & B
    all_records_a: List[Dict[str, Any]] = []
    all_true: List[str] = []
    all_preds_a: List[str] = []
    all_confs_a: List[float] = []
    all_preds_b: List[str] = []
    all_confs_b: List[float] = []
    cal_runs: Dict[str, Dict[str, List[Any]]] = {}

    for dom_name, dom_payload in eval_domains.items():
        pa = preds_by_dom_a[dom_name]["preds"]
        ca = preds_by_dom_a[dom_name]["confs"]
        pb, cb = model_b.predict_batch(dom_payload["images"])
        labels = dom_payload["labels"]
        paths = dom_payload["paths"]

        cal_runs[f"LogReg · {dom_name}"] = {
            "confidences": ca,
            "labels": [p == t for p, t in zip(pa, labels)],
        }
        all_true.extend(labels)
        all_preds_a.extend(pa)
        all_confs_a.extend(ca)
        all_preds_b.extend(pb)
        all_confs_b.extend(cb)

        for idx, (y, p, c, fp) in enumerate(zip(labels, pa, ca, paths)):
            all_records_a.append(
                {
                    "image_id": f"{dom_name}_{idx:03d}",
                    "domain": dom_name,
                    "corruption": "clean",
                    "true_label": y,
                    "pred_label": p,
                    "confidence": c,
                    "abstained": c < abstain_thr,
                    "image_path": fp,
                }
            )

    cal_runs["Centroid · pooled"] = {
        "confidences": all_confs_b,
        "labels": [p == t for p, t in zip(all_preds_b, all_true)],
    }

    # 3. Calibration analysis
    correctness_a = [p == t for p, t in zip(all_preds_a, all_true)]
    cal_overall = analyze_calibration(
        all_confs_a,
        correctness_a,
        n_bins=n_bins,
        thresholds=cfg["calibration"]["confidence_thresholds"],
        fit_temperature=True,
    )
    cal_comparison = compare_calibrations(cal_runs, n_bins=n_bins)

    # 4. Failure analysis
    failure_report = analyze_failures(
        all_records_a,
        high_conf_threshold=high_conf_thr,
        max_gallery_items=int(cfg["failure_analysis"]["max_gallery_items"]),
    )
    export_failures_csv(failure_report["failures"], out_dir / "failures.csv")
    export_gallery_json(failure_report["gallery"], out_dir / "gallery.json")

    # 5. Scorecard (explicit weights, no rankings)
    kept_a = [(p, t) for p, t, c in zip(all_preds_a, all_true, all_confs_a) if c >= abstain_thr]
    sel_acc = (sum(1 for p, t in kept_a if p == t) / len(kept_a)) if kept_a else 0.0
    coverage = (len(kept_a) / len(all_true)) if all_true else 0.0
    shifts = domain_report["shifts"]
    mean_dom_retention = (
        sum(s["retention_ratio"] for s in shifts) / len(shifts) if shifts else 1.0
    )
    scorecard_a = compute_scorecard(
        clean_accuracy=corr_suite["clean"]["accuracy"],
        clean_macro_f1=corr_suite["clean"]["macro_f1"],
        mean_corruption_retention=corr_suite["summary"]["mean_relative_retention"],
        domain_retention_ratio=mean_dom_retention,
        ece=cal_overall["ece"],
        brier_score=cal_overall["brier_score"],
        selective_accuracy=sel_acc,
        coverage=coverage,
        weights=weights,
    )

    # Compute Model B summary metrics for experiment comparison
    corr_suite_b = evaluate_corruption_suite(
        eval_domains[source_key]["images"],
        eval_domains[source_key]["labels"],
        model_b.predict_batch,
        seed=seed,
    )
    cal_b = analyze_calibration(
        all_confs_b, [p == t for p, t in zip(all_preds_b, all_true)], n_bins=n_bins, fit_temperature=False
    )
    kept_b = [(p, t) for p, t, c in zip(all_preds_b, all_true, all_confs_b) if c >= abstain_thr]
    sel_acc_b = (sum(1 for p, t in kept_b if p == t) / len(kept_b)) if kept_b else 0.0
    cov_b = (len(kept_b) / len(all_true)) if all_true else 0.0
    acc_b_pooled = accuracy_metric(all_true, all_preds_b)
    dom_ret_b = (acc_b_pooled / corr_suite_b["clean"]["accuracy"]) if corr_suite_b["clean"]["accuracy"] > 0 else 0.0
    scorecard_b = compute_scorecard(
        clean_accuracy=corr_suite_b["clean"]["accuracy"],
        clean_macro_f1=corr_suite_b["clean"]["macro_f1"],
        mean_corruption_retention=corr_suite_b["summary"]["mean_relative_retention"],
        domain_retention_ratio=min(1.0, dom_ret_b),
        ece=cal_b["ece"],
        brier_score=cal_b["brier_score"],
        selective_accuracy=sel_acc_b,
        coverage=cov_b,
        weights=weights,
    )

    # 6. Statistical validation
    stats_report = {
        "seed": seed,
        "accuracy_ci_model_a": bootstrap_ci(all_true, all_preds_a, accuracy_metric, n_boot, ci_level, seed),
        "macro_f1_ci_model_a": bootstrap_ci(all_true, all_preds_a, macro_f1_metric, n_boot, ci_level, seed),
        "accuracy_ci_model_b": bootstrap_ci(all_true, all_preds_b, accuracy_metric, n_boot, ci_level, seed),
        "per_class_counts": per_class_counts(all_true, int(cfg["statistics"]["min_class_count_warning"])),
        "paired_mcnemar_a_vs_b": paired_mcnemar_test(
            all_true, all_preds_a, all_preds_b, int(cfg["statistics"]["mcnemar_exact_threshold"])
        ),
        "paired_bootstrap_acc_diff_a_minus_b": paired_bootstrap_diff(
            all_true, all_preds_a, all_preds_b, accuracy_metric, n_boot, ci_level, seed
        ),
    }

    # 7. Experiment Manager
    repo_root = Path(__file__).resolve().parent.parent
    exp_mgr = ExperimentManager(out_dir / "experiments")
    exp_mgr.record_experiment(
        experiment_id="exp_logreg_v1",
        model_name="ColorTextureLogReg",
        model_version="1.0.0",
        dataset_name=data_origin,
        dataset_version="phase2-v1",
        config={"seed": seed, "abstention_threshold": abstain_thr, "n_bins": n_bins},
        metrics={
            "clean_accuracy": corr_suite["clean"]["accuracy"],
            "clean_macro_f1": corr_suite["clean"]["macro_f1"],
            "mean_corrupted_accuracy": corr_suite["summary"]["mean_corrupted_accuracy"],
            "domain_accuracy": round(accuracy_metric(all_true, all_preds_a), 4),
            "ece": cal_overall["ece"],
            "brier_score": cal_overall["brier_score"],
            "scorecard_composite": scorecard_a["composite_score"],
        },
        seed=seed,
        repo_root=repo_root,
    )
    exp_mgr.record_experiment(
        experiment_id="exp_centroid_v1",
        model_name="RGBCentroidBaseline",
        model_version="1.0.0",
        dataset_name=data_origin,
        dataset_version="phase2-v1",
        config={"seed": seed, "abstention_threshold": abstain_thr, "n_bins": n_bins},
        metrics={
            "clean_accuracy": corr_suite_b["clean"]["accuracy"],
            "clean_macro_f1": corr_suite_b["clean"]["macro_f1"],
            "mean_corrupted_accuracy": corr_suite_b["summary"]["mean_corrupted_accuracy"],
            "domain_accuracy": round(acc_b_pooled, 4),
            "ece": cal_b["ece"],
            "brier_score": cal_b["brier_score"],
            "scorecard_composite": scorecard_b["composite_score"],
        },
        seed=seed,
        repo_root=repo_root,
    )
    exp_mgr.export_csv(out_dir / "experiments.csv")
    exp_mgr.export_json(out_dir / "experiments.json")

    # Strip huge clean_predictions from JSON report
    corr_suite.pop("clean_predictions", None)

    report: Dict[str, Any] = {
        "data_origin": data_origin,
        "data_warning": (
            "Executed on deterministic synthetic RGB leaf-image fixtures saved under "
            "eval/outputs/robustness/fixtures/ for offline reproducibility. "
            "Supply --dataset-dir with real field datasets (e.g. PlantVillage/Field) "
            "before making empirical agronomic claims."
            if data_origin == "SYNTHETIC_IMAGE_FIXTURE"
            else "Executed on user-supplied image dataset."
        ),
        "primary_model": "ColorTextureLogReg v1.0.0",
        "baseline_model": "RGBCentroidBaseline v1.0.0",
        "abstention_threshold": abstain_thr,
        "corruption_suite": corr_suite,
        "domain_shift": domain_report,
        "calibration": {
            "overall": cal_overall,
            "comparison": cal_comparison,
        },
        "failure_analysis": {
            k: v for k, v in failure_report.items() if k != "failures"
        },
        "scorecard": scorecard_a,
        "scorecard_baseline": scorecard_b,
        "statistics": stats_report,
        "experiments": exp_mgr.list_experiments(),
    }

    report_path = out_dir / "report.json"
    with report_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Save flat summary CSV
    with (out_dir / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["corruption", "family", "accuracy", "macro_f1", "accuracy_drop", "relative_retention"])
        for row in corr_suite["corruptions"]:
            writer.writerow([
                row["name"], row["family"], row["accuracy"],
                row["macro_f1"], row["accuracy_drop"], row["relative_retention"],
            ])

    _save_plots(report, out_dir)

    if export_ui_path is not None:
        export_ui_path.parent.mkdir(parents=True, exist_ok=True)
        with export_ui_path.open("w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="KisanRakshak AI Phase 2 Robustness Engine")
    parser.add_argument("--out", default="eval/outputs/robustness", help="Output directory")
    parser.add_argument("--dataset-dir", default=None, help="Optional real image directory (<domain>/<class>/*)")
    parser.add_argument("--export-ui", default="src/data/robustnessReport.json", help="UI JSON export path")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed")
    args = parser.parse_args()

    rep = run_pipeline(
        out_dir=Path(args.out),
        dataset_dir=Path(args.dataset_dir) if args.dataset_dir else None,
        export_ui_path=Path(args.export_ui) if args.export_ui else None,
        seed=args.seed,
    )
    print(
        json.dumps(
            {
                "data_origin": rep["data_origin"],
                "clean_accuracy": rep["corruption_suite"]["clean"]["accuracy"],
                "mean_corrupted_accuracy": rep["corruption_suite"]["summary"]["mean_corrupted_accuracy"],
                "ece": rep["calibration"]["overall"]["ece"],
                "brier_score": rep["calibration"]["overall"]["brier_score"],
                "total_failures": rep["failure_analysis"]["total_failures"],
                "scorecard_composite": rep["scorecard"]["composite_score"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
