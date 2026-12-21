"""Lightweight digital-twin field state.

FieldState is a lightweight, derived view of already-ingested records. It is
NOT a physics-based digital twin. Values marked ILLUSTRATIVE are derived from
mock data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal, Optional

try:
    from schemas.common import GeoPoint
except Exception:  # pragma: no cover
    GeoPoint = None  # type: ignore


@dataclass
class FieldState:
    field_id: str
    geo: Any = None
    crop: str = ""
    crop_stage: str = ""
    state_timestamp: str = ""
    weather_window: list = field(default_factory=list)
    disease_pressure: dict = field(default_factory=dict)
    soil_moisture_proxy: Optional[float] = None
    last_risk_assessment_id: Optional[str] = None
    source: Literal["real", "mock"] = "mock"

    def __post_init__(self):
        if isinstance(self.geo, dict) and GeoPoint is not None:
            try:
                self.geo = GeoPoint(**self.geo)
            except Exception:
                pass
        if not self.state_timestamp:
            self.state_timestamp = datetime.now(timezone.utc).isoformat()
