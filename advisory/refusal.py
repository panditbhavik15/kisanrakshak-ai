"""Refusal policy for the advisory generator."""

from __future__ import annotations

from typing import Any, Tuple


class RefusalPolicy:
    def __init__(self, min_retrieval_score: float, allowed_urgency_tiers: list[str]) -> None:
        self.min_retrieval_score = float(min_retrieval_score)
        self.allowed_urgency_tiers = list(allowed_urgency_tiers)

    def _escalated(self, urgency_decision: Any) -> bool:
        if urgency_decision is None:
            return False
        if isinstance(urgency_decision, dict):
            if urgency_decision.get("escalated_from_uncertainty"):
                return True
            if urgency_decision.get("escalate"):
                return True
            ed = urgency_decision.get("escalation_decision")
        else:
            if getattr(urgency_decision, "escalated_from_uncertainty", False):
                return True
            if getattr(urgency_decision, "escalate", False):
                return True
            ed = getattr(urgency_decision, "escalation_decision", None)
        if ed is not None:
            esc = ed.get("escalate") if isinstance(ed, dict) else getattr(ed, "escalate", False)
            return bool(esc)
        return False

    def _tier(self, urgency_decision: Any) -> str:
        if urgency_decision is None:
            return ""
        if isinstance(urgency_decision, dict):
            return str(urgency_decision.get("urgency_tier", ""))
        return str(getattr(urgency_decision, "urgency_tier", ""))

    def should_refuse(self, query: str, results: list, urgency_decision: Any) -> Tuple[bool, str]:
        if not results:
            return True, "no_kb_match"
        top_score = float(results[0].get("score", 0.0)) if isinstance(results[0], dict) else 0.0
        if top_score < self.min_retrieval_score:
            return True, "low_retrieval_score"
        tier = self._tier(urgency_decision)
        covered_tiers = {r.get("entry", {}).get("urgency_tier") if isinstance(r, dict) else None for r in results}
        if tier and tier not in covered_tiers:
            if self._escalated(urgency_decision):
                # if no Treat-now/Escalate entry available
                if not (covered_tiers & {"Treat-now", "Escalate"}):
                    return True, "escalation_required"
            if tier not in self.allowed_urgency_tiers:
                return True, "tier_not_covered"
            # tier not covered by retrieved entries
            if tier not in covered_tiers:
                return True, "tier_not_covered"
        if self._escalated(urgency_decision):
            if not (covered_tiers & {"Treat-now", "Escalate"}):
                return True, "escalation_required"
        return False, ""
