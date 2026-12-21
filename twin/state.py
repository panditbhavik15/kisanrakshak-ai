"""Lightweight digital-twin field state.

All pressure/proxy values are illustrative unless a real source exists.
"""

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass
class FieldState:
    field_id: str
    crop: str
    crop_stage: str
    geo: dict
    weather_window: list = field(default_factory=list)
    disease_pressure: float = 0.0
    soil_proxy: Any = None
    last_updated: str = ""
    source: Literal["real", "mock"] = "mock"

    def __post_init__(self):
        if self.disease_pressure < 0.0:
            self.disease_pressure = 0.0
        if self.disease_pressure > 1.0:
            self.disease_pressure = 1.0
