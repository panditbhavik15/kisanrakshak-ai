"""Deterministic rule-based explanation. No LLM calls."""

import os
from dataclasses import dataclass, field
from typing import Any

from .state import FieldState
from .causal_graph import CausalGraph
from . import load_config


@dataclass
class Explanation:
    assessment_id: str
    top_factors: list = field(default_factory=list)
    narrative: str = ""
    narrative_template_id: str = "T1"
    source_note: str = "illustrative, synthetic"


class Explainer:
    def __init__(self, config_path: str = "twin/config.yaml"):
        self.config = load_config(config_path)
        rules_path = self.config.get("rules_path", "twin/rules.yaml")
        if not os.path.exists(rules_path):
            alt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rules_path)
            if os.path.exists(alt):
                rules_path = alt
        self.graph = CausalGraph(rules_path)

    def _active_conditions(self, state: FieldState) -> set:
        conds = set()
        if state.weather_window:
            latest = state.weather_window[-1]
            hum = latest.get("humidity_pct")
            if hum is not None and float(hum) >= 70:
                conds.add("high_humidity")
            temp = latest.get("temperature_c")
            if temp is not None and float(temp) >= 25:
                conds.add("warm_temp")
            lw = latest.get("leaf_wetness_min")
            if lw is not None and float(lw) > 0:
                conds.add("leaf_wetness")
            if hum is not None and float(hum) >= 80:
                conds.add("leaf_wetness")
        if state.crop_stage in ("flowering", "fruiting"):
            conds.add("susceptible_stage")
        return conds

    def explain(self, state: FieldState, risk_assessment) -> Explanation:
        aid = risk_assessment.get("assessment_id") if isinstance(risk_assessment, dict) else getattr(risk_assessment, "assessment_id", "")
        risk = risk_assessment.get("risk_score") if isinstance(risk_assessment, dict) else getattr(risk_assessment, "risk_score", 0.0)

        active = self._active_conditions(state)
        factors = []
        for r in self.graph.rules():
            if r.conditions and all(c in active for c in r.conditions):
                factors.append({
                    "condition": ", ".join(r.conditions),
                    "effect": r.effect,
                    "weight": r.weight,
                    "source": r.source,
                })
        factors.sort(key=lambda x: x["weight"], reverse=True)
        top = factors[:5]

        if top:
            cond_names = ", ".join(f["condition"] for f in top[:2])
            eff = top[0]["effect"]
            narrative = (f"Field {state.field_id} shows {eff} driven by {cond_names}. "
                         f"Risk score is {float(risk):.2f}. Expert review may be needed.")
        else:
            narrative = (f"Field {state.field_id} shows no active risk drivers. "
                         f"Risk score is {float(risk):.2f}. Continue monitoring.")
            top = [{"condition": "none", "effect": "no_matching_rules", "weight": 0.0,
                    "source": "illustrative_placeholder_pending_citation"}]

        exp = Explanation(
            assessment_id=str(aid),
            top_factors=top,
            narrative=narrative,
            narrative_template_id="T1",
            source_note="illustrative, synthetic",
        )
        return exp
