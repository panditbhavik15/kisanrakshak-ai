"""Decision urgency layer for Phase 5.

Deterministic tier rules (priority order):
  (a) escalation_decision.escalate is True -> "Escalate", reason "uncertainty_escalation"
  (b) risk_score >= treat threshold -> "Treat-now", reason "risk_above_treat_threshold"
  (c) net_benefit_of_action_inr > 0 -> "Scout", reason "positive_net_benefit_but_below_treat_threshold"
  (d) risk_score >= monitor threshold -> "Monitor", reason "risk_between_monitor_and_scout"
  (e) else -> "Monitor", reason "risk_below_monitor_threshold"
"""

import os
from dataclasses import dataclass
from typing import Any, Literal, Optional

from . import provenance
from .cost_model import CostComparison


VALID_REASONS = {
    "uncertainty_escalation",
    "risk_above_treat_threshold",
    "positive_net_benefit_but_below_treat_threshold",
    "risk_between_monitor_and_scout",
    "risk_below_monitor_threshold",
}


@dataclass
class UrgencyDecision:
    assessment_id: str
    urgency_tier: Literal["Monitor", "Scout", "Treat-now", "Escalate"]
    tier_reason: str
    cost_comparison: CostComparison
    escalated_from_uncertainty: bool
    source: Literal["real", "mock"]


def _load(config_path: str):
    cfg = provenance.load_config(config_path)
    pp = provenance.provenance_path_for(config_path)
    prov = provenance.load_provenance(pp)
    provenance.check_provenance(cfg, prov)
    return cfg


def _thresholds(cfg: dict) -> dict:
    return cfg.get("urgency_tier_thresholds", {}) or {}


def decide_tier(assessment: Any,
                cost_comparison: CostComparison,
                escalation_decision: Any = None,
                crop_stage: Optional[str] = None,
                config_path: str = "economics/config.yaml") -> UrgencyDecision:
    cfg = _load(config_path)
    thr = _thresholds(cfg)
    monitor_t = float(thr.get("monitor", 0.30))
    scout_t = float(thr.get("scout", 0.50))
    treat_t = float(thr.get("treat", 0.75))

    aid = getattr(assessment, "assessment_id", None)
    if aid is None and isinstance(assessment, dict):
        aid = assessment.get("assessment_id")
    risk_score = getattr(assessment, "risk_score", None)
    if risk_score is None and isinstance(assessment, dict):
        risk_score = assessment.get("risk_score", 0.0)
    risk_score = float(risk_score or 0.0)

    src = getattr(assessment, "source", "mock")
    if src not in ("real", "mock"):
        src = "mock"

    escalated = False
    if escalation_decision is not None:
        esc = getattr(escalation_decision, "escalate", None)
        if esc is None and isinstance(escalation_decision, dict):
            esc = escalation_decision.get("escalate", False)
        escalated = bool(esc)

    if escalated:
        tier = "Escalate"
        reason = "uncertainty_escalation"
    elif risk_score >= treat_t:
        tier = "Treat-now"
        reason = "risk_above_treat_threshold"
    elif cost_comparison.net_benefit_of_action_inr > 0:
        tier = "Scout"
        reason = "positive_net_benefit_but_below_treat_threshold"
    elif risk_score >= monitor_t:
        tier = "Monitor"
        reason = "risk_between_monitor_and_scout"
    else:
        tier = "Monitor"
        reason = "risk_below_monitor_threshold"

    return UrgencyDecision(
        assessment_id=str(aid),
        urgency_tier=tier,
        tier_reason=reason,
        cost_comparison=cost_comparison,
        escalated_from_uncertainty=escalated,
        source=src,
    )