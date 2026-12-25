# Phase 2: Advanced Research Validation & Robustness Methodology

## 1. Purpose
The `robustness/` package extends KisanRakshak AI with an **offline-first, ₹0-cost** evaluation suite that measures how reliably crop disease models behave under real-world image variations, domain shifts, calibration drift, and selective abstention.

No cloud APIs, paid services, or mandatory model retraining are required.

## 2. Reusable Components
- `uncertainty.calibration.expected_calibration_error` — reused directly for ECE computation.
- `uncertainty.calibration.TemperatureScaler` — reused directly for post-hoc temperature scaling comparison.
- Existing React dashboard shell (`DashboardLayout`, `Sidebar`, `ChartCard`, `MetricCard`, shadcn/ui `Table`/`Tabs`/`Badge`, Recharts, i18n).

## 3. Modules & Evaluation Methodology

### 3.1 Image Robustness (`robustness/corruptions.py`)
Applies 8 perturbation families (16 default variants) directly to real RGB images:
- Brightness (`0.5×`, `1.5×`)
- Contrast (`0.5×`, `1.5×`)
- Gaussian blur (`r=1.5`, `r=3.0`)
- Gaussian noise (`σ=12`, `σ=28`, deterministic seeded)
- JPEG compression (`q=40`, `q=15`, in-memory round-trip)
- Rotation (`+15°`, `-15°`)
- Center crop (`0.80×`, `0.65×`, resized back)
- Background variation (radial border tint simulating field soil/shadow shift)

Reports clean vs corrupted accuracy, macro-F1, mean confidence, absolute drop, and relative retention (`corrupted_acc / clean_acc`).

### 3.2 Domain Shift Analysis (`robustness/domain_shift.py`)
Compares performance across named domains (`lab_source`, `field_lighting`, `smartphone_compressed`, or user-supplied folders):
- Low-level visual statistics: per-channel RGB mean/std, luminance mean/std, saturation mean, and gradient-magnitude sharpness proxy.
- Distribution distances: 1D Wasserstein-1 distance, Population Stability Index (PSI), and class-frequency cosine similarity.
- Generalization gap (`source_acc - target_acc`) and retention ratio (`target_acc / source_acc`).

### 3.3 Calibration Analysis (`robustness/calibration.py`)
- Binary and multiclass Brier Score.
- Expected Calibration Error (reusing `uncertainty.calibration.expected_calibration_error`).
- Maximum Calibration Error (MCE) and overconfidence gap (`mean_confidence - accuracy`).
- Equal-width reliability diagram bins.
- Selective confidence-vs-accuracy coverage curve.
- Cross-model / cross-dataset comparison with optional temperature scaling.

### 3.4 Failure Analysis (`robustness/failure_analysis.py`)
- Identifies incorrect predictions from real model outputs.
- Builds full confusion matrix and top `true → predicted` confusion pairs.
- Flags high-confidence errors (`confidence >= threshold`).
- **Epistemic separation**: every record splits `observed` (verified prediction facts) from `hypothesized_cause` (`status: HYPOTHESIZED_UNVERIFIED`). Automated heuristics never claim verified causality.
- Exports `failures.csv` and `gallery.json`.

### 3.5 Transparent Robustness Scorecard (`robustness/scorecard.py`)
Explicitly weighted composite across 5 dimensions (default weights sum to `1.0`):
1. Clean-data performance (`0.25`): `0.5 * accuracy + 0.5 * macro_f1`
2. Corruption robustness (`0.25`): `clamp01(mean(corrupted_acc / clean_acc))`
3. Cross-dataset generalization (`0.20`): `clamp01(target_acc / source_acc)`
4. Calibration quality (`0.15`): `0.5 * (1 - ECE) + 0.5 * (1 - Brier)`
5. Abstention performance (`0.15`): `selective_accuracy * (0.5 + 0.5 * coverage)`

No arbitrary letter grades or scientific rankings are produced. Every raw metric, formula, weight, and limitation is exposed verbatim.

### 3.6 Statistical Validation (`robustness/stats.py`)
- Deterministic seeded percentile bootstrap 95% confidence intervals (`bootstrap_ci`).
- Per-class sample counts with low-sample warnings (`n < 10`).
- Paired model comparison:
  - **McNemar's test** (exact binomial when discordant pairs `< 25`, Edwards continuity-corrected chi-square otherwise), explicitly reporting `assumptions_satisfied`.
  - **Paired bootstrap difference CI** (`metric(A) - metric(B)`).

### 3.7 Experiment Manager (`robustness/experiments.py`)
Stores versioned configs, model/dataset versions, RNG seed, git commit SHA, Python/NumPy/Pillow versions, and evaluation metrics under `eval/outputs/robustness/experiments/`. Supports comparison and JSON/CSV export.

## 4. Dataset Documentation
By default, `robustness/runner.py` generates deterministic RGB leaf-like **synthetic fixture images** on disk under `eval/outputs/robustness/fixtures/` (`data_origin: SYNTHETIC_IMAGE_FIXTURE`) so the entire pipeline runs offline immediately with zero external downloads.

To evaluate on **real datasets** (e.g., PlantVillage, PlantDoc, or field-collected imagery), organize images as:
```text
<dataset_dir>/
  train/<class_name>/*.png|jpg
  lab_source/<class_name>/*.png|jpg
  field_lighting/<class_name>/*.png|jpg
```
and pass `--dataset-dir <dataset_dir>`.

## 5. Known Limitations
1. **Default fixtures are synthetic**: scores on `SYNTHETIC_IMAGE_FIXTURE` validate software correctness and sensitivity only—they are **not** empirical field performance claims.
2. **Baseline models are lightweight pixel-feature classifiers** (`ColorTextureLogReg`, `RGBCentroidBaseline`), not deep CNN/ViT models trained on field imagery.
3. **Low-level shift metrics** (Wasserstein, PSI on RGB/luminance/gradient stats) cannot detect semantic pathology shifts, occlusion, or multi-disease co-occurrence.
4. **Automated failure hypotheses** are rule-based hints (`HYPOTHESIZED_UNVERIFIED`) requiring agronomic inspection.
5. **Scorecard weights** are explicit research defaults, not field-calibrated standards.

## 6. Reproducibility Guide
```bash
# Run full Phase 2 offline evaluation pipeline and regenerate dashboard bundle
py -m robustness.runner --out eval/outputs/robustness --export-ui src/data/robustnessReport.json --seed 42

# Run on a real image dataset
py -m robustness.runner --dataset-dir path/to/dataset --out eval/outputs/robustness_real --seed 42

# Run Phase 2 unit & integration tests
py -m pytest tests/test_robustness.py -q

# Build frontend including Robustness Lab (/robustness)
npm run build
```
