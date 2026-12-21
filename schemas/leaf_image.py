"""Data contract for a leaf image record."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

from .common import GeoPoint


class LeafImageRecord(BaseModel):
    """A single captured leaf image and its capture metadata. Source may be real or mock."""

    record_id: str = Field(..., description="Unique record identifier.")
    image_ref: str = Field(..., description="Path or URI to the image; no raw bytes.")
    crop: str = Field(..., description="Crop name.")
    captured_at: datetime = Field(..., description="Capture time, ISO8601.")
    geo: GeoPoint = Field(..., description="Capture location.")
    device_id: str = Field(..., description="Capturing device identifier.")
    source: Literal["real", "mock"] = Field(..., description="Whether the record is real or mock.")
    crop_stage: Optional[str] = Field(default=None, description="Optional crop stage at capture.")
    notes: Optional[str] = Field(default=None, description="Optional free-text notes.")
