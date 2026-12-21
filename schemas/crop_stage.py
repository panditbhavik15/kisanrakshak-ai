"""Data contract for a crop stage record."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from .common import GeoPoint


class CropStageRecord(BaseModel):
    """Crop stage at a location. Source may be real or mock."""

    record_id: str = Field(..., description="Unique record identifier.")
    crop: str = Field(..., description="Crop name.")
    stage: str = Field(..., description="Growth stage, e.g. sowing, vegetative, flowering, maturity.")
    sowing_date: date = Field(..., description="Sowing date.")
    geo: GeoPoint = Field(..., description="Location.")
    source: Literal["real", "mock"] = Field(..., description="Whether the record is real or mock.")
