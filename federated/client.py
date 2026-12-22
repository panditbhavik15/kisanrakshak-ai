"""Federated client running the local pipeline."""

from __future__ import annotations

import yaml
from typing import Any, Dict, List

from economics.cost_model import compare
from economics.urgency import decide_tier
from federated.privacy import apply_dp_to_counts
from fusion.risk_scorer import score as fusion_score
from twin.state import FieldState
from twin.updater import FieldStateUpdater
from uncertainty import load_config as load_ucfg
from uncertainty.budget import ReviewBudget
from uncertainty.calibration import TemperatureScaler
from uncertainty.gate import EscalationGate

TIERS = ["Monitor", "Scout", "Treat-now", "Escalate"]


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    if int(cfg.get("n_clients", 1)) <= 0:
        raise ValueError("n_clients must be > 0")
    if int(cfg.get("n_rounds", 1)) <= 0:
        raise ValueError("n_rounds must be > 0")
    if float((cfg.get("dp", {}) or {}).get("epsilon", 1.0)) <= 0:
        raise ValueError("epsilon must be > 0")
    return cfg


class FederatedClient:
    def __init__(self, client_id: str, config_path: str = "federated/config.yaml") -> None:
        self.client_id = client_id
        self.config = load_config(config_path)

    def run_local_pipeline(self, timesteps: List[dict]) -> Dict[str, Any]:
        ucfg = load_ucfg("uncertainty/config.yaml")
        budget_cfg = ucfg.get("budget", {}) or {}
        budget = ReviewBudget(
            window_size=int(budget_cfg.get("window_size", 100)),
            max_reviews_per_window=int(budget_cfg.get("max_reviews_per_window", 20)),
        )
        gate = EscalationGate(threshold=0.6, budget=budget, policy=ucfg.get("policy", "degrade"))
        updater = FieldStateUpdater(config_path="twin/config.yaml")
        updater.weather_window_size = 5
        state = FieldState(field_id="field-1", crop="tomato", crop_stage="vegetative",
                          geo={"lat": 19.99, "lon": 73.85}, source="mock")

        assessments = [
            fusion_score(ts.get("records", {}), config_path="fusion/config.yaml")
            for ts in timesteps
        ]
        labels = [bool(ts.get("synthetic_truth", False)) for ts in timesteps]
        scaler = TemperatureScaler()
        scaler.fit([a.confidence for a in assessments], labels)

        tier_counts = {t: 0 for t in TIERS}
        escalation_count = 0
        for i, (ts, a) in enumerate(zip(timesteps, assessments)):
            cal = scaler.transform(a.confidence)
            dec = gate.decide(a.assessment_id, a.confidence, cal,
                              incoming_escalation_flag=bool(a.escalation_flag),
                              timestep_index=i)
            for rec in (ts.get("records", {}) or {}).values():
                state = updater.update(state, rec)
            cc = compare(a.risk_score, state.crop_stage, area_hectares=1.0,
                         config_path="economics/config.yaml")
            ud = decide_tier(a, cc, escalation_decision=dec, crop_stage=state.crop_stage,
                             config_path="economics/config.yaml")
            tier_counts[ud.urgency_tier] = tier_counts.get(ud.urgency_tier, 0) + 1
            escalation_count += int(dec.escalate)

        counts = {t: tier_counts.get(t, 0) for t in TIERS}
        counts["escalation_count"] = escalation_count
        counts["total_decisions"] = len(timesteps)

        dp_cfg = self.config.get("dp", {}) or {}
        dp_enabled = bool(dp_cfg.get("enabled", False))
        epsilon = float(dp_cfg.get("epsilon", 1.0))
        if dp_enabled:
            noisy = apply_dp_to_counts(counts, epsilon, int(dp_cfg.get("seed", 42)))
            counts = {k: max(0, int(round(noisy.get(k, v)))) for k, v in counts.items()}

        return {
            "schema_version": "1.0.0",
            "client_id": self.client_id,
            "round_id": "",
            "urgency_counts": [{"tier": t, "count": counts[t]} for t in TIERS],
            "escalation_count": counts["escalation_count"],
            "total_decisions": counts["total_decisions"],
            "dp_epsilon": epsilon if dp_enabled else 0.0,
            "dp_noise_applied": dp_enabled,
        }
