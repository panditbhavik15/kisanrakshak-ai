"""Data contract for a weather observation record."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

from .common import GeoPoint


class WeatherRecord(BaseModel):
    """A single weather observation. Source may be real or mock."""

    record_id: str = Field(..., description="Unique record identifier.")
    observed_at: datetime = Field(..., description="Observation time, ISO8601.")
    geo: GeoPoint = Field(..., description="Observation location.")
    temperature_c: float = Field(..., description="Temperature in degrees Celsius.")
    humidity_pct: float = Field(..., ge=0.0, le=100.0, description="Relative humidity, 0-100.")
    rainfall_mm: Optional[float] = Field(default=None, description="Rainfall in millimetres.")
    wind_mps: Optional[float] = Field(default=None, description="Wind speed in metres per second.")
    leaf_wetness_min: Optional[float] = Field(default=None, description="Leaf wetness duration in minutes.")
    source: Literal["real", "mock"] = Field(..., description="Whether the record is real or mock.")
