"""Rule-based causal attribution graph."""

import os
from dataclasses import dataclass
from typing import Any

import yaml


@dataclass
class Rule:
    id: str
    conditions: list
    effect: str
    weight: float
    source: str
    confidence: float


class CausalGraph:
    def __init__(self, rules_path: str = "twin/rules.yaml"):
        if not os.path.exists(rules_path):
            raise ValueError(f"Rules file not found: {rules_path}")
        with open(rules_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if not isinstance(data, dict) or "rules" not in data:
            raise ValueError("Rules file must contain a 'rules' list")
        rules_list = data["rules"]
        if not isinstance(rules_list, list):
            raise ValueError("'rules' must be a list")
        self._rules = []
        for r in rules_list:
            if not isinstance(r, dict):
                raise ValueError("Each rule must be a mapping")
            if "source" not in r or not r["source"]:
                raise ValueError(f"Rule {r.get('id')} missing source field")
            self._rules.append(Rule(
                id=r["id"],
                conditions=list(r.get("conditions", [])),
                effect=r["effect"],
                weight=float(r.get("weight", 0.0)),
                source=str(r["source"]),
                confidence=float(r.get("confidence", 0.0)),
            ))

    def rules(self) -> list:
        return list(self._rules)

    def rule_by_id(self, rule_id: str) -> Rule:
        for r in self._rules:
            if r.id == rule_id:
                return r
        raise KeyError(f"Rule not found: {rule_id}")

    def effect_for(self, active_conditions: set) -> list:
        # aggregate weights per effect
        agg = {}  # effect -> (weight_sum, best_source, max_weight)
        for r in self._rules:
            if all(c in active_conditions for c in r.conditions) and r.conditions:
                if r.effect not in agg:
                    agg[r.effect] = [0.0, r.source, r.weight]
                agg[r.effect][0] += r.weight
                if r.weight > agg[r.effect][2]:
                    agg[r.effect][1] = r.source
                    agg[r.effect][2] = r.weight
        result = [(eff, vals[0], vals[1]) for eff, vals in agg.items()]
        result.sort(key=lambda x: x[1], reverse=True)
        return result
