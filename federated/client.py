"""Federated client running the local pipeline."""

from __future__ import annotations

import os
import yaml
from typing import Any, Dict, List

from fusion.risk_scorer import score as fusion_score
from sim.scenario import load_scenario
from uncertainty.calibration import TemperatureScaler
from uncertainty.calibration import TemperatureScaler
from uncertainty.gate import EscalationGate
from uncertainty.budget import ReviewBudget
from uncertainty import load_config as load_ucfg
from twin.state import FieldState
from twin.updater import FieldStateUpdater
from twin.explainer import Explainer
from twin import load_config as load_tcfg
from economics.cost_model import compare
from economics.urgency import decide_tier
from federated.privacy import apply_dp_to_counts

TIERS = ["Monitor", "Scout", "Treat-now", "Escalate"]


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    # validation
    n_clients = cfg.get("n_clients", 1)
    n_rounds = cfg.get("n_rounds", 1)
    dp = cfg.get("dp", {}) or {}
    eps = dp.get("epsilon", 1.0)
    if n_clients is not None and int(n_clients) <= 0:
        raise ValueError("n_clients must be > 0")
    if n_rounds is not None and int(n_rounds) <= 0:
        raise ValueError("n_rounds must be > 0")
    if eps is not None and float(eps) <= 0:
        raise ValueError("epsilon must be > 0")
    return cfg


class FederatedClient:
    def __init__(self, client_id: str, config_path: str = "federated/config.yaml") -> None:
        self.client_id = client_id
        self.config = load_config(config_path)
        self.config_path = config_path

    def run_local_pipeline(self, timesteps: List[dict]) -> Dict[str, Any]:
        # replicate Phase 5 pipeline
        ucfg = load_ucfg("uncertainty/config.yaml")
        tcfg = load_tcfg("twin/config.yaml")
        threshold = 0.6
        budget_cfg = ucfg.get("budget", {}) or {}
        window = int(budget_cfg.get("window_size", 100))
        max_reviews = int(budget_cfg.get("max_reviews_per_window", 20))

        assessments = []
        for ts in timesteps:
            a = fusion_score(ts.get("records", {}), config_path="fusion/config.yaml")
            assessments.append(a)

        labels = [bool(ts.get("synthetic_truth", False)) for ts in timesteps]
        scaler = TemperatureScaler()
        try:
            scaler.fit([a.confidence for a in assessments], labels)
        except Exception:
            scaler.fit([a.confidence for a in assessments], [False] * len(assessments))

        budget = ReviewBudget(window_size=window, max_reviews_per_window=max_reviews)
        gate = EscalationGate(threshold=threshold, budget=budget, policy=ucfg.get("policy", "degrade"))
        updater = FieldStateUpdater(config_path="twin/config.yaml")
        updater.weather_window_size = 5
        explainer = Explainer(config_path="twin/config.yaml")

        state = FieldState(field_id="field-1", crop="tomato", crop_stage="vegetative",
                          geo={"lat": 19.99, "lon": 73.85}, source="mock")

        tier_counts = {t: 0 for t in TIERS}
        escalation_count = 0
        total = 0
        for i, (ts, a) in enumerate(zip(timesteps, assessments)):
            cal = scaler.transform(a.confidence)
            dec = gate.decide(a.assessment_id, a.confidence, cal,
                              incoming_escalation_flag=bool(a.escalation_flag),
                              timestep_index=i)
            for mod, rec in (ts.get("records", {}) or {}).items():
                state = updater.update(state, rec)
            exp = explainer.explain(state, {"assessment_id": a.assessment_id, "risk_score": a.risk_score})
            cc = compare(a.risk_score, state.crop_stage, area_hectares=1.0,
                         config_path="economics/config.yaml")
            ud = decide_tier(a, cc, escalation_decision=dec, crop_stage=state.crop_stage,
                             config_path="economics/config.yaml")
            tier_counts[ud.urgency_tier] = tier_counts.get(ud.urgency_tier, 0) + 1
            if dec.escalate:
                escalation_count += 1
            total += 1

        # urgency_counts list
        urgency_counts = [{"tier": t, "count": int(tier_counts.get(t, 0))} for t in TIERS]

        dp_cfg = self.config.get("dp", {}) or {}
        dp_enabled = bool(dp_cfg.get("enabled", False))
        epsilon = float(dp_cfg.get("epsilon", 1.0))
        sensitivity = float(dp_cfg.get("sensitivity", 1.0))
        seed = int(dp_cfg.get("seed", 42))

        counts_dict = {t: tier_counts.get(t, 0) for t in TIERS}
        counts_dict["escalation_count"] = escalation_count
        counts_dict["total_decisions"] = total

        dp_noise_applied = False
        if dp_enabled:
            noisy = apply_dp_to_counts(counts_dict, epsilon, seed)
            # map back (round counts)
            for t in TIERS:
                tier_counts[t] = max(0, int(round(noisy.get(t, tier_counts[t]))))
            escalation_count = max(0, int(round(noisy.get("escalation_count", escalation_count))))
            total = max(0, int(round(noisy.get("total_decisions", total))))
            dp_noise_applied = True
            urgency_counts = [{"tier": t, "count": int(tier_counts.get(t, 0))} for t in TIERS]

        stats = {
            "schema_version": "1.0.0",
            "client_id": self.client_id,
            "round_id": "",
            "urgency_counts": urgency_counts,
            "escalation_count": int(escalation_count),
            "total_decisions": int(total),
            "dp_epsilon": float(epsilon if dp_enabled else 0.0),
            "dp_noise_applied": bool(dp_noise_applied),
        }
        return stats
