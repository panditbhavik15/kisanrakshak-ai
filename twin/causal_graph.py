"""Rule-based causal graph with citation enforcement and DAG validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import yaml


@dataclass
class CausalRule:
    rule_id: str
    antecedents: list
    consequent: str
    citation: str
    severity: Literal["low", "medium", "high"] = "medium"


@dataclass
class CausalTrace:
    rule_id: str
    matched: bool
    contribution: float
    citation: str
    severity: str


class CausalGraph:
    def __init__(self, rules_path: str):
        if not rules_path:
            raise ValueError("rules_path is required")
        try:
            with open(rules_path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except FileNotFoundError:
            raise ValueError(f"Rules file not found: {rules_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML: {e}")
        if not isinstance(data, dict) or "rules" not in data:
            raise ValueError("Rules file must contain a 'rules' list")
        rules_list = data["rules"]
        if not isinstance(rules_list, list):
            raise ValueError("'rules' must be a list")

        rules = []
        for r in rules_list:
            if not isinstance(r, dict):
                raise ValueError("Each rule must be a mapping")
            if "citation" not in r or not str(r.get("citation", "")).strip():
                raise ValueError(f"Rule {r.get('rule_id')} has empty citation")
            rule = CausalRule(
                rule_id=str(r["rule_id"]),
                antecedents=list(r.get("antecedents", [])),
                consequent=str(r["consequent"]),
                citation=str(r["citation"]).strip(),
                severity=r.get("severity", "medium"),
            )
            rules.append(rule)

        # DAG check
        self._check_dag(rules)
        self.rules_list = rules

    def _check_dag(self, rules):
        # nodes: antecedents + consequents
        adj: dict[str, set] = {}
        nodes = set()
        for r in rules:
            nodes.add(r.consequent)
            for a in r.antecedents:
                nodes.add(a)
                adj.setdefault(a, set()).add(r.consequent)
        # DFS cycle detection
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {n: WHITE for n in nodes}

        def dfs(u):
            color[u] = GRAY
            for v in adj.get(u, ()):
                if color.get(v, WHITE) == WHITE:
                    if dfs(v):
                        return True
                elif color.get(v, WHITE) == GRAY:
                    return True
            color[u] = BLACK
            return False

        for n in nodes:
            if color[n] == WHITE:
                if dfs(n):
                    raise ValueError("Cycle detected in causal rules")

    def _active_conditions(self, state) -> set:
        conds = set()
        window = getattr(state, "weather_window", None) or []
        if window:
            latest = window[-1]
            if isinstance(latest, dict):
                hum = latest.get("humidity_pct")
                temp = latest.get("temperature_c")
                lw = latest.get("leaf_wetness_min")
            else:
                hum = getattr(latest, "humidity_pct", None)
                temp = getattr(latest, "temperature_c", None)
                lw = getattr(latest, "leaf_wetness_min", None)
            if hum is not None and float(hum) >= 70:
                conds.add("high_humidity")
            if temp is not None and float(temp) >= 25:
                conds.add("high_temp")
            if lw is not None and float(lw) > 0:
                conds.add("leaf_wetness_high")
            if hum is not None and float(hum) >= 80:
                conds.add("leaf_wetness_high")
        stage = getattr(state, "crop_stage", "")
        if stage in ("flowering", "fruiting", "heading", "tillering"):
            conds.add("susceptible_stage")
        # disease pressure high
        dp = getattr(state, "disease_pressure", {}) or {}
        for k, v in (dp.items() if isinstance(dp, dict) else []):
            if float(v) >= 0.5:
                conds.add("high_disease_pressure")
        return conds

    def evaluate(self, state) -> list[CausalTrace]:
        active = self._active_conditions(state)
        traces = []
        for rule in self.rules_list:
            ants = rule.antecedents or []
            matched_ants = [a for a in ants if a in active]
            if not ants:
                matched = True
                contrib = 1.0
            else:
                contrib = len(matched_ants) / len(ants)
                matched = (len(matched_ants) == len(ants))
            traces.append(CausalTrace(
                rule_id=rule.rule_id,
                matched=matched,
                contribution=float(contrib),
                citation=rule.citation,
                severity=rule.severity,
            ))
        return traces
