"""Evaluation pipeline: datasets -> models -> metrics -> reports."""

from __future__ import annotations

import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import yaml

from . import __version__
from .calibration import abstention_metrics, fit_temperature, softmax
from .datasets import (
    Dataset,
    DatasetError,
    Sample,
    class_counts,
    deduplicate_samples,
    load_image_folder,
    missing_classes,
    remove_leakage,
    stratified_split,
    summarize_dataset,
)
from .explain import ATTRIBUTION_NOTE, explain_image, explain_to_json
from .features import InvalidImageError, extract_features, validate_image_path
from .metrics import calibration_metrics, classification_metrics, confusion_matrix
from .models import MODEL_REGISTRY, load_model, make_model, save_model
from .reports import render_html, render_pdf, write_csv_exports

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = "1.0"


class ConfigError(ValueError):
    """Raised when the evaluation config is missing or invalid."""


def _resolve(value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (PROJECT_ROOT / path)


def _rel(path: str | Path) -> str:
    try:
        return Path(path).resolve().relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(Path(path))


def _sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_config(config_path: str | Path) -> dict:
    path = Path(config_path)
    if not path.is_file():
        raise ConfigError(f"Config file not found: {path}")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Config is not valid YAML: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError("Config root must be a mapping.")

    train = raw.get("train")
    if not isinstance(train, dict) or not train.get("name") or not train.get("root"):
        raise ConfigError("Config requires train.name and train.root.")
    evaluation = raw.get("evaluation_datasets")
    if not isinstance(evaluation, list) or not evaluation:
        raise ConfigError("Config requires a non-empty evaluation_datasets list.")
    for index, item in enumerate(evaluation):
        if not isinstance(item, dict) or not item.get("name") or not item.get("root"):
            raise ConfigError(f"evaluation_datasets[{index}] requires name and root.")
    models = raw.get("models")
    if not isinstance(models, list) or not models:
        raise ConfigError("Config requires a non-empty models list.")
    for model_name in models:
        if model_name not in MODEL_REGISTRY:
            raise ConfigError(
                f"Unknown model '{model_name}'. Available models: {', '.join(sorted(MODEL_REGISTRY))}"
            )

    config = dict(raw)
    config.setdefault("run_label", "phase9-run")
    config.setdefault("seed", 42)
    config.setdefault("image_size", 64)
    config.setdefault("calibration_fraction", 0.2)
    config.setdefault("abstain_threshold", 0.6)
    config.setdefault("explain_grid", 8)
    config.setdefault("output_dir", "eval/outputs/phase9")
    config.setdefault("public_dir", "public/research")

    if not 0.0 < float(config["abstain_threshold"]) <= 1.0:
        raise ConfigError("abstain_threshold must be in (0, 1].")
    if int(config["image_size"]) < 16:
        raise ConfigError("image_size must be at least 16.")
    if not 0.0 <= float(config["calibration_fraction"]) < 0.5:
        raise ConfigError("calibration_fraction must be in [0, 0.5).")

    config["config_path"] = str(path.resolve())
    config["config_sha256"] = _sha256_file(path)
    config["train"] = dict(train)
    config["train"]["root_path"] = _resolve(train["root"])
    config["evaluation_datasets"] = [
        {**item, "root_path": _resolve(item["root"])} for item in evaluation
    ]
    config["output_path"] = _resolve(config["output_dir"])
    config["public_path"] = _resolve(config["public_dir"])
    return config


def _git_state() -> dict:
    state = {"commit": None, "dirty": None}
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if commit.returncode == 0:
            state["commit"] = commit.stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if status.returncode == 0:
            state["dirty"] = bool(status.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return state


def _package_versions() -> dict:
    versions = {"python": sys.version.split()[0], "platform": platform.platform()}
    for name, module in (("numpy", np), ("pillow", None), ("matplotlib", None), ("pyyaml", yaml)):
        try:
            if module is None:
                imported = __import__(name)
                versions[name] = getattr(imported, "__version__", "unknown")
            else:
                versions[name] = getattr(module, "__version__", "unknown")
        except Exception:
            versions[name] = "unavailable"
    return versions


def _load_features(samples: list[Sample], image_size: int) -> np.ndarray:
    rows = []
    for sample in samples:
        try:
            rows.append(extract_features(sample.path, size=image_size))
        except InvalidImageError as exc:
            raise DatasetError(f"Invalid dataset image {sample.path}: {exc}") from exc
    return np.stack(rows)


def run_evaluation(
    config_path: str | Path,
    out_dir: str | Path | None = None,
    write_public: bool = True,
) -> dict:
    config = load_config(config_path)
    seed = int(config["seed"])
    image_size = int(config["image_size"])
    threshold = float(config["abstain_threshold"])
    out_path = _resolve(out_dir) if out_dir else Path(config["output_path"])
    models_dir = out_path / "models"
    out_path.mkdir(parents=True, exist_ok=True)

    train_cfg = config["train"]
    train_ds = load_image_folder(
        train_cfg["name"],
        train_cfg["root_path"],
        domain=train_cfg.get("domain", "unspecified"),
        source=train_cfg.get("source", "unspecified"),
        license_text=train_cfg.get("license", "unspecified"),
    )

    fit_samples, calibration_samples = stratified_split(
        train_ds.samples, float(config["calibration_fraction"]), seed
    )
    fit_unique, fit_duplicates = deduplicate_samples(fit_samples)
    calibration_unique, calibration_duplicates = deduplicate_samples(calibration_samples)
    fit_hashes = {sample.sha256 for sample in fit_unique}
    calibration_clean, calibration_leaks = remove_leakage(fit_hashes, calibration_unique)
    all_train_hashes = fit_hashes | {sample.sha256 for sample in calibration_clean}

    leakage_log: list[dict] = []
    for entry in calibration_leaks:
        leakage_log.append({**entry, "where": "calibration"})
    for sample in fit_duplicates + calibration_duplicates:
        leakage_log.append(
            {
                "dataset": sample.dataset,
                "path": _rel(sample.path),
                "label": sample.label,
                "reason": "duplicate file inside training/calibration split",
                "where": "train",
            }
        )
    if not fit_unique or len({sample.label for sample in fit_unique}) < 2:
        raise DatasetError("Training split needs at least two classes and at least two images.")

    eval_sets: list[dict] = []
    for eval_cfg in config["evaluation_datasets"]:
        dataset = load_image_folder(
            eval_cfg["name"],
            eval_cfg["root_path"],
            domain=eval_cfg.get("domain", "unspecified"),
            source=eval_cfg.get("source", "unspecified"),
            license_text=eval_cfg.get("license", "unspecified"),
        )
        clean_unique, internal_duplicates = deduplicate_samples(dataset.samples)
        clean_samples, leaks = remove_leakage(all_train_hashes, clean_unique)
        for entry in leaks:
            leakage_log.append({**entry, "where": "evaluation"})
        for sample in internal_duplicates:
            leakage_log.append(
                {
                    "dataset": sample.dataset,
                    "path": _rel(sample.path),
                    "label": sample.label,
                    "reason": "duplicate file inside the same evaluation dataset",
                    "where": "evaluation",
                }
            )
        if not clean_samples:
            raise DatasetError(f"Evaluation dataset '{dataset.name}' has no usable samples.")
        eval_sets.append(
            {
                "dataset": dataset,
                "role": eval_cfg.get("role", "evaluation"),
                "samples": clean_samples,
                "summary": summarize_dataset(clean_samples),
                "duplicates_removed": len(internal_duplicates) + len(leaks),
                "leakage_removed": len(leaks),
            }
        )

    print(
        f"Loaded {len(fit_unique)} fit, {len(calibration_clean)} calibration, "
        f"and {sum(len(item['samples']) for item in eval_sets)} evaluation images.",
        flush=True,
    )
    X_fit = _load_features(fit_unique, image_size)
    y_fit = [sample.label for sample in fit_unique]
    X_cal = _load_features(calibration_clean, image_size) if calibration_clean else None
    y_cal = [sample.label for sample in calibration_clean]

    fitted_models: dict[str, object] = {}
    evaluations: list[dict] = []
    model_artifacts: dict[str, dict] = {}

    for model_name in config["models"]:
        print(f"Training model: {model_name}", flush=True)
        model = make_model(model_name, image_size=image_size)
        tracemalloc.start()
        fit_start = time.perf_counter()
        model.fit(X_fit, y_fit)
        fit_seconds = time.perf_counter() - fit_start
        _, peak_memory = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        temperature = 1.0
        if X_cal is not None and len(y_cal) > 0:
            temperature = fit_temperature(model.predict_logits(X_cal), y_cal, model.classes_)
        model.temperature_ = temperature
        fitted_models[model_name] = model

        artifact_metadata = {
            "run_label": config["run_label"],
            "seed": seed,
            "training_dataset": train_ds.name,
            "training_images": len(fit_unique),
            "calibration_images": len(calibration_clean),
            "temperature": temperature,
            "feature_version": model.feature_version,
            "note": "Baseline model fitted for the public sample. Not a field-validated diagnostic model.",
        }
        artifact_path = save_model(model, models_dir / f"{model_name}.json", metadata=artifact_metadata)
        model_size_bytes = artifact_path.stat().st_size
        model_artifacts[model_name] = {
            "path": _rel(artifact_path),
            "model_size_bytes": model_size_bytes,
        }

        for entry in eval_sets:
            dataset: Dataset = entry["dataset"]
            samples: list[Sample] = entry["samples"]
            logits_rows: list[np.ndarray] = []
            truths: list[str] = []
            elapsed_seconds = 0.0
            for sample in samples:
                started = time.perf_counter()
                feature = extract_features(sample.path, size=image_size)
                logits = model.predict_logits(feature[None, :])[0]
                elapsed_seconds += time.perf_counter() - started
                logits_rows.append(np.asarray(logits, dtype=np.float64))
                truths.append(sample.label)

            logits_matrix = np.stack(logits_rows)
            calibrated_probs = softmax(logits_matrix, temperature)
            raw_probs = softmax(logits_matrix, 1.0)
            predictions = [model.classes_[int(i)] for i in np.argmax(calibrated_probs, axis=1)]
            raw_predictions = [model.classes_[int(i)] for i in np.argmax(raw_probs, axis=1)]
            present_labels = sorted(set(truths))
            missing = missing_classes(model.classes_, present_labels)
            predicted_missing = sorted(set(predictions) & set(missing))

            classification = classification_metrics(truths, predictions, labels=present_labels)
            matrix, matrix_labels = confusion_matrix(truths, predictions, labels=model.classes_)
            confidences = [float(row.max()) for row in calibrated_probs]
            raw_confidences = [float(row.max()) for row in raw_probs]
            correct = [pred == truth for pred, truth in zip(predictions, truths)]
            calibration_after = calibration_metrics(confidences, correct)
            calibration_before = calibration_metrics(raw_confidences, correct)
            abstention = abstention_metrics(confidences, predictions, truths, threshold)

            evaluations.append(
                {
                    "model": model_name,
                    "dataset": dataset.name,
                    "role": entry["role"],
                    "domain": dataset.domain,
                    "challenge": dataset.domain,
                    "model_size_bytes": model_size_bytes,
                    "inference_ms_per_image": round(elapsed_seconds / len(samples) * 1000.0, 3),
                    "fit_seconds": round(fit_seconds, 4),
                    "calibration_fit_peak_memory_bytes": int(peak_memory),
                    "temperature": temperature,
                    "samples": len(samples),
                    "metrics": {
                        "accuracy": classification["accuracy"],
                        "macro_precision": classification["macro_precision"],
                        "macro_recall": classification["macro_recall"],
                        "macro_f1": classification["macro_f1"],
                        "predictions_outside_labels": classification["predictions_outside_labels"],
                        "labels": classification["labels"],
                        "per_class": classification["per_class"],
                    },
                    "confusion_matrix": matrix,
                    "confusion_matrix_labels": matrix_labels,
                    "calibration_before": calibration_before,
                    "calibration_after": calibration_after,
                    "abstention": abstention,
                    "missing_classes": missing,
                    "predicted_missing_classes": predicted_missing,
                    "raw_prediction_agreement": round(
                        sum(1 for a, b in zip(predictions, raw_predictions) if a == b) / len(samples),
                        6,
                    ),
                }
            )

    comparison: list[dict] = []
    for model_name in config["models"]:
        rows = [row for row in evaluations if row["model"] == model_name]
        mean_macro_f1 = float(np.mean([row["metrics"]["macro_f1"] for row in rows]))
        comparison.append(
            {
                "model": model_name,
                "mean_macro_f1": round(mean_macro_f1, 6),
                "mean_accuracy": round(float(np.mean([row["metrics"]["accuracy"] for row in rows])), 6),
                "mean_ece_before": round(
                    float(np.mean([row["calibration_before"]["ece"] for row in rows])), 6
                ),
                "mean_ece_after": round(
                    float(np.mean([row["calibration_after"]["ece"] for row in rows])), 6
                ),
                "mean_nll_before": round(
                    float(np.mean([row["calibration_before"]["nll"] for row in rows])), 6
                ),
                "mean_nll_after": round(
                    float(np.mean([row["calibration_after"]["nll"] for row in rows])), 6
                ),
                "mean_inference_ms_per_image": round(
                    float(np.mean([row["inference_ms_per_image"] for row in rows])), 3
                ),
                "fit_seconds": rows[0]["fit_seconds"] if rows else 0.0,
                "model_size_bytes": rows[0]["model_size_bytes"] if rows else 0,
                "calibration_fit_peak_memory_bytes": (
                    rows[0]["calibration_fit_peak_memory_bytes"] if rows else 0
                ),
                "temperature": rows[0]["temperature"] if rows else 1.0,
                "evaluated_datasets": [row["dataset"] for row in rows],
            }
        )
    ranked = sorted(comparison, key=lambda row: (-row["mean_macro_f1"], row["mean_inference_ms_per_image"]))
    for rank, row in enumerate(ranked, start=1):
        row["rank_by_mean_macro_f1"] = rank

    datasets_report = {
        "train": {
            "name": train_ds.name,
            "domain": train_ds.domain,
            "source": train_ds.source,
            "license": train_ds.license_text,
            "root": _rel(train_ds.root),
            "images_available": len(train_ds.samples),
            "fit": summarize_dataset(fit_unique),
            "calibration": summarize_dataset(calibration_clean),
            "fit_duplicates_removed": len(fit_duplicates),
            "calibration_duplicates_removed": len(calibration_duplicates) + len(calibration_leaks),
        },
        "evaluation": [
            {
                "name": entry["dataset"].name,
                "role": entry["role"],
                "domain": entry["dataset"].domain,
                "source": entry["dataset"].source,
                "license": entry["dataset"].license_text,
                "root": _rel(entry["dataset"].root),
                **entry["summary"],
                "duplicates_removed": entry["duplicates_removed"],
                "leakage_removed": entry["leakage_removed"],
                "missing_classes": missing_classes(
                    [sample.label for sample in fit_unique],
                    [sample.label for sample in entry["samples"]],
                ),
            }
            for entry in eval_sets
        ],
    }

    best_model_name = ranked[0]["model"]
    best_model = fitted_models[best_model_name]
    example_pool = [
        sample
        for entry in eval_sets
        if entry["role"] == "in_domain"
        for sample in entry["samples"]
    ] or [sample for entry in eval_sets for sample in entry["samples"]]
    preferred = [sample for sample in example_pool if sample.label == "early_blight"]
    example_sample = (preferred or example_pool)[0]
    had_early = sorted(
        (s for s in example_pool), key=lambda s: (s.label != "early_blight", s.path.as_posix())
    )
    example_sample = had_early[0]
    example_image = validate_image_path(example_sample.path)
    explanation = explain_image(best_model, example_image, grid=int(config["explain_grid"]))
    overlay_path = out_path / "explanation_overlay.png"
    overlay_path.write_bytes(explanation["overlay_png_bytes"])
    original_path = out_path / "explanation_original.png"
    example_image.convert("RGB").resize((256, 256)).save(original_path, format="PNG")
    explained_json = explain_to_json(explanation)
    explained_json.pop("overlay_png_base64", None)

    public_path = Path(config["public_path"])
    if write_public:
        public_path.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(overlay_path, public_path / "explanation_overlay.png")
        shutil.copyfile(original_path, public_path / "explanation_original.png")

    report = {
        "schema_version": SCHEMA_VERSION,
        "engine_version": __version__,
        "run_label": config["run_label"],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": {
            "path": _rel(config["config_path"]),
            "sha256": config["config_sha256"],
            "seed": seed,
            "image_size": image_size,
            "calibration_fraction": float(config["calibration_fraction"]),
            "abstain_threshold": threshold,
            "explain_grid": int(config["explain_grid"]),
            "models": list(config["models"]),
        },
        "reproducibility": {
            "command": f"python -m kisanrakshak.evaluate --config {_rel(config['config_path'])}",
            "seed": seed,
            "config_sha256": config["config_sha256"],
            "git": _git_state(),
            "versions": _package_versions(),
            "feature_version": best_model.feature_version,
            "note": "Re-run the CLI from the repository root to reproduce these numbers. CPU timing varies by machine.",
        },
        "summary": {
            "models": len(config["models"]),
            "evaluation_datasets": len(eval_sets),
            "evaluation_images": sum(len(item["samples"]) for item in eval_sets),
            "training_images": len(fit_unique),
            "calibration_images": len(calibration_clean),
            "classes": sorted({sample.label for sample in fit_unique}),
            "best_model_by_sample_mean_macro_f1": best_model_name,
            "headline_disclaimer": (
                "Computed from a small real public sample. This verifies the pipeline; "
                "it is not a benchmark, field validation, or clinical/agricultural diagnostic claim."
            ),
        },
        "datasets": datasets_report,
        "leakage": {
            "exact_duplicate_files_removed": len(leakage_log),
            "items": leakage_log,
            "rule": "Evaluation images with the same SHA-256 as a training/calibration image are excluded.",
        },
        "evaluations": evaluations,
        "model_comparison": comparison,
        "explanation_example": {
            "model": best_model_name,
            "sample_path": _rel(example_sample.path),
            "sample_label": example_sample.label,
            "original_path": "explanation_original.png",
            "overlay_path": "explanation_overlay.png",
            **explained_json,
        },
        "methodology": [
            "Images are validated and resized to a fixed RGB size; features are handcrafted color, spatial-color and texture statistics.",
            "Models are fitted only on the training split. Temperature scaling is fitted only on a held-out calibration part of that split.",
            "No evaluation image is used for fitting or temperature scaling. Exact duplicate files are removed by SHA-256.",
            "Classification metrics are computed from predictions and labels. Macro metrics average over classes present in each evaluation split.",
            "Calibration is reported as ECE, NLL and Brier score before and after temperature scaling.",
            "Abstention uses a configurable calibrated-confidence threshold; selective accuracy is reported only for accepted samples.",
            "Attribution uses occlusion sensitivity. It shows which regions change the model output, not biological causation.",
        ],
        "limitations": [
            "The bundled public sample is very small: 150 PlantVillage training images, 60 PlantVillage test images, and 17 PlantDoc test images across two classes.",
            "PlantDoc has only early_blight and late_blight in this sample. Missing classes are reported and are not included in its macro averages.",
            "PlantVillage train/test splitting is deterministic by filename and is not leaf-group verified. Near-duplicate leaves may appear across splits.",
            "The models are lightweight feature baselines, not deep CNNs or deployed diagnostic models. The existing frontend mock prediction workflow is unchanged.",
            "The PlantVillage versus PlantDoc comparison measures one small domain shift. It does not establish general robustness.",
            "Calibration, uncertainty scores and abstention are not guarantees of correctness and are not validated on farms.",
            "Inference time is single-machine CPU timing that includes feature extraction; it varies with hardware and load.",
            "Heatmaps show model attribution by occlusion sensitivity and are not proof of biological causation or a confirmed disease location.",
            "No retraining of a production model, field trial, expert review or regulatory validation was performed.",
        ],
        "notes": {
            "calibration": "Temperature scaling fitted on held-out calibration images only. Raw softmax confidence is not treated as guaranteed correctness.",
            "attribution": ATTRIBUTION_NOTE,
            "abstention_message": (
                "Unable to provide a reliable disease prediction. Please consult an agricultural expert."
            ),
        },
    }

    write_csv_exports(report, out_path)
    html = render_html(report)
    (out_path / "report.html").write_text(html, encoding="utf-8")
    pdf_path = out_path / "report.pdf"
    render_pdf(report, pdf_path)

    report_path = out_path / "report.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=False) + "\n", encoding="utf-8")

    if write_public:
        public_path.mkdir(parents=True, exist_ok=True)
        for name in (
            "report.json",
            "report.html",
            "report.pdf",
            "metrics.csv",
            "per_class_metrics.csv",
            "calibration.csv",
        ):
            shutil.copyfile(out_path / name, public_path / name)

    return report


def evaluate_and_load(model_path: str | Path):
    """Small helper used by tests and the server."""
    return load_model(model_path)
