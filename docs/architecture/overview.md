# KisanRakshak AI — Architecture Overview

KisanRakshak AI is a multi-factor crop disease and pest decision-support web application. It combines leaf images, pest-trap images and counts, weather, crop stage, farm location, and historical outbreak data into disease and pest risk guidance for farmers, extension workers, experts, and administrators. The current implementation is a frontend-only React/TypeScript/Vite application; all data is mock or synthetic, and there is no backend, no hardware integration, and no field validation.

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

## Current status

- All input data is mock / synthetic. There is no live sensor, camera, weather API, or outbreak feed connected.
- There is no hardware integration, no sensor drivers, and no field-device code.
- There is no field trial, no longitudinal deployment, and no benchmark evaluation.
- Inference is simulated: `DiseaseDetection` and `PestDetection` return fixed mock results after a timed delay.
- No accuracy, validation, or field results are claimed anywhere in this repository.
path"