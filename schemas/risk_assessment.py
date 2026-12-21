"""Data contract for a risk assessment record."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class RiskAssessment(BaseModel):
    """A risk assessment result. Source may be real or mock."""

    assessment_id: str = Field(..., description="Unique assessment identifier.")
    created_at: datetime = Field(..., description="Creation time, ISO8601.")
    inputs_used: list[str] = Field(..., description="Modality names actually used.")
    inputs_missing: list[str] = Field(..., description="Modality names expected but absent.")
    # ILLUSTRATIVE: value is mock/synthetic when source is "mock".
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Risk score 0.0-1.0. ILLUSTRATIVE if mock.")
    # ILLUSTRATIVE: value is mock/synthetic when source is "mock".
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence 0.0-1.0. ILLUSTRATIVE if mock.")
    escalation_flag: bool = Field(..., description="Whether escalation to an expert is required.")
    explanation_ref: Optional[str] = Field(default=None, description="Optional pointer to an explanation record.")
    source: Literal["real", "mock"] = Field(..., description="Whether the assessment is real or mock.")
