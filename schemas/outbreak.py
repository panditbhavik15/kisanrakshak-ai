"""Data contract for a historical outbreak record."""

from datetime import date
from typing import Literal, Tuple

from pydantic import BaseModel, Field


class HistoricalOutbreakRecord(BaseModel):
    """A historical disease or pest outbreak in a region. Source may be real or mock."""

    record_id: str = Field(..., description="Unique record identifier.")
    region: str = Field(..., description="Region name.")
    disease_or_pest: str = Field(..., description="Disease or pest name.")
    date_range: Tuple[date, date] = Field(..., description="Start and end date of the outbreak.")
    severity: Literal["low", "medium", "high"] = Field(..., description="Severity level.")
    source: Literal["real", "mock"] = Field(..., description="Whether the record is real or mock.")
