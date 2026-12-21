# KisanRakshak AI

KisanRakshak AI is a crop-health decision-support platform combining leaf imagery, pest traps, weather, crop stage, and location into risk assessments and causal explanations.

## Current status

Mock and synthetic data only. No hardware validation, no field trial, no longitudinal deployment. Assumptions A1 and A2 are FALSE: there is no Python backend and no leaf-image classification model; detection is simulated.

## Repository layout

- `src/`, `public/`, `package.json`, `tsconfig`, Vite config — frontend (React + TypeScript + Vite).
- Research layer (Python): `schemas/`, `utils/`, `tests/`, `fusion/`, `uncertainty/`, `twin/`, `sim/`, `eval/`, `docs/`.

## Languages and runtimes

The research layer is Python 3.9+ for reproducibility and paper citation (matplotlib, statistics, evaluation scripts). The frontend is Node.js (React + TypeScript + Vite). Research code is not mixed into the frontend.

## Quickstart

Python deps (no requirements file; import list): PyYAML, matplotlib, pydantic (already present).

```bash
python -m pytest -q
python -c "from utils.schema_validator import validate_record; print('ok')"
python -m sim.runner --scenario early_blight_onset --out eval/outputs/phase2/early_blight_onset
python -m sim.runner --scenario missing_weather --out eval/outputs/phase2/missing_weather
python -m sim.p3_runner --scenario high_uncertainty_stream --out eval/outputs/phase3/high_uncertainty_stream
python -m sim.p3_runner --scenario budget_constrained --out eval/outputs/phase3/budget_constrained
python -m sim.p4_runner --scenario blight_onset_twin --out eval/outputs/phase4/blight_onset_twin
python -m sim.p4_runner --scenario ambiguous_explanation --out eval/outputs/phase4/ambiguous_explanation
```

Frontend (dashboard):

```bash
npm install
npm run dev
npm run build
```

## Research artifacts map

| Paper | Code | Figures / captures |
|---|---|---|
| P1 baseline | docs/architecture/ | planned |
| P2 fusion | fusion/, sim/ (Phase 2) | eval/outputs/phase2/ |
| P3 uncertainty | uncertainty/, sim/ (Phase 3) | eval/outputs/phase3/ |
| P4 design | planned, see docs/plan.md | planned |
| P5 twin | twin/, sim/ (Phase 4) | eval/outputs/phase4/ |
| P6 advisory | planned, see docs/plan.md | planned |
| R1 literature | docs/ | planned |

## Documentation pointers

- docs/architecture/
- docs/limitations.md
- docs/data_sources.md
- docs/reports/phase-2-loop-history.md
- docs/reports/phase-3-loop-history.md

## Limitations

- Mock and synthetic data only; no field validation.
- No hardware, sensor, or camera code.
- Causal rules are illustrative design artifacts with mixed citation status.
- No longitudinal deployment or field trial.

## How to cite

Placeholder citation. See CITATION.cff.

```
KisanRakshak AI contributors. KisanRakshak AI. Software. (TODO: fill in before submission).
```

## License

This project is licensed under the GNU Affero General Public License v3.0 (see License).
