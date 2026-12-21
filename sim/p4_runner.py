"""CLI runner for Phase 4 twin/causal scenarios."""

import argparse
import csv
import json
import os
import sys

from fusion.risk_scorer import score
from sim.scenario import load_scenario
from uncertainty.calibration import TemperatureScaler
from uncertainty.gate import EscalationGate
from uncertainty.budget import ReviewBudget
from uncertainty.audit import AuditLog
from uncertainty import load_config as load_ucfg
from twin.state import FieldState
from twin.updater import FieldStateUpdater
from twin.explainer import Explainer
from twin import load_config as load_tcfg


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a Phase 4 twin scenario.")
    parser.add_argument("--scenario", required=True, help="Scenario name.")
    parser.add_argument("--out", required=True, help="Output directory.")
    parser.add_argument("--fusion-config", default="fusion/config.yaml")
    parser.add_argument("--uncertainty-config", default="uncertainty/config.yaml")
    parser.add_argument("--twin-config", default="twin/config.yaml")
    args = parser.parse_args(argv)

    ucfg = load_ucfg(args.uncertainty_config)
    tcfg = load_tcfg(args.twin_config)
    threshold = float(ucfg.get("threshold", 0.75))
    budget_cfg = ucfg.get("budget", {}) or {}
    window = int(budget_cfg.get("window_size", 100))
    max_reviews = int(budget_cfg.get("max_reviews_per_window", 20))

    scenario = load_scenario(args.scenario)
    os.makedirs(args.out, exist_ok=True)

    updater = FieldStateUpdater(config_path=args.twin_config)
    explainer = Explainer(config_path=args.twin_config)

    ts_scaler = TemperatureScaler()
    labels = [bool(ts.get("synthetic_truth", False)) for ts in scenario.timesteps]
    # first pass fusion to get confidences
    assessments = []
    for ts in scenario.timesteps:
        a = score(ts.get("records", {}), config_path=args.fusion_config)
        assessments.append(a)
    ts_scaler.fit([a.confidence for a in assessments], labels)

    budget = ReviewBudget(window_size=window, max_reviews_per_window=max_reviews)
    gate = EscalationGate(threshold=threshold, budget=budget, policy=ucfg.get("policy", "degrade"))
    audit = AuditLog()

    state = FieldState(field_id="field-1", crop="tomato", crop_stage="vegetative",
                      geo={"lat": 19.99, "lon": 73.85}, source="mock")

    rows = []
    explanations = []
    escalation_count = 0
    for i, (ts, a) in enumerate(zip(scenario.timesteps, assessments)):
        # Phase 3
        cal = ts_scaler.transform(a.confidence)
        dec = gate.decide(a.assessment_id, a.confidence, cal,
                          incoming_escalation_flag=bool(a.escalation_flag),
                          timestep_index=i)
        audit.append(dec)
        if dec.escalate:
            escalation_count += 1
        # twin updater: update with each record in timestep
        for mod, rec in (ts.get("records", {}) or {}).items():
            state = updater.update(state, rec)
        # explainer
        exp = explainer.explain(state, {"assessment_id": a.assessment_id, "risk_score": a.risk_score})
        explanations.append({
            "assessment_id": exp.assessment_id,
            "top_factors": exp.top_factors,
            "narrative": exp.narrative,
            "narrative_template_id": exp.narrative_template_id,
            "source_note": exp.source_note,
        })
        # active conditions
        active = updater._active_conditions(state)
        top_effect = exp.top_factors[0]["effect"] if exp.top_factors else "none"
        rows.append({
            "field_id": state.field_id,
            "stage": state.crop_stage,
            "pressure": state.disease_pressure,
            "active_conditions": ";".join(sorted(active)),
            "top_effect": top_effect,
        })

    # twin_state.csv
    csv_path = os.path.join(args.out, "twin_state.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["field_id", "stage", "pressure", "active_conditions", "top_effect"])
        for r in rows:
            w.writerow([r["field_id"], r["stage"], r["pressure"],
                        r["active_conditions"], r["top_effect"]])

    # explanations.json
    json_path = os.path.join(args.out, "explanations.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"NOTE": "illustrative, synthetic", "explanations": explanations},
                  f, indent=2, default=str)

    # audit.jsonl
    audit.write_jsonl(os.path.join(args.out, "audit.jsonl"))

    # summary.txt
    pressures = [r["pressure"] for r in rows]
    from collections import Counter
    rule_acts = sum(1 for r in rows if r["active_conditions"])
    top_dist = Counter(r["top_effect"] for r in rows)
    summary_path = os.path.join(args.out, "summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"Scenario: {scenario.name}\n")
        f.write(f"Timesteps: {len(rows)} (illustrative, synthetic)\n")
        f.write(f"Pressure min/mean/max: {min(pressures):.4f} / {sum(pressures)/len(pressures):.4f} / {max(pressures):.4f} (illustrative)\n")
        f.write(f"Rule activations (timesteps with active conditions): {rule_acts} (illustrative)\n")
        f.write(f"Top effect distribution: {dict(top_dist)} (illustrative)\n")
        f.write(f"Escalation count (Phase 3): {escalation_count} (illustrative)\n")

    readme_path = os.path.join(args.out, "README.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(f"Reproduction command:\npython -m sim.p4_runner --scenario {args.scenario} --out {args.out}\n")

    print(f"Wrote {len(rows)} timesteps to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
