# Research Intelligence Engine (Phase 9)

The research engine adds offline evaluation, explainability, uncertainty handling, model comparison and reproducible reporting. It does not replace the existing farmer prediction screen or the earlier simulation/economics phases.

## Scope

- Evaluate deterministic baselines on a small real public leaf-image sample (PlantVillage and PlantDoc).
- Compute accuracy, macro precision/recall/F1, per-class metrics and confusion matrices from actual predictions.
- Fit temperature scaling on held-out calibration images only. Report ECE, NLL and Brier score before and after.
- Withhold predictions below a configurable calibrated-confidence threshold.
- Attribute predictions with occlusion sensitivity and save/download a heatmap overlay.
- Generate JSON, CSV, HTML and PDF reports from computed results.
- Provide a local-only API and a research dashboard. No paid APIs, cloud services or LLM calls are used.

## Components

| Component | Path | Purpose |
|---|---|---|
| Dataset loader | `kisanrakshak/datasets.py` | ImageFolder loading, provenance fields, stratified split, imbalance summary, SHA-256 leakage checks |
| Image validation and features | `kisanrakshak/features.py` | Corrupt/oversized image rejection; RGB/HSV histogram, spatial-color and texture features |
| Models | `kisanrakshak/models.py` | `nearest_centroid` and `softmax_linear` baselines; JSON artifacts; deterministic training |
| Metrics | `kisanrakshak/metrics.py` | Confusion matrix, classification metrics, ECE/NLL/Brier and reliability bins |
| Calibration | `kisanrakshak/calibration.py` | Temperature scaling, normalized entropy, abstention summary |
| Attribution | `kisanrakshak/explain.py` | Occlusion sensitivity heatmap and overlay PNG |
| Inference | `kisanrakshak/inference.py` | Calibrated prediction, uncertainty score, abstention message |
| Pipeline | `kisanrakshak/pipeline.py` | End-to-end evaluation and report assembly |
| Reports | `kisanrakshak/reports.py` | CSV, HTML and PDF export |
| CLI | `kisanrakshak/evaluate.py` | `python -m kisanrakshak.evaluate --config ...` |
| Local API | `kisanrakshak/server.py` | Stdlib HTTP server: `/health`, `/api/report`, `/api/predict`, `/api/explain` |
| Config | `configs/evaluation.yaml` | Dataset paths, seed, split fraction, threshold, models, output paths |
| Public sample | `data/` | Small pinned PlantVillage/PlantDoc subset with README provenance |
| Fetch script | `scripts/fetch_public_samples.py` | Re-download the pinned sample subset |
| Dashboard | `src/pages/research/*`, `src/research/*` | Overview, prediction, explainability, dataset evaluation, model comparison, reports, settings |
| Tests | `tests/test_research_engine.py` | Unit and integration checks, including the local API |

## Data flow

```mermaid
flowchart LR
  CFG[configs/evaluation.yaml] --> LOAD[Dataset loader + SHA-256 checks]
  LOAD --> SPLIT[Fit / calibration split]
  SPLIT --> FIT[Fit baseline models]
  SPLIT --> TEMP[Fit temperature on calibration split]
  FIT --> EVAL[Evaluate on in-domain + cross-domain test sets]
  TEMP --> EVAL
  EVAL --> MET[Metrics, ECE, abstention]
  EVAL --> EXPL[Occlusion attribution example]
  MET --> REP[report.json / CSV / HTML / PDF]
  EXPL --> REP
  REP --> UI[Research dashboard]
  FIT --> MODEL[models/*.json]
  MODEL --> API[Local API]
  API --> UI
```

## Evaluation design

1. Validate and load images from `root/<class>/<image>`.
2. Split the training set per class with a fixed seed. The fit part trains models; the calibration part fits one temperature scalar.
3. Remove exact SHA-256 duplicates from calibration and evaluation data if they also appear in training.
4. Evaluate each model on each configured test dataset. Predictions outside a dataset's present labels lower accuracy and are reported separately.
5. Detect missing classes and class imbalance. Macro metrics average over classes present in the evaluation split.
6. Save model artifacts, predictions-derived metrics, reliability bins, confusion matrices, an example explanation and reports.

## Abstention

A prediction is withheld when calibrated confidence is below `abstain_threshold`, or when the threshold is `1.0`. The API returns:

> Unable to provide a reliable disease prediction. Please consult an agricultural expert.

Raw softmax confidence is returned for comparison only. It is not treated as guaranteed correctness.

## Attribution

`occlusion_sensitivity` hides one cell at a time on an 8×8 (configurable) grid, measures the drop in predicted-class probability and normalizes the drops. The overlay is saved as PNG. The heatmap is labeled as model attribution, not proof of biological causation.

## Local API endpoints

Start:

```
python -m kisanrakshak.server --model eval/outputs/phase9/models/softmax_linear.json
```

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Model status, classes, temperature, default threshold |
| GET | `/api/report` | Generated report JSON if present |
| POST | `/api/predict` | JSON body `{ "image_data_url": "data:image/png;base64,...", "threshold": 0.6 }` |
| POST | `/api/explain` | Same as predict, plus attribution overlay |

The server binds to `127.0.0.1` by default. CORS is open for local development. It has no authentication and must not be exposed publicly.

## Dashboard routes

| Route | Page |
|---|---|
| `/research` | Overview |
| `/research/predict` | Disease Prediction |
| `/research/explain` | Explainability |
| `/research/datasets` | Dataset Evaluation |
| `/research/models` | Model Comparison |
| `/research/reports` | Research Reports |
| `/research/settings` | Settings |

The static pages read `/research/report.json` (copied from the CLI run). Prediction and explanation pages call the local API.

## Reproducibility

- Fixed seed and deterministic feature extraction.
- Config SHA-256, git commit, package versions, timestamp and command are stored in `report.json`.
- `model_size_bytes` is the saved JSON artifact size.
- Inference time includes image feature extraction and varies by machine.
- Peak fit memory uses `tracemalloc`, not full process memory.

## Current limits

See `docs/limitations.md`. Main points: small public sample, baseline feature models, two PlantDoc classes only, no leaf-group verified PlantVillage split, no field validation, and attribution is not biological proof.
