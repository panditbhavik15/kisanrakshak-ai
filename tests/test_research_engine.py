"""Tests for the Phase 9 research intelligence engine."""

from __future__ import annotations

import base64
import io
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pytest
import yaml
from PIL import Image, ImageDraw

from kisanrakshak.calibration import ABSTAIN_MESSAGE, fit_temperature, softmax
from kisanrakshak.datasets import (
    class_counts,
    deduplicate_samples,
    load_image_folder,
    missing_classes,
    remove_leakage,
    stratified_split,
    summarize_dataset,
)
from kisanrakshak.evaluate import main as evaluate_main
from kisanrakshak.explain import ATTRIBUTION_NOTE, explain_image
from kisanrakshak.features import (
    InvalidImageError,
    extract_features_from_image,
    validate_image_bytes,
)
from kisanrakshak.metrics import calibration_metrics, classification_metrics, confusion_matrix
from kisanrakshak.models import load_model, make_model, save_model
from kisanrakshak.pipeline import load_config, run_evaluation
from kisanrakshak.server import serve

LABELS = ["bacterial_spot", "early_blight", "healthy", "late_blight"]
COLORS = {
    "bacterial_spot": (38, 92, 44),
    "early_blight": (132, 102, 38),
    "healthy": (62, 150, 66),
    "late_blight": (70, 72, 58),
}


def _leaf_image(label: str, index: int, size: int = 48) -> Image.Image:
    rng = np.random.default_rng(sum(ord(c) for c in label) + index)
    base = COLORS[label]
    image = Image.new("RGB", (size, size), base)
    draw = ImageDraw.Draw(image)
    # Add class-dependent blobs and stripes so the toy datasets are separable.
    for _ in range(6 if label != "healthy" else 2):
        x = int(rng.integers(4, size - 10))
        y = int(rng.integers(4, size - 10))
        radius = int(rng.integers(2, 6))
        shade = tuple(max(0, c - 45) for c in base)
        draw.ellipse((x, y, x + radius, y + radius), fill=shade)
    if label in {"bacterial_spot", "late_blight"}:
        for x in range(0, size, 7):
            draw.line((x, 0, x, size), fill=(25, 28, 22), width=1)
    return image


def _write_dataset(root: Path, split: str, per_class: int, seed_offset: int = 0) -> None:
    for label in LABELS:
        folder = root / split / label
        folder.mkdir(parents=True, exist_ok=True)
        for index in range(per_class):
            _leaf_image(label, index + seed_offset).save(folder / f"{label}_{index}.png")


@pytest.fixture(scope="module")
def evaluated_run(tmp_path_factory):
    root = tmp_path_factory.mktemp("research")
    _write_dataset(root / "plantvillage", "train", per_class=5, seed_offset=0)
    _write_dataset(root / "plantvillage", "test", per_class=2, seed_offset=100)
    # PlantDoc-like external test: only two of the four classes (missing classes).
    for label in ["early_blight", "late_blight"]:
        folder = root / "plantdoc" / "test" / label
        folder.mkdir(parents=True, exist_ok=True)
        for index in range(2):
            _leaf_image(label, index + 500).save(folder / f"{label}_{index}.png")

    config = {
        "run_label": "pytest-toy-run",
        "seed": 7,
        "image_size": 16,
        "calibration_fraction": 0.2,
        "abstain_threshold": 0.6,
        "explain_grid": 4,
        "output_dir": str(root / "out"),
        "public_dir": str(root / "public"),
        "train": {
            "name": "toy_plantvillage",
            "root": str(root / "plantvillage" / "train"),
            "domain": "controlled-background",
            "source": "pytest synthetic images",
            "license": "test fixture",
        },
        "evaluation_datasets": [
            {
                "name": "toy_plantvillage",
                "root": str(root / "plantvillage" / "test"),
                "domain": "controlled-background",
                "role": "in_domain",
                "source": "pytest synthetic images",
                "license": "test fixture",
            },
            {
                "name": "toy_plantdoc",
                "root": str(root / "plantdoc" / "test"),
                "domain": "field",
                "role": "cross_domain",
                "source": "pytest synthetic images",
                "license": "test fixture",
            },
        ],
        "models": ["nearest_centroid", "softmax_linear"],
    }
    config_path = root / "evaluation.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    report = run_evaluation(config_path)
    return {"root": root, "config": config_path, "report": report, "out": root / "out"}


# ---- metrics ---------------------------------------------------------------


def test_classification_metrics_and_confusion_matrix():
    labels = ["a", "b", "c"]
    truth = ["a", "a", "b", "b", "c"]
    pred = ["a", "b", "b", "b", "a"]
    result = classification_metrics(truth, pred, labels=labels)
    assert result["samples"] == 5
    assert result["accuracy"] == pytest.approx(3 / 5)
    assert result["macro_precision"] == pytest.approx((0.5 + 2 / 3 + 0.0) / 3)
    assert result["macro_recall"] == pytest.approx((0.5 + 1.0 + 0.0) / 3)
    assert result["macro_f1"] == pytest.approx((0.5 + 0.8 + 0.0) / 3)
    matrix, matrix_labels = confusion_matrix(truth, pred, labels=labels)
    assert matrix_labels == labels
    assert matrix == [[1, 1, 0], [0, 2, 0], [1, 0, 0]]


def test_calibration_metrics_are_bounded_and_reliability_sums_to_one():
    confidences = [0.9, 0.8, 0.6, 0.3, 0.95, 0.55, 0.7, 0.2, 0.85, 0.65]
    correct = [True, True, False, False, True, True, False, False, True, True]
    result = calibration_metrics(confidences, correct, n_bins=5)
    assert 0.0 <= result["ece"] <= 1.0
    assert result["nll"] > 0.0
    assert 0.0 <= result["brier"] <= 1.0
    assert sum(bucket["count"] for bucket in result["reliability"]) == len(confidences)
    empty = calibration_metrics([], [])
    assert empty["samples"] == 0 and empty["ece"] == 0.0


# ---- validation and datasets ----------------------------------------------


def test_image_validation_rejects_corrupted_and_empty_inputs():
    image = _leaf_image("healthy", 0)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    validated = validate_image_bytes(buffer.getvalue())
    assert validated.size == image.size and validated.mode == "RGB"

    with pytest.raises(InvalidImageError):
        validate_image_bytes(b"")
    with pytest.raises(InvalidImageError):
        validate_image_bytes(b"this is not an image")
    with pytest.raises(InvalidImageError):
        validate_image_bytes(buffer.getvalue(), max_bytes=10)


def test_feature_extraction_is_finite_and_deterministic():
    image = _leaf_image("early_blight", 1)
    first = extract_features_from_image(image, size=32)
    second = extract_features_from_image(image, size=32)
    assert first.shape == second.shape
    assert first.dtype == np.float32
    assert np.all(np.isfinite(first))
    assert np.array_equal(first, second)


def test_dataset_summary_split_and_leakage_checks(tmp_path):
    _write_dataset(tmp_path, "train", per_class=3)
    dataset = load_image_folder("toy", tmp_path / "train", domain="lab", source="test", license_text="test")
    counts = class_counts(dataset.samples)
    assert counts == {label: 3 for label in LABELS}
    summary = summarize_dataset(dataset.samples)
    assert summary["images"] == 12
    assert summary["imbalanced"] is False
    assert missing_classes(LABELS, ["early_blight", "late_blight"]) == ["bacterial_spot", "healthy"]

    fit, calibration = stratified_split(dataset.samples, calibration_fraction=0.34, seed=1)
    assert len(fit) + len(calibration) == len(dataset.samples)
    assert {sample.label for sample in calibration} == set(LABELS)
    assert len({sample.sha256 for sample in fit + calibration}) == len(fit) + len(calibration)

    clean, leaks = remove_leakage({sample.sha256 for sample in fit}, dataset.samples)
    assert len(leaks) == len(fit)
    assert len(clean) == len(calibration)

    unique, duplicates = deduplicate_samples(dataset.samples + [dataset.samples[0]])
    assert len(unique) == len(dataset.samples)
    assert len(duplicates) == 1


# ---- models, calibration, attribution -------------------------------------


def test_models_train_predict_and_round_trip_json(tmp_path):
    X = []
    y = []
    for label in LABELS:
        for index in range(4):
            X.append(extract_features_from_image(_leaf_image(label, index), size=16))
            y.append(label)
    X_array = np.stack(X)
    for model_name in ["nearest_centroid", "softmax_linear"]:
        model = make_model(model_name, image_size=16).fit(X_array, y)
        probabilities = model.predict_proba(X_array[:2])
        assert probabilities.shape == (2, len(LABELS))
        assert np.allclose(probabilities.sum(axis=1), 1.0)
        artifact = save_model(model, tmp_path / f"{model_name}.json", metadata={"test": True})
        loaded = load_model(artifact)
        assert loaded.classes_ == model.classes_
        assert np.allclose(loaded.predict_proba(X_array[:2]), probabilities)


def test_temperature_scaling_returns_positive_temperature_and_probabilities():
    logits = np.array([[3.0, 1.0, 0.0], [0.2, 2.5, 0.1], [0.1, 0.2, 2.2], [2.0, 0.5, 0.3]])
    truth = ["a", "b", "c", "a"]
    temperature = fit_temperature(logits, truth, ["a", "b", "c"])
    assert temperature > 0
    probs = softmax(logits, temperature)
    assert np.allclose(probs.sum(axis=1), 1.0)
    assert np.all(probs >= 0)


def test_explanation_returns_heatmap_and_overlay_with_attribution_note(tmp_path):
    X = []
    y = []
    for label in LABELS:
        for index in range(4):
            X.append(extract_features_from_image(_leaf_image(label, index), size=16))
            y.append(label)
    model = make_model("softmax_linear", image_size=16).fit(np.stack(X), y)
    explanation = explain_image(model, _leaf_image("early_blight", 0, size=48), grid=4)
    assert np.asarray(explanation["heatmap"]).shape == (4, 4)
    assert explanation["method"].startswith("occlusion sensitivity")
    assert ATTRIBUTION_NOTE in explanation["attribution_note"]
    assert "not proof of biological causation" in explanation["attribution_note"]
    assert explanation["overlay_png_bytes"].startswith(b"\x89PNG")
    assert len(explanation["top_regions"]) <= 3
    buffer = io.BytesIO(explanation["overlay_png_bytes"])
    assert Image.open(buffer).size == (256, 256)


# ---- pipeline, CLI, reports, server ---------------------------------------


def test_pipeline_report_artifacts_are_real_and_consistent(evaluated_run):
    report = evaluated_run["report"]
    out = evaluated_run["out"]
    for name in [
        "report.json",
        "report.html",
        "report.pdf",
        "metrics.csv",
        "per_class_metrics.csv",
        "calibration.csv",
        "explanation_overlay.png",
        "models/nearest_centroid.json",
        "models/softmax_linear.json",
    ]:
        assert (out / name).is_file(), name
    for name in ["report.json", "report.html", "report.pdf", "metrics.csv"]:
        assert (evaluated_run["root"] / "public" / name).is_file(), name

    assert report["summary"]["training_images"] == 16
    assert report["summary"]["calibration_images"] == 4
    assert report["summary"]["evaluation_datasets"] == 2
    assert len(report["evaluations"]) == 4
    assert report["schema_version"] == "1.0"
    assert report["leakage"]["exact_duplicate_files_removed"] == 0
    for row in report["evaluations"]:
        assert 0.0 <= row["metrics"]["accuracy"] <= 1.0
        assert 0.0 <= row["metrics"]["macro_f1"] <= 1.0
        assert row["samples"] > 0
        assert row["model_size_bytes"] > 0
        assert row["inference_ms_per_image"] > 0
        assert row["abstention"]["threshold"] == pytest.approx(0.6)
        assert len(row["confusion_matrix"]) == len(row["confusion_matrix_labels"])
    cross = [row for row in report["evaluations"] if row["dataset"] == "toy_plantdoc"]
    assert cross and all(set(row["missing_classes"]) == {"bacterial_spot", "healthy"} for row in cross)

    html = (out / "report.html").read_text(encoding="utf-8")
    assert "not proof of biological causation" in html
    assert "toy_plantdoc" in html
    assert (out / "report.pdf").stat().st_size > 1000
    pdf = (out / "report.pdf").read_bytes()
    assert pdf.startswith(b"%PDF")


def test_cli_returns_zero_and_writes_outputs(evaluated_run, tmp_path):
    override = tmp_path / "cli-out"
    code = evaluate_main(
        ["--config", str(evaluated_run["config"]), "--out", str(override), "--no-public", "--quiet"]
    )
    assert code == 0
    assert (override / "report.json").is_file()
    assert (override / "metrics.csv").is_file()
    assert evaluate_main(["--config", str(tmp_path / "missing.yaml")]) == 2


def test_config_validation_rejects_unknown_model(tmp_path):
    _write_dataset(tmp_path, "train", per_class=2)
    _write_dataset(tmp_path, "test", per_class=2, seed_offset=50)
    bad = tmp_path / "bad.yaml"
    bad.write_text(
        yaml.safe_dump(
            {
                "train": {"name": "toy", "root": str(tmp_path / "train")},
                "evaluation_datasets": [{"name": "toy", "root": str(tmp_path / "test")}],
                "models": ["not_a_model"],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(Exception) as exc_info:
        load_config(bad)
    assert "Unknown model" in str(exc_info.value)


def test_local_api_predict_explain_abstain_and_errors(evaluated_run):
    out = evaluated_run["out"]
    server = serve(
        out / "models" / "softmax_linear.json",
        host="127.0.0.1",
        port=0,
        threshold=0.6,
        report_path=out / "report.json",
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        with urllib.request.urlopen(base_url + "/health", timeout=5) as response:
            health = json.loads(response.read())
        assert health["status"] == "ok"
        assert health["model"] == "softmax_linear"
        assert len(health["classes"]) == len(LABELS)

        with urllib.request.urlopen(base_url + "/api/report", timeout=5) as response:
            api_report = json.loads(response.read())
        assert api_report["run_label"] == "pytest-toy-run"

        buffer = io.BytesIO()
        _leaf_image("early_blight", 0, size=48).save(buffer, format="PNG")
        image_data = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")

        def post(path: str, payload: dict):
            request = urllib.request.Request(
                base_url + path,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=10) as response:
                return json.loads(response.read())

        result = post("/api/predict", {"image_data_url": image_data, "threshold": 0.6})
        assert result["prediction"] in LABELS
        assert 0.0 <= result["calibrated_confidence"] <= 1.0
        assert result["uncertainty_score"] == pytest.approx(1.0 - result["calibrated_confidence"])
        assert "explanation" not in result
        assert "not a guarantee" in result["calibration_note"]

        forced = post("/api/predict", {"image_data_url": image_data, "threshold": 1.0})
        assert forced["abstained"] is True
        assert forced["abstain_message"] == ABSTAIN_MESSAGE

        explained = post("/api/explain", {"image_data_url": image_data})
        assert "explanation" in explained
        overlay = base64.b64decode(explained["explanation"]["overlay_png_base64"])
        assert overlay.startswith(b"\x89PNG")
        assert "not proof of biological causation" in explained["explanation"]["attribution_note"]

        with pytest.raises(urllib.error.HTTPError) as error:
            post("/api/predict", {"image_data_url": "data:image/png;base64,bm90IGFuIGltYWdl"})
        assert error.value.code == 400
        error.value.close()

        with pytest.raises(urllib.error.HTTPError) as error:
            post("/api/predict", {"image_data_url": image_data, "threshold": 2.0})
        assert error.value.code == 400
        error.value.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
