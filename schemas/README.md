# KisanRakshak data contracts

Schemas define the data contracts for the six agricultural modalities and the risk assessment. They are produced by future ingestion/adapters and consumed by fusion, escalation, and advisory phases.

- `GeoPoint`: shared geographic point (lat, lon).
- `LeafImageRecord` (`leaf_image.py`): leaf image capture metadata. Produced by image ingestion; consumed by disease detection and fusion.
- `PestTrapRecord` (`pest_trap.py`): pest-trap counts. Produced by trap ingestion; consumed by pest detection and fusion.
- `WeatherRecord` (`weather.py`): weather observation. Produced by weather ingestion; consumed by risk prediction.
- `CropStageRecord` (`crop_stage.py`): crop stage. Produced by farm registration; consumed by risk prediction.
- `HistoricalOutbreakRecord` (`outbreak.py`): historical outbreak. Produced by outbreak data ingestion; consumed by risk prediction and hotspots.
- `RiskAssessment` (`risk_assessment.py`): combined risk result. Produced by fusion (future); consumed by escalation, hotspot, and advisory.

## Field tables

### GeoPoint

| field | type | required/optional | notes |
|---|---|---|---|
| lat | float | required | -90..90 |
| lon | float | required | -180..180 |

### LeafImageRecord

| field | type | required/optional | notes |
|---|---|---|---|
| record_id | str | required | unique |
| image_ref | str | required | path or URI, no raw bytes |
| crop | str | required | |
| captured_at | datetime | required | ISO8601 |
| geo | GeoPoint | required | |
| device_id | str | required | |
| source | Literal["real","mock"] | required | |
| crop_stage | str or None | optional | |
| notes | str or None | optional | |

### PestTrapRecord

| field | type | required/optional | notes |
|---|---|---|---|
| record_id | str | required | unique |
| trap_id | str | required | |
| counts_by_species | dict[str,int] | required | may be empty |
| captured_at | datetime | required | ISO8601 |
| geo | GeoPoint | required | |
| image_ref | str or None | optional | |
| source | Literal["real","mock"] | required | |

### WeatherRecord

| field | type | required/optional | notes |
|---|---|---|---|
| record_id | str | required | unique |
| observed_at | datetime | required | ISO8601 |
| geo | GeoPoint | required | |
| temperature_c | float | required | |
| humidity_pct | float | required | 0-100 |
| rainfall_mm | float or None | optional | |
| wind_mps | float or None | optional | |
| leaf_wetness_min | float or None | optional | minutes |
| source | Literal["real","mock"] | required | |

### CropStageRecord

| field | type | required/optional | notes |
|---|---|---|---|
| record_id | str | required | unique |
| crop | str | required | |
| stage | str | required | e.g. sowing, vegetative, flowering, maturity |
| sowing_date | date | required | |
| geo | GeoPoint | required | |
| source | Literal["real","mock"] | required | |

### HistoricalOutbreakRecord

| field | type | required/optional | notes |
|---|---|---|---|
| record_id | str | required | unique |
| region | str | required | |
| disease_or_pest | str | required | |
| date_range | tuple[date,date] | required | |
| severity | Literal["low","medium","high"] | required | |
| source | Literal["real","mock"] | required | |

### RiskAssessment

| field | type | required/optional | notes |
|---|---|---|---|
| assessment_id | str | required | unique |
| created_at | datetime | required | ISO8601 |
| inputs_used | list[str] | required | modality names actually used |
| inputs_missing | list[str] | required | modality names expected but absent |
| risk_score | float | required | 0.0-1.0, ILLUSTRATIVE if mock |
| confidence | float | required | 0.0-1.0, ILLUSTRATIVE if mock |
| escalation_flag | bool | required | |
| explanation_ref | str or None | optional | pointer to explanation record |
| source | Literal["real","mock"] | required | |

## Versioning

Current schema version: 1.0.0 (see `VERSION`).
