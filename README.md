# KisanRakshak AI

Design and architecture research platform for early crop-health detection, risk prediction, and explainable escalation.

## Status

Design and architecture research phase; no hardware validation, no field trials, no peer-reviewed publication yet. Economic parameters are illustrative; no farm-budget or market-price field data is included.

- Complete phases: 0 (architecture baseline), 1 (data contracts), 2 (fusion layer), 3 (calibrated uncertainty and escalation), 4 (digital twin and causal explainability), 5 (economics and decision urgency).
- Complete phases: 0-7.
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

## Quickstart

Install Python dependencies (already used by the repo):

```
pip install pyyaml matplotlib numpy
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

## Limitations

See docs/limitations.md. Summary: no hardware, no field validation, synthetic calibration, synthetic causal rules, illustrative parameters.

## Research artifacts map

| Phase | Code paths |
|---|---|
| P5 | economics/, sim/ (Phase 5 scenarios), eval/outputs/phase5/ |
| P7 | federated/, benchmark/, eval/outputs/phase7/ |

## Paper → code traceability

See docs/paper_map.md (placeholder).

## How to cite

See CITATION.cff. Preprint pending.

## License and contributing

This project is licensed under AGPL-3.0 (see License). Contributions welcome: fork, branch, commit, open a pull request.

---

KisanRakshak AI — design and architecture research. Detect Early. Act Smart. Save Crops.

## Phase 6: Advisory, R cross-validation, Docker, CI

Repository layout now includes advisory/, analysis/, docker/, scripts/, .github/.
R 4.x is used for statistical cross-validation only; Python remains the pipeline.
Quickstart: `python -m advisory.eval.run_eval --gold advisory/eval/gold_set.yaml --out eval/outputs/phase6/advisory_eval/`; `bash analysis/run_all.sh`; `docker compose run --rm research`.
Reproducibility: see docker/README.md and .github/workflows/reproduce.yml.
Current status: Knowledge base is English-only; multilingual support covers template scaffolding only. LLM-based generation is specified as an interface but not executed in this repository.


## Phase 7: Federated edge decision aggregation

Repository layout now includes federated/, benchmark/, proto/, scripts/generate_publication_manifest.py.
FedAvg in pure Python; protobuf is a spec only.
Quickstart: `python -m sim.p7_runner --scenario p7_typical --out eval/outputs/phase7/p7_typical`; `python -m benchmark.run_benchmark --scenario p7_typical --out eval/outputs/phase7/benchmark/`.
All federated numbers are illustrative, synthetic.
