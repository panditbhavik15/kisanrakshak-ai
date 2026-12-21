# KisanRakshak AI — Data Contracts

Schemas exist to give the multi-factor inputs a stable, typed shape before fusion, escalation, and advisory phases are built. They describe what each modality record looks like, who produces it, and who consumes it, so later phases can rely on a known contract instead of ad-hoc mock objects.

## Mapping existing input paths to schemas

| Existing input path | Schema |
|---|---|
| `src/pages/DiseaseDetection.tsx` (leaf image UI) | `LeafImageRecord` |
| `src/pages/PestDetection.tsx` (pest-trap image / counts) | `PestTrapRecord` |
| `src/data/mock.ts` (`weather`) | `WeatherRecord` |
| `src/pages/CropRegistration.tsx` / `src/data/mock.ts` (`currentFarm`) | `CropStageRecord` |
| `src/data/mock.ts` (`regionalOutbreakTrend`, `hotspots`) | `HistoricalOutbreakRecord` |
| Future fusion output (not yet implemented) | `RiskAssessment` |

## Consumption by later phases

- Fusion (Phase 2) will consume `LeafImageRecord`, `PestTrapRecord`, `WeatherRecord`, `CropStageRecord`, and `HistoricalOutbreakRecord` to produce a `RiskAssessment`.
- Escalation will read `RiskAssessment.confidence` and `escalation_flag`.
- Hotspot aggregation will consume `RiskAssessment` and farm geo points.
- Advisory will consume `RiskAssessment` plus explanation references.

All current data is mock / synthetic. No schema record in the current repository originates from a real sensor, API, or field capture.
