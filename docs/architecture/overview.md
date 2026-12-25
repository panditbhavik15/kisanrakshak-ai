# KisanRakshak AI — Architecture Overview

KisanRakshak AI is a multi-factor crop disease and pest decision-support web application. The original farmer-facing app combines leaf images, pest-trap images and counts, weather, crop stage, farm location, and historical outbreak data into disease and pest risk guidance. That workflow is a frontend-only React/TypeScript/Vite application with mock or synthetic data. Phase 9 adds an offline Python research engine (`kisanrakshak/`), a local stdlib API server, and a research dashboard; the farmer workflow still uses mock prediction. There is no hardware integration and no field validation.

## Components

| Component | File path(s) |
|---|---|
| Application entry / routing | `src/main.tsx`, `src/App.tsx` |
| Farmer dashboard | `src/pages/FarmerDashboard.tsx` |
| Farm registration (crop, stage, location) | `src/pages/CropRegistration.tsx` |
| Leaf disease detection (mock inference) | `src/pages/DiseaseDetection.tsx` |
| Pest-trap detection (mock inference) | `src/pages/PestDetection.tsx` |
| Risk prediction view | `src/pages/RiskPrediction.tsx` |
| Geospatial hotspot map | `src/pages/HotspotMap.tsx` |
| Expert validation / escalation | `src/pages/ExpertValidation.tsx` |
| Alerts | `src/pages/Alerts.tsx` |
| Farm history | `src/pages/FarmHistory.tsx` |
| Admin / extension dashboard | `src/pages/AdminDashboard.tsx` |
| Research dashboard pages | `src/pages/research/*` |
| Research API client, types and hooks | `src/research/*` |
| Research engine (datasets, features, models, calibration, attribution, reports) | `kisanrakshak/*` |
| Evaluation CLI | `kisanrakshak/evaluate.py`, `configs/evaluation.yaml` |
| Local research API | `kisanrakshak/server.py` |
| Public leaf-image sample + provenance | `data/`, `scripts/fetch_public_samples.py` |
| Shared UI components | `src/components/shared/*`, `src/components/ui/*` |
| Layout / navigation | `src/components/layout/DashboardLayout.tsx`, `src/components/layout/Sidebar.tsx` |
| Role model | `src/types/index.ts` (`Role`), `src/lib/role.tsx` (`RoleProvider`, `useRole`) |
| Multilingual support | `src/i18n/LanguageContext.tsx`, `src/i18n/translations.ts` |
| Mock / synthetic data | `src/data/mock.ts` |
| Domain types | `src/types/index.ts` |
| Environment template | `.env.example` |

## Component diagram

```mermaid
flowchart LR
  A[Leaf image] --> I[Inference (simulated)]
  B[Pest-trap image / counts] --> I
  C[Weather (mock)] --> I
  D[Crop stage (mock)] --> I
  E[Location / geospatial (mock)] --> I
  F[Historical outbreak (mock)] --> I
  I --> DEC[Decision / risk level]
  DEC --> R[Role view: farmer / extension / expert / admin]
  DEC --> ESC[Escalation check: low confidence]
  ESC --> EXP[Expert / lab review]
  DEC --> HS[Hotspot aggregation]
  DEC --> ADV[Advisory output]
  EXP --> ADV
  HS --> ADV
```

Phase 9 research extension:

```mermaid
flowchart LR
  D[Public sample data] --> E[Evaluation CLI]
  C[configs/evaluation.yaml] --> E
  E --> M[Metrics + calibration + abstention]
  E --> X[Occlusion attribution]
  M --> R[JSON / CSV / HTML / PDF]
  X --> R
  E --> A[Model artifacts]
  A --> S[Local API]
  R --> UI[Research dashboard]
  S --> UI
```

See `docs/architecture/research_engine.md` for details.

## Current status

- The farmer-facing workflow still uses mock inputs and simulated predictions. There is no live sensor, camera, weather API, or outbreak feed connected.
- There is no hardware integration, no sensor driver code, and no field-device code.
- There is no field trial and no longitudinal deployment.
- Phase 9 adds a real, offline evaluation pipeline over a small public leaf-image sample, baseline feature models, temperature scaling, abstention, occlusion attribution and reproducible reports.
- Phase 9 metrics are computed from actual files, but the sample is small and the baselines are not production diagnostic models. No benchmark, field-validity, or diagnostic-certainty claims are made.
- The local research API is for development on `127.0.0.1`. It has no authentication and must not be exposed publicly.
