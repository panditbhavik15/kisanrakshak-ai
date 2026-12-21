# Phase 2 inputs

## Schema classes and field names (from schemas/)

### GeoPoint (schemas/common.py)
- lat: float (required, -90..90)
- lon: float (required, -180..180)

### LeafImageRecord (schemas/leaf_image.py)
- record_id: str (required)
- image_ref: str (required)
- crop: str (required)
- captured_at: datetime (required, ISO8601)
- geo: GeoPoint (required)
- device_id: str (required)
- source: Literal["real","mock"] (required)
- crop_stage: str | None (optional)
- notes: str | None (optional)

### PestTrapRecord (schemas/pest_trap.py)
- record_id: str (required)
- trap_id: str (required)
- counts_by_species: dict[str, int] (required, may be empty)
- captured_at: datetime (required, ISO8601)
- geo: GeoPoint (required)
- image_ref: str | None (optional)
- source: Literal["real","mock"] (required)

### WeatherRecord (schemas/weather.py)
- record_id: str (required)
- observed_at: datetime (required, ISO8601)
- geo: GeoPoint (required)
- temperature_c: float (required)
- humidity_pct: float (required, 0-100)
- rainfall_mm: float | None (optional)
- wind_mps: float | None (optional)
- leaf_wetness_min: float | None (optional)
- source: Literal["real","mock"] (required)

### CropStageRecord (schemas/crop_stage.py)
- record_id: str (required)
- crop: str (required)
- stage: str (required)
- sowing_date: date (required)
- geo: GeoPoint (required)
- source: Literal["real","mock"] (required)

### HistoricalOutbreakRecord (schemas/outbreak.py)
- record_id: str (required)
- region: str (required)
- disease_or_pest: str (required)
- date_range: tuple[date, date] (required)
- severity: Literal["low","medium","high"] (required)
- source: Literal["real","mock"] (required)

### RiskAssessment (schemas/risk_assessment.py)
- assessment_id: str (required)
- created_at: datetime (required, ISO8601)
- inputs_used: list[str] (required)
- inputs_missing: list[str] (required)
- risk_score: float (required, 0.0-1.0, ILLUSTRATIVE if mock)
- confidence: float (required, 0.0-1.0, ILLUSTRATIVE if mock)
- escalation_flag: bool (required)
- explanation_ref: str | None (optional)
- source: Literal["real","mock"] (required)

## Existing inference entry points

There is no real ML inference function in this repository. Disease detection is simulated in
src/pages/DiseaseDetection.tsx, which returns the constant simulatedDetection from
src/data/mock.ts after a timed setTimeout delay. Pest detection is simulated in
src/pages/PestDetection.tsx using simulatedPestResult from src/data/mock.ts.
The fusion layer does not modify these. It consumes mock-derived per-modality scores.

## Modality status

- leaf_image: MOCK
- pest_trap: MOCK
- weather: MOCK
- crop_stage: MOCK
- outbreak: MOCK
