"""Deterministic causal explanation. No LLM calls."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass
class ExplanationRecord:
    assessment_id: str
    ranked_factors: list = field(default_factory=list)
    narrative: str = ""
    source: Literal["real", "mock"] = "mock"


class CausalExplainer:
    def __init__(self, graph):
        self.graph = graph

    def _source_of(self, assessment) -> str:
        if isinstance(assessment, dict):
            return assessment.get("source", "mock")
        return getattr(assessment, "source", "mock")

    def _assessment_id(self, assessment) -> str:
        if isinstance(assessment, dict):
            return str(assessment.get("assessment_id", ""))
        return str(getattr(assessment, "assessment_id", ""))

    def explain(self, assessment, state) -> ExplanationRecord:
        aid = self._assessment_id(assessment)
        src = self._source_of(assessment)
        if src not in ("real", "mock"):
            src = "mock"

        traces = self.graph.evaluate(state)
        matched = [t for t in traces if t.matched]
        ranked = []
        for t in matched:
            # find the rule to get antecedents/consequent
            rule = None
            for r in self.graph.rules_list:
                if r.rule_id == t.rule_id:
                    rule = r
                    break
            factor = rule.consequent if rule else t.rule_id
            ranked.append({
                "factor": factor,
                "contribution": float(t.contribution),
                "citation": t.citation,
                "severity": t.severity,
                "rule_id": t.rule_id,
            })
        # sort desc by contribution, ties by rule_id
        ranked.sort(key=lambda x: (-x["contribution"], x["rule_id"]))

        if ranked:
            top = ranked[0]
            narrative = (f"Top contributing factor: {top['factor']} (rule {top['rule_id']}, "
                         f"contribution {top['contribution']:.2f}).")
        else:
            narrative = "no causal rule matched the current state; explanation unavailable"

        # forbidden tokens check (ensure absence)
        for tok in ("the model predicts", "accuracy", "precision", "predicts"):
            if tok in narrative.lower():
                narrative = narrative.replace(tok, "")

        return ExplanationRecord(
            assessment_id=aid,
            ranked_factors=ranked,
            narrative=narrative,
            source=src,
        )
