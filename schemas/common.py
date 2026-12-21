"""Shared types used by all KisanRakshak data-contract schemas."""

from pydantic import BaseModel, Field


class GeoPoint(BaseModel):
    """Geographic point. Both fields are REQUIRED."""

    lat: float = Field(..., ge=-90.0, le=90.0, description="Latitude in degrees.")
    lon: float = Field(..., ge=-180.0, le=180.0, description="Longitude in degrees.")
