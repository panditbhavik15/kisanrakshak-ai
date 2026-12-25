# KisanRakshak AI

Design and architecture research platform for early crop-health detection, risk prediction, and explainable escalation.

## Status

Design and architecture research phase; no hardware validation, no field trials, no peer-reviewed publication yet. Economic parameters are illustrative; no farm-budget or market-price field data is included.

- Complete phases: 0-7 (architecture baseline, data contracts, fusion, calibrated uncertainty and escalation, digital twin and causal explainability, economics and decision urgency, advisory, federated edge).
- Phase 9 research intelligence engine added: cross-dataset evaluation, explainability, calibration and abstention, model comparison, reproducible reports, research dashboard and local API.
- Planned phases: none.

## Architecture

```mermaid
flowchart LR
  IN[Inputs] --> SCH[Schemas]
  SCH --> FUS[Fusion]
  FUS --> UNC[Uncertainty and escalation]
  UNC --> TWIN[Twin and explainer]
  TWIN --> ADV[Advisory planned]
  ADV --> ROLES[Roles]
```

Detailed diagrams live in docs/architecture/.

## Module map

| Package | Purpose | Doc |
|---|---|---|
| schemas | Data contracts | docs/architecture/ (Phase 1) |
| utils | Schema validator | docs/architecture/phase1 (see schemas) |
| fusion | Multimodal late fusion | docs/architecture/fusion.md |
| uncertainty | Calibration, gate, budget, audit | docs/architecture/uncertainty.md |
| twin | Digital twin and causal explainer | docs/architecture/twin.md |
| economics | Cost model, urgency tiers, sensitivity | docs/architecture/economics.md |
| federated | Federated decision aggregation | docs/architecture/federated_edge.md |
| benchmark | Benchmark harness | benchmark/ |
| sim | Scenario runners | sim/README.md |
| eval | Sweeps and outputs | eval/outputs/ |
| kisanrakshak | Research engine: datasets, baselines, metrics, calibration, attribution, reports, CLI, local API | docs/architecture/research_engine.md |
| configs | Evaluation configuration | configs/evaluation.yaml |
| data | Small pinned public leaf-image sample | data/README.md |

## Quickstart

Install Python dependencies:

```
pip install -r requirements.txt
```

Run the test suite:

```
python -m pytest -q
```

Run the schema validator:

```
python -c "from utils.schema_validator import validate_record; print('ok')"
```

Run one Phase 2 sim scenario:

```
python -m sim.runner --scenario early_blight_onset --out eval/outputs/phase2/early_blight_onset
```

Run one Phase 3 sim scenario:

```
python -m sim.p3_runner --scenario high_uncertainty_stream --out eval/outputs/phase3/high_uncertainty_stream
```

Run one Phase 4 sim scenario:

```
python -m sim.p4_runner --scenario twin_onset_extended --out eval/outputs/phase4/twin_onset_extended
```

Run one Phase 5 sim scenario:

```
python -m sim.p5_runner --scenario p5_full_pipeline_typical --out eval/outputs/phase5/p5_full_pipeline_typical
```

### Research engine (Phase 9)

Run the reproducible evaluation and generate JSON, CSV, HTML and PDF reports:

```
python -m kisanrakshak.evaluate --config configs/evaluation.yaml
```

Outputs go to `eval/outputs/phase9/` and static copies go to `public/research/`. The run evaluates `nearest_centroid` and `softmax_linear` baselines on the bundled real public sample (PlantVillage train/test and PlantDoc test).

Start the local prediction and explanation API:

```
python -m kisanrakshak.server --model eval/outputs/phase9/models/softmax_linear.json
```

The API binds to `127.0.0.1:8765` and exposes `/health`, `/api/report`, `/api/predict` and `/api/explain`. It uses only the Python standard library.

Research dashboard routes (after `npm run dev`): `/research`, `/research/predict`, `/research/explain`, `/research/datasets`, `/research/models`, `/research/reports`, `/research/settings`.

See `docs/architecture/research_engine.md`, `data/README.md` and `docs/limitations.md` for method, provenance and limits. Results are computed from a small public sample and are not benchmark or field claims.

### Frontend (dashboard)

1. Clone the repository
   git clone https://github.com/panditbhavik15/kisanrakshak-ai.git
   cd kisanrakshak-ai
2. Install dependencies
   npm install
3. Configure environment variables

   Create a .env file based on .env.example.

   VITE_API_BASE_URL=
   VITE_MAP_API_KEY=
   VITE_WEATHER_API_KEY=
   VITE_RESEARCH_API_URL=http://127.0.0.1:8765

   Never commit real API keys or secrets to GitHub.

4. Start the development server
   npm run dev
5. Build for production
   npm run build

## Data status

| Modality | Status | Notes |
|---|---|---|
| Leaf image | MOCK | No classification model; returns a fixed mock result after a timed delay |
| Pest-trap image / pest counts | MOCK | Counts are mock values; no automated counting model |
| Weather | MOCK | Constant mock weather; API key unset |
| Crop stage | MOCK | Stage selected from a fixed list; no live crop model |
| Location / geospatial | MOCK | Browser geolocation used in form only; positions and hotspots are mock |
| Historical outbreak data | MOCK | Synthetic trend and hotspot records |
| Research leaf-image sample | REAL PUBLIC SAMPLE | Small pinned PlantVillage/PlantDoc subset for offline pipeline verification; not a benchmark |

## Limitations

See docs/limitations.md. Summary: no hardware, no field validation, synthetic calibration, synthetic causal rules, illustrative parameters. The Phase 9 research sample is small, has two PlantDoc classes, uses baseline feature models, and does not establish field validity or robustness.

## Research artifacts map

| Phase | Code paths |
|---|---|
| P5 | economics/, sim/ (Phase 5 scenarios), eval/outputs/phase5/ |
| P7 | federated/, benchmark/, eval/outputs/phase7/ |
| P9 | kisanrakshak/, configs/evaluation.yaml, data/, src/pages/research/, eval/outputs/phase9/, public/research/ |

## Manuscripts

- Paper P4: `manuscripts/P4/main.tex` (compiled PDF at `manuscripts/P4/main.pdf`).

## Paper → code traceability

See docs/paper_map.md (placeholder).

## How to cite

See CITATION.cff. Preprint pending.

## License and contributing

This project is licensed under AGPL-3.0 (see License). Contributions welcome: fork, branch, commit, open a pull request.

---

KisanRakshak AI — design and architecture research. Detect Early. Act Smart. Save Crops.
