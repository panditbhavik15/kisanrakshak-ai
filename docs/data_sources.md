# KisanRakshak AI — Data Sources

| Modality | File path(s) | Status | Notes |
|---|---|---|---|
| Leaf image | `src/pages/DiseaseDetection.tsx`, `src/data/mock.ts` (`simulatedDetection`) | MOCK | No classification model; returns a fixed mock result after a timed delay |
| Pest-trap image / pest counts | `src/pages/PestDetection.tsx`, `src/data/mock.ts` (`simulatedPestResult`, `pestDetections`) | MOCK | Counts are mock values; no automated counting model |
| Weather | `src/data/mock.ts` (`weather`), `.env.example` (`VITE_WEATHER_API_KEY`) | MOCK | Constant mock weather; API key unset |
| Crop stage | `src/data/mock.ts` (`CROP_STAGES`, `currentFarm.cropStage`), `src/pages/CropRegistration.tsx` | MOCK | Stage is selected from a fixed list; no live crop model |
| Location / geospatial | `src/pages/CropRegistration.tsx` (browser geolocation), `src/data/mock.ts` (`Farm.position`, `hotspots`) | MOCK | Browser geolocation API is used in the form only; farm positions and hotspots are mock coordinates |
| Historical outbreak data | `src/data/mock.ts` (`regionalOutbreakTrend`, `hotspots`, `farmHistory`) | MOCK | Synthetic trend and hotspot records |

## Role, escalation, hotspot, multilingual references

| Capability | File path(s) |
|---|---|
| Role model | `src/types/index.ts`, `src/lib/role.tsx` |
| Low-confidence escalation | `src/pages/DiseaseDetection.tsx`, `src/pages/ExpertValidation.tsx` |
| Hotspot aggregation | `src/pages/HotspotMap.tsx`, `src/pages/AdminDashboard.tsx` |
| Multilingual surface | `src/i18n/LanguageContext.tsx`, `src/i18n/translations.ts` (en, gu, hi, mr) |
path"