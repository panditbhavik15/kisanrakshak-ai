"""Phase 5 evaluation sweeps (Paper P5 tables)."""

import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from economics.sensitivity import tornado_analysis, monte_carlo, break_even_sweep
from economics.urgency import decide_tier
from economics.cost_model import compare
from sim.scenario import load_scenario
from sim.p5_runner import main as run_p5  # noqa: F401
from fusion.risk_scorer import score as fusion_score
from uncertainty.calibration import TemperatureScaler
from uncertainty.gate import EscalationGate
from uncertainty.budget import ReviewBudget
from twin.state import FieldState
from twin.updater import FieldStateUpdater
from twin.explainer import Explainer

BASE_RISKS = [0.4, 0.6, 0.8]
SCENARIOS = ["p5_full_pipeline_typical", "p5_full_pipeline_escalation_heavy"]
CROP_STAGES = ["vegetative", "flowering", "fruiting"]


def _out_dir():
    d = os.path.join("eval", "outputs", "phase5", "sweeps")
    os.makedirs(d, exist_ok=True)
    return d


def tornado_sweep():
    out = _out_dir()
    rows = []
    for br in BASE_RISKS:
        for stage in ["flowering"]:  # typical mid-point crop stage
            for r in tornado_analysis(br, stage, config_path="economics/config.yaml"):
                rows.append({"base_risk": br, **r})
    path = os.path.join(out, "tornado.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "base_risk", "parameter", "low_value", "high_value",
                    "net_benefit_at_low", "net_benefit_at_high", "swing_abs"])
        for r in rows:
            w.writerow(["illustrative_synthetic", r["base_risk"], r["parameter"], r["low_value"],
                        r["high_value"], r["net_benefit_at_low"], r["net_benefit_at_high"], r["swing_abs"]])
    print(f"Wrote {len(rows)} rows to {path}")


def monte_carlo_sweep():
    out = _out_dir()
    rows = []
    for br in BASE_RISKS:
        mc = monte_carlo(br, "flowering", trials=1000, seed=42, config_path="economics/config.yaml")
        rows.append({"base_risk": br, "trials": mc["trials"], "seed": mc["seed"],
                     "mean": mc["net_benefit_mean"], "p05": mc["net_benefit_p05"],
                     "p50": mc["net_benefit_p50"], "p95": mc["net_benefit_p95"],
                     "fraction_positive": mc["fraction_positive"]})
    path = os.path.join(out, "monte_carlo.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "base_risk", "trials", "seed", "mean", "p05", "p50", "p95", "fraction_positive"])
        for r in rows:
            w.writerow(["illustrative_synthetic", r["base_risk"], r["trials"], r["seed"], r["mean"],
                        r["p05"], r["p50"], r["p95"], r["fraction_positive"]])
    print(f"Wrote {len(rows)} rows to {path}")


def break_even_sweep_all():
    out = _out_dir()
    rows = []
    stages = ["vegetative", "flowering", "fruiting"]
    scores = [round(i * 0.05, 2) for i in range(0, 21)]
    for stage in stages:
        for r in break_even_sweep(stage, scores, config_path="economics/config.yaml"):
            rows.append({"crop_stage": stage, "risk_score": r["risk_score"],
                         "net_benefit_of_action_inr": r["net_benefit_of_action_inr"]})
    path = os.path.join(out, "break_even.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source", "crop_stage", "risk_score", "net_benefit_of_action_inr"])
        for r in rows:
            w.writerow(["illustrative_synthetic", r["crop_stage"], r["risk_score"], r["net_benefit_of_action_inr"]])
    print(f"Wrote {len(rows)} rows to {path}")


def tier_threshold_sweep():
    out = _out_dir()
    rows = []
    for thr in [0.60, 0.70, 0.75, 0.80, 0.85]:
        for scen_name in SCENARIOS:
            # run pipeline with threshold
            scen = load_scenario(scen_name)
            assessments = [fusion_score(ts.get("records", {}), config_path="fusion/config.yaml") for ts in scen.timesteps]
            labels = [bool(ts.get("synthetic_truth", False)) for ts in scen.timesteps]
            scaler = TemperatureScaler()
            scaler.fit([a.confidence for a in assessments], labels)
            budget = ReviewBudget(window_size=100, max_reviews_per_window=20)
            gate = EscalationGate(threshold=thr, budget=budget, policy="degrade")
            updater = FieldStateUpdater(config_path="twin/config.yaml")
            state = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                              geo={"lat": 19.99, "lon": 73.85}, source="mock")
            tiers = []
            nbs = []
            esc_count = 0
            for i, (ts, a) in enumerate(zip(scen.timesteps, assessments)):
                cal = scaler.transform(a.confidence)
                dec = gate.decide(a.assessment_id, a.confidence, cal,
                                  incoming_escalation_flag=bool(a.escalation_flag), timestep_index=i)
                for mod, rec in (ts.get("records", {}) or {}).items():
                    state = updater.update(state, rec)
                cc = compare(a.risk_score, state.crop_stage, config_path="economics/config.yaml")
                ud = decide_tier(a, cc, escalation_decision=dec, crop_stage=state.crop_stage,
                                 config_path="economics/config.yaml")
                tiers.append(ud.urgency_tier)
                nbs.append(cc.net_benefit_of_action_inr)
                if dec.escalate:
                    esc_count += 1
            from collections import Counter
            hist = Counter(tiers)
            rows.append({
                "treat_threshold": thr,
                "scenario": scen_name,
                "Monitor": hist.get("Monitor", 0),
                "Scout": hist.get("Scout", 0),
                "Treat-now": hist.get("Treat-now", 0),
                "Escalate": hist.get("Escalate", 0),
                "mean_net_benefit": round(sum(nbs) / len(nbs), 2) if nbs else 0.0,
                "escalate_rows": esc_count,
            })
    path = os.path.join(out, "tier_threshold_sweep.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source", "treat_threshold", "scenario", "Monitor", "Scout",
                                          "Treat-now", "Escalate", "mean_net_benefit", "escalate_rows"])
        w.writeheader()
        for r in rows:
            r2 = {"source": "illustrative_synthetic", **r}
            w.writerow(r2)
    print(f"Wrote {len(rows)} rows to {path}")


def main():
    tornado_sweep()
    monte_carlo_sweep()
    break_even_sweep_all()
    tier_threshold_sweep()
    print("ALL SWEEPS DONE")


if __name__ == "__main__":
    main()