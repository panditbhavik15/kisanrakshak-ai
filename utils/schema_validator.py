"""Validate a record dict against a named KisanRakshak schema."""

import os
import sys
from dataclasses import dataclass, field
from typing import Any

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from pydantic import ValidationError

from schemas import (
    CropStageRecord,
    GeoPoint,
    HistoricalOutbreakRecord,
    LeafImageRecord,
    PestTrapRecord,
    RiskAssessment,
    WeatherRecord,
)

SCHEMA_VERSION = "1.0.0"


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    schema_version: str = SCHEMA_VERSION


_SCHEMAS: dict[str, Any] = {
    "leaf_image": LeafImageRecord,
    "LeafImageRecord": LeafImageRecord,
    "leaf_image.py": LeafImageRecord,
    "pest_trap": PestTrapRecord,
    "PestTrapRecord": PestTrapRecord,
    "pest_trap.py": PestTrapRecord,
    "weather": WeatherRecord,
    "WeatherRecord": WeatherRecord,
    "weather.py": WeatherRecord,
    "crop_stage": CropStageRecord,
    "CropStageRecord": CropStageRecord,
    "crop_stage.py": CropStageRecord,
    "outbreak": HistoricalOutbreakRecord,
    "historical_outbreak": HistoricalOutbreakRecord,
    "HistoricalOutbreakRecord": HistoricalOutbreakRecord,
    "outbreak.py": HistoricalOutbreakRecord,
    "risk_assessment": RiskAssessment,
    "RiskAssessment": RiskAssessment,
    "risk_assessment.py": RiskAssessment,
}


def validate_record(record: dict, schema_name: str) -> ValidationResult:
    """Validate *record* against the schema identified by *schema_name*."""
    if schema_name not in _SCHEMAS:
        return ValidationResult(
            ok=False,
            errors=[f"Unknown schema_name: {schema_name}"],
            schema_version=SCHEMA_VERSION,
        )
    model = _SCHEMAS[schema_name]
    try:
        model.model_validate(record)
        return ValidationResult(ok=True, errors=[], schema_version=SCHEMA_VERSION)
    except ValidationError as exc:
        errors = []
        for err in exc.errors():
            loc = ".".join(str(part) for part in err.get("loc", ()))
            errors.append(f"{loc}: {err.get('msg', 'invalid')}")
        return ValidationResult(ok=False, errors=errors, schema_version=SCHEMA_VERSION)


def _mock_examples() -> dict[str, dict]:
    return {
        "leaf_image": {
            "record_id": "li-1",
            "image_ref": "mock://leaf/1.jpg",
            "crop": "tomato",
            "captured_at": "2026-09-25T10:00:00",
            "geo": {"lat": 19.99, "lon": 73.85},
            "device_id": "dev-1",
            "source": "mock",
        },
        "pest_trap": {
            "record_id": "pt-1",
            "trap_id": "trap-1",
            "counts_by_species": {"whitefly": 34},
            "captured_at": "2026-09-24T09:00:00",
            "geo": {"lat": 19.99, "lon": 73.85},
            "source": "mock",
        },
        "weather": {
            "record_id": "w-1",
            "observed_at": "2026-09-25T06:00:00",
            "geo": {"lat": 19.99, "lon": 73.85},
            "temperature_c": 28.0,
            "humidity_pct": 72.0,
            "source": "mock",
        },
        "crop_stage": {
            "record_id": "cs-1",
            "crop": "tomato",
            "stage": "flowering",
            "sowing_date": "2026-07-14",
            "geo": {"lat": 19.99, "lon": 73.85},
            "source": "mock",
        },
        "outbreak": {
            "record_id": "ob-1",
            "region": "Nashik",
            "disease_or_pest": "Early Blight",
            "date_range": ["2026-09-01", "2026-09-30"],
            "severity": "high",
            "source": "mock",
        },
        "risk_assessment": {
            "assessment_id": "ra-1",
            "created_at": "2026-09-25T12:00:00",
            "inputs_used": ["leaf_image", "weather"],
            "inputs_missing": ["pest_trap"],
            "risk_score": 0.68,
            "confidence": 0.78,
            "escalation_flag": False,
            "source": "mock",
        },
    }


if __name__ == "__main__":
    examples = _mock_examples()
    all_pass = True
    for name, record in examples.items():
        result = validate_record(record, name)
        status = "PASS" if result.ok else "FAIL"
        if not result.ok:
            all_pass = False
        print(f"{name}: {status}")
        if not result.ok:
            for err in result.errors:
                print(f"  - {err}")
    sys.exit(0 if all_pass else 1)
