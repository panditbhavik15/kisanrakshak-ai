# KisanRakshak AI — Data Sources

## Farmer-facing mock workflow

| Modality | File path(s) | Status | Notes |
|---|---|---|---|
| Leaf image | `src/pages/DiseaseDetection.tsx`, `src/data/mock.ts` (`simulatedDetection`) | MOCK | No classification model; returns a fixed mock result after a timed delay |
| Pest-trap image / pest counts | `src/pages/PestDetection.tsx`, `src/data/mock.ts` (`simulatedPestResult`, `pestDetections`) | MOCK | Counts are mock values; no automated counting model |
| Weather | `src/data/mock.ts` (`weather`), `.env.example` (`VITE_WEATHER_API_KEY`) | MOCK | Constant mock weather; API key unset |
| Crop stage | `src/data/mock.ts` (`CROP_STAGES`, `currentFarm.cropStage`), `src/pages/CropRegistration.tsx` | MOCK | Stage is selected from a fixed list; no live crop model |
| Location / geospatial | `src/pages/CropRegistration.tsx` (browser geolocation), `src/data/mock.ts` (`Farm.position`, `hotspots`) | MOCK | Browser geolocation API is used in the form only; farm positions and hotspots are mock coordinates |
| Historical outbreak data | `src/data/mock.ts` (`regionalOutbreakTrend`, `hotspots`, `farmHistory`) | MOCK | Synthetic trend and hotspot records |

## Phase 9 research engine data

| Dataset | Path | Status | Source / license |
|---|---|---|---|
| PlantVillage tomato subset | `data/plantvillage_tomato/` | REAL PUBLIC SAMPLE | `spMohanty/PlantVillage-Dataset` `raw/color`, pinned commit `7f7ecc7e1eaca78107e3affe7cb5abd9427e139a`; Mohanty, Hughes & Salathé (2016). Check upstream terms before reuse. |
| PlantDoc tomato subset | `data/plantdoc_tomato/` | REAL PUBLIC SAMPLE | `pratikkayal/PlantDoc-Dataset` `test`, pinned commit `5467f6012d78d1c446145d5f582da6096f852ae8`; Singh et al. (2020), CC BY 4.0. |

The subset is downloaded by `scripts/fetch_public_samples.py` and documented in `data/README.md`. PlantVillage images come from controlled backgrounds. PlantDoc images come from field/web sources and have a different visual domain. The bundled PlantDoc portion has two classes only (`early_blight`, `late_blight`), so the evaluation reports three missing classes for that dataset.

Results from this sample verify the pipeline on actual files. They are not benchmark, field-validation or diagnostic-certainty evidence.

## Role, escalation, hotspot, multilingual references

| Capability | File path(s) |
|---|---|
| Role model | `src/types/index.ts`, `src/lib/role.tsx` |
| Low-confidence escalation | `src/pages/DiseaseDetection.tsx`, `src/pages/ExpertValidation.tsx` (farmer mock workflow), `src/pages/research/DiseasePrediction.tsx`, `src/pages/research/Explainability.tsx` (research engine) |
| Hotspot aggregation | `src/pages/HotspotMap.tsx`, `src/pages/AdminDashboard.tsx` |
| Multilingual surface | `src/i18n/LanguageContext.tsx`, `src/i18n/translations.ts` (en, gu, hi, mr) |
