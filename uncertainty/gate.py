"""Escalation gate with calibrated confidence and budget."""

from dataclasses import dataclass, field
from typing import Any

from .budget import ReviewBudget


@dataclass
class EscalationDecision:
    assessment_id: str
    raw_confidence: float
    calibrated_confidence: float
    threshold: float
    budget_state_before: dict
    budget_state_after: dict
    escalate: bool
    reason: str


class EscalationGate:
    """Decides whether to escalate an assessment to an expert.

    reason in {abstain_policy, low_confidence, budget_exhausted, ok}.
    Priority: if incoming assessment already has escalation_flag=True (Phase 2
    abstain policy), escalate regardless of budget -> reason "abstain_policy".
    """

    def __init__(self, threshold: float, budget: ReviewBudget, policy: str = "degrade"):
        self.threshold = float(threshold)
        self.budget = budget
        self.policy = policy

    def decide(self, assessment_id, raw_confidence, calibrated_confidence,
              incoming_escalation_flag: bool = False, timestep_index: int = 0) -> EscalationDecision:
        self.budget.reset_window_if_needed(timestep_index)
        before = self.budget.state()
        raw = float(raw_confidence)
        cal = float(calibrated_confidence)

        if incoming_escalation_flag:
            granted, after = self.budget.try_consume(cal)
            return EscalationDecision(
                assessment_id=assessment_id,
                raw_confidence=raw,
                calibrated_confidence=cal,
                threshold=self.threshold,
                budget_state_before=before,
                budget_state_after=after,
                escalate=True,
                reason="abstain_policy",
            )

        if cal >= self.threshold:
            after = self.budget.state()
            return EscalationDecision(
                assessment_id=assessment_id,
                raw_confidence=raw,
                calibrated_confidence=cal,
                threshold=self.threshold,
                budget_state_before=before,
                budget_state_after=after,
                escalate=False,
                reason="ok",
            )

        # low confidence: try budget
        granted, after = self.budget.try_consume(cal)
        if granted:
            return EscalationDecision(
                assessment_id=assessment_id,
                raw_confidence=raw,
                calibrated_confidence=cal,
                threshold=self.threshold,
                budget_state_before=before,
                budget_state_after=after,
                escalate=True,
                reason="low_confidence",
            )
        return EscalationDecision(
            assessment_id=assessment_id,
            raw_confidence=raw,
            calibrated_confidence=cal,
            threshold=self.threshold,
            budget_state_before=before,
            budget_state_after=after,
            escalate=False,
            reason="budget_exhausted",
        )
