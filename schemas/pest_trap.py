"""Data contract for a pest-trap record."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

from .common import GeoPoint


class PestTrapRecord(BaseModel):
    """A pest-trap capture with species counts. Source may be real or mock."""

    record_id: str = Field(..., description="Unique record identifier.")
    trap_id: str = Field(..., description="Trap identifier.")
    counts_by_species: dict[str, int] = Field(..., description="Species -> count; may be empty.")
    captured_at: datetime = Field(..., description="Capture time, ISO8601.")
    geo: GeoPoint = Field(..., description="Trap location.")
    image_ref: Optional[str] = Field(default=None, description="Optional path or URI to trap image.")
    source: Literal["real", "mock"] = Field(..., description="Whether the record is real or mock.")
