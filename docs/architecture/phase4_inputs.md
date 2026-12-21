# Phase 4 inputs

- RiskAssessment: assessment_id, created_at, inputs_used, inputs_missing, risk_score, confidence, escalation_flag, explanation_ref, source.
- WeatherRecord: record_id, observed_at, geo, temperature_c, humidity_pct, rainfall_mm, wind_mps, leaf_wetness_min, source.
- CropStageRecord: record_id, crop, stage, sowing_date, geo, source.
- GeoPoint: lat, lon.
- Fusion weights and confidence floor: read from fusion/config.yaml (not modified).
- Uncertainty threshold and budget: read from uncertainty/config.yaml (not modified).
- Schema version: 1.0.0.
- Phase 3 audit log: not persisted across runs (in-memory). Phase 4 skips escalation if gate not importable; here it is importable.
