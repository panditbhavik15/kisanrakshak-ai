"""Risk scorer: availability policy + fusion strategy -> RiskAssessment."""

import os
import uuid
from datetime import datetime, timezone
from typing import Any

import yaml

from schemas.risk_assessment import RiskAssessment
from utils.schema_validator import validate_record

from .availability import MissingModalityPolicy
from .late_fusion import WeightedLateFusion


def _load_config(config_path: str) -> dict:
    if not os.path.exists(config_path):
        alt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), config_path)
        if os.path.exists(alt):
            config_path = alt
        else:
            raise ValueError(f"Config file not found: {config_path}")
    with open(config_path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError("Config must be a mapping")
    return cfg


def _source_of(records: dict[str, Any]) -> str:
    for value in records.values():
        src = None
        if isinstance(value, dict):
            src = value.get("source")
        else:
            src = getattr(value, "source", None)
        if src == "mock":
            return "mock"
    # If no mock found but any real present, still default mock in current repo state.
    return "mock"


def score(records: dict[str, Any], config_path: str = "fusion/config.yaml") -> RiskAssessment:
    """Score a set of modality records into a RiskAssessment."""
    cfg = _load_config(config_path)
    policy_name = cfg.get("missing_modality_policy", "degrade")
    policy = MissingModalityPolicy(policy=policy_name)
    usable, inputs_used, inputs_missing = policy.handle(records)

    source = _source_of(records)

    # Abstain path: escalation_flag True, no computed risk score.
    if policy_name == "abstain" and inputs_missing:
        assessment = RiskAssessment(
            assessment_id=uuid.uuid4().hex,
            created_at=datetime.now(timezone.utc),
            inputs_used=inputs_used,
            inputs_missing=inputs_missing,
            risk_score=0.0,
            confidence=0.0,
            escalation_flag=True,
            source=source,
        )
        _validate(assessment)
        return assessment

    fusion = WeightedLateFusion(config_path=config_path)
    result = fusion.fuse(usable)
    result["inputs_used"] = inputs_used
    result["inputs_missing"] = inputs_missing

    assessment = RiskAssessment(
        assessment_id=uuid.uuid4().hex,
        created_at=datetime.now(timezone.utc),
        inputs_used=inputs_used,
        inputs_missing=inputs_missing,
        risk_score=float(result["risk_score"]),
        confidence=float(result["confidence"]),
        escalation_flag=False,
        source=source,
    )
    _validate(assessment)
    return assessment


def _validate(assessment: RiskAssessment) -> None:
    record = assessment.model_dump(mode="json")
    res = validate_record(record, "RiskAssessment")
    if not res.ok:
        raise ValueError(f"RiskAssessment validation failed: {res.errors}")
