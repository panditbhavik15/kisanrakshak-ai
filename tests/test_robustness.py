"""Unit and integration tests for KisanRakshak AI Phase 2 Robustness Engine."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from robustness import (
    CORRUPTION_REGISTRY,
    ExperimentManager,
    accuracy_metric,
    analyze_calibration,
    analyze_failures,
    apply_corruption,
    bootstrap_ci,
    brier_score,
    class_cosine_similarity,
    compare_calibrations,
    compute_scorecard,
    confidence_accuracy_curve,
    default_corruption_specs,
    evaluate_corruption_suite,
    evaluate_domain_shift,
    export_failures_csv,
    export_gallery_json,
    load_config,
    macro_f1_metric,
    multiclass_brier_score,
    paired_bootstrap_diff,
    paired_mcnemar_test,
    per_class_counts,
    population_stability_index,
    reliability_diagram_bins,
)
from robustness.runner import run_pipeline
from uncertainty.calibration import expected_calibration_error


def _make_img(rgb=(60, 140, 50), size=(48, 48)) -> Image.Image:
    arr = np.zeros((size[1], size[0], 3), dtype=np.uint8)
    arr[:, :] = rgb
    # Add small border contrast so crop/blur/background shifts are measurable
    arr[:6, :] = (210, 210, 200)
    arr[-6:, :] = (210, 210, 200)
    return Image.fromarray(arr, mode="RGB")


def _dummy_green_classifier(images):
    preds, confs = [], []
    for im in images:
        arr = np.asarray(im, dtype=np.float32)
        g_mean = float(arr[..., 1].mean())
        r_mean = float(arr[..., 0].mean())
        if g_mean > r_mean + 20:
            preds.append("healthy")
            confs.append(0.85)
        else:
            preds.append("early_blight")
            confs.append(0.72)
    return preds, confs


def test_config_loads_and_weights_sum_to_one():
    cfg = load_config()
    assert abs(sum(cfg["scorecard"]["weights"].values()) - 1.0) < 1e-6


def test_all_corruptions_run_and_preserve_size():
    img = _make_img()
    for spec in default_corruption_specs():
        out = apply_corruption(img, spec["fn"], spec["params"], seed=123)
        assert isinstance(out, Image.Image)
        assert out.size == img.size
        assert out.mode == "RGB"
    assert len(CORRUPTION_REGISTRY) == 8


def test_unknown_corruption_raises():
    with pytest.raises(ValueError):
        apply_corruption(_make_img(), "nonexistent_fx")


def test_evaluate_corruption_suite_reports_degradation():
    imgs = [_make_img((50, 150, 45)), _make_img((150, 90, 40)), _make_img((55, 145, 50)), _make_img((140, 80, 35))]
    labels = ["healthy", "early_blight", "healthy", "early_blight"]
    res = evaluate_corruption_suite(imgs, labels, _dummy_green_classifier, seed=7)
    assert res["clean"]["n"] == 4
    assert len(res["corruptions"]) == len(default_corruption_specs())
    for row in res["corruptions"]:
        assert abs((res["clean"]["accuracy"] - row["accuracy"]) - row["accuracy_drop"]) < 1e-3


def test_calibration_reuses_uncertainty_ece_and_brier():
    confs = [0.9, 0.85, 0.7, 0.6, 0.4, 0.3, 0.2, 0.95, 0.8, 0.55, 0.65, 0.75]
    labels = [True, True, False, True, False, False, False, True, True, False, True, True]
    rep = analyze_calibration(confs, labels, n_bins=5, fit_temperature=True)
    direct_ece = expected_calibration_error(confs, labels, n_bins=5)
    assert abs(rep["ece"] - round(direct_ece, 4)) < 1e-4
    assert 0.0 <= brier_score(confs, labels) <= 1.0
    assert len(reliability_diagram_bins(confs, labels, n_bins=5)) == 5
    curve = confidence_accuracy_curve(confs, labels, [0.5, 0.8])
    assert len(curve) == 2
    assert curve[0]["coverage"] >= curve[1]["coverage"]
    assert "temperature_scaling" in rep


def test_multiclass_brier_and_comparison():
    probs = [[0.8, 0.1, 0.1], [0.2, 0.7, 0.1]]
    assert multiclass_brier_score(probs, [0, 1]) == pytest.approx(0.10, abs=1e-4)
    comp = compare_calibrations(
        {
            "m1": {"confidences": [0.9, 0.1], "labels": [True, False]},
            "m2": {"confidences": [0.6, 0.6], "labels": [True, False]},
        },
        n_bins=5,
    )
    assert len(comp) == 2
    assert comp[0]["brier_score"] < comp[1]["brier_score"]


def test_domain_shift_metrics():
    doms = {
        "source": {
            "images": [_make_img((50, 150, 50)), _make_img((150, 90, 40))],
            "labels": ["healthy", "early_blight"],
        },
        "target": {
            "images": [_make_img((90, 130, 80)), _make_img((160, 100, 60))],
            "labels": ["healthy", "early_blight"],
        },
    }
    res = evaluate_domain_shift(doms, _dummy_green_classifier, source_domain="source")
    assert res["source_domain"] == "source"
    assert len(res["domains"]) == 2
    assert len(res["shifts"]) == 1
    assert res["shifts"][0]["mean_wasserstein"] >= 0.0
    assert population_stability_index([0.1, 0.2, 0.3], [0.1, 0.2, 0.3]) == 0.0
    assert class_cosine_similarity(["a", "b"], ["a", "b"]) == 1.0


def test_failure_analysis_separates_observed_and_hypothesized(tmp_path: Path):
    records = [
        {"image_id": "i1", "domain": "field_lighting", "corruption": "blur_mild", "true_label": "healthy", "pred_label": "early_blight", "confidence": 0.88, "abstained": False},
        {"image_id": "i2", "domain": "lab_source", "corruption": "clean", "true_label": "early_blight", "pred_label": "early_blight", "confidence": 0.91, "abstained": False},
        {"image_id": "i3", "domain": "lab_source", "corruption": "clean", "true_label": "healthy", "pred_label": "late_blight", "confidence": 0.55, "abstained": True},
    ]
    fa = analyze_failures(records, high_conf_threshold=0.75)
    assert fa["total_failures"] == 2
    assert fa["high_confidence_errors"] == 1
    for item in fa["failures"]:
        assert "observed" in item
        assert item["hypothesized_cause"]["status"] == "HYPOTHESIZED_UNVERIFIED"
    csv_p = export_failures_csv(fa["failures"], tmp_path / "f.csv")
    gal_p = export_gallery_json(fa["gallery"], tmp_path / "g.json")
    assert csv_p.exists() and gal_p.exists()


def test_scorecard_transparency_and_validation():
    sc = compute_scorecard(
        clean_accuracy=0.9,
        clean_macro_f1=0.88,
        mean_corruption_retention=0.82,
        domain_retention_ratio=0.78,
        ece=0.06,
        brier_score=0.09,
        selective_accuracy=0.94,
        coverage=0.80,
    )
    assert 0.0 <= sc["composite_score"] <= 1.0
    assert len(sc["components"]) == 5
    assert "No arbitrary" in sc["ranking_disclaimer"]
    with pytest.raises(ValueError):
        compute_scorecard(0.9, 0.9, 0.8, 0.8, 0.05, 0.05, 0.9, 0.9, weights={"a": 0.5})


def test_stats_reproducibility_and_mcnemar():
    y = ["a", "b", "a", "b", "a", "b", "a", "b", "a", "b"]
    pa = ["a", "b", "a", "b", "a", "b", "a", "b", "a", "a"]
    pb = ["a", "a", "b", "b", "a", "a", "b", "b", "a", "a"]

    ci1 = bootstrap_ci(y, pa, accuracy_metric, n_resamples=200, seed=99)
    ci2 = bootstrap_ci(y, pa, accuracy_metric, n_resamples=200, seed=99)
    assert ci1 == ci2
    assert ci1["ci_low"] <= ci1["estimate"] <= ci1["ci_high"]

    f1_ci = bootstrap_ci(y, pa, macro_f1_metric, n_resamples=100, seed=7)
    assert 0.0 <= f1_ci["estimate"] <= 1.0

    counts = per_class_counts(y, min_count_warning=6)
    assert all(c["low_sample_warning"] for c in counts)

    mc = paired_mcnemar_test(y, pa, pb, exact_threshold=25)
    assert mc["test_used"] == "mcnemar_exact_binomial"
    assert mc["assumptions_satisfied"] is True

    mc_same = paired_mcnemar_test(y, pa, pa)
    assert mc_same["assumptions_satisfied"] is False

    diff = paired_bootstrap_diff(y, pa, pb, n_resamples=100, seed=42)
    assert diff["ci_low"] <= diff["diff"] <= diff["ci_high"]


def test_experiment_manager_roundtrip_and_export(tmp_path: Path):
    mgr = ExperimentManager(tmp_path / "exps")
    mgr.record_experiment(
        experiment_id="e1",
        model_name="LogReg",
        model_version="1.0",
        dataset_name="fixture",
        dataset_version="v1",
        config={"seed": 42},
        metrics={"clean_accuracy": 0.9, "ece": 0.05},
        seed=42,
    )
    loaded = mgr.load_experiment("e1")
    assert loaded["reproducibility"]["seed"] == 42
    assert len(mgr.compare_experiments(["e1"])) == 1
    jp = mgr.export_json(tmp_path / "out.json")
    cp = mgr.export_csv(tmp_path / "out.csv")
    assert json.loads(jp.read_text(encoding="utf-8"))[0]["experiment_id"] == "e1"
    assert "e1" in cp.read_text(encoding="utf-8")


def test_runner_end_to_end(tmp_path: Path):
    ui_out = tmp_path / "ui.json"
    rep = run_pipeline(out_dir=tmp_path / "run", export_ui_path=ui_out, seed=42)
    assert rep["data_origin"] == "SYNTHETIC_IMAGE_FIXTURE"
    assert ui_out.exists()
    assert (tmp_path / "run" / "corruption_degradation.png").exists()
    assert (tmp_path / "run" / "domain_shift.png").exists()
    assert (tmp_path / "run" / "reliability_diagram.png").exists()
    assert (tmp_path / "run" / "failures.csv").exists()
    assert (tmp_path / "run" / "experiments.csv").exists()
    assert len(rep["experiments"]) == 2
