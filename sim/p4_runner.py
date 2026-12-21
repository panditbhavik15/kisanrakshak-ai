"""CLI runner for Phase 4 digital-twin / causal scenarios."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import Counter
from dataclasses import asdict

from fusion.risk_scorer import score
from sim.scenario import load_scenario
from twin.state import FieldState
from twin.updater import FieldStateUpdater
from twin.causal_graph import CausalGraph
from twin.explainer import CausalExplainer


def _state_to_dict(state: FieldState) -> dict:
    geo = state.geo
    if hasattr(geo, "model_dump"):
        geo = geo.model_dump()
    elif hasattr(geo, "dict"):
        geo = geo.dict()
    return {
        "field_id": state.field_id,
        "geo": geo,
        "crop": state.crop,
        "crop_stage": state.crop_stage,
        "state_timestamp": state.state_timestamp,
        "weather_window": state.weather_window,
        "disease_pressure": state.disease_pressure,
        "soil_moisture_proxy": state.soil_moisture_proxy,
        "last_risk_assessment_id": state.last_risk_assessment_id,
        "source": state.source,
    }


def _try_phase3_gate():
    try:
        from uncertainty.gate import EscalationGate
        from uncertainty.budget import ReviewBudget
        from uncertainty import load_config
        return EscalationGate, ReviewBudget, load_config
    except Exception:
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a Phase 4 twin/causal scenario.")
    parser.add_argument("--scenario", required=True, help="Scenario name.")
    parser.add_argument("--out", required=True, help="Output directory.")
    parser.add_argument("--weather-window", type=int, default=5, dest="weather_window",
                        help="Weather window size.")
    parser.add_argument("--rules-path", default="twin/rules.yaml", dest="rules_path",
                        help="Path to rules yaml.")
    parser.add_argument("--fusion-config", default="fusion/config.yaml", dest="fusion_config")
    args = parser.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)

    try:
        scenario = load_scenario(args.scenario)
    except Exception as e:
        print(f"Scenario load/validation failed: {e}", file=sys.stderr)
        return 1

    try:
        graph = CausalGraph(args.rules_path)
    except Exception as e:
        print(f"Rule config validation failed: {e}", file=sys.stderr)
        return 1

    explainer = CausalExplainer(graph)
    updater = FieldStateUpdater(weather_window_size=args.weather_window)

    # phase3 gate optional
    phase3 = _try_phase3_gate()
    gate = None
    if phase3 is not None:
        EscalationGate, ReviewBudget, load_config = phase3
        try:
            cfg = load_config("uncertainty/config.yaml")
            threshold = float(cfg.get("threshold", 0.75))
            budget_cfg = cfg.get("budget", {}) or {}
            window = int(budget_cfg.get("window_size", 100))
            max_reviews = int(budget_cfg.get("max_reviews_per_window", 20))
            budget = ReviewBudget(window_size=window, max_reviews_per_window=max_reviews)
            gate = EscalationGate(threshold=threshold, budget=budget,
                                 policy=cfg.get("policy", "degrade"))
        except Exception:
            gate = None

    rows = []
    snapshots = []
    state = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                      geo={"lat": 19.99, "lon": 73.85}, source="mock")

    for ts in scenario.timesteps:
        records = ts.get("records", {}) or {}
        # validate schema already done in load_scenario
        try:
            assessment = score(records, config_path=args.fusion_config)
        except Exception as e:
            print(f"Fusion score failed: {e}", file=sys.stderr)
            return 1

        # update state
        new_records = {
            "weather": records.get("weather"),
            "crop_stage": records.get("crop_stage"),
            "risk_assessment": assessment,
            "outbreak": records.get("outbreak"),
        }
        state = updater.update(state, new_records)

        explanation = explainer.explain(assessment, state)

        rule_ids_fired = [f["rule_id"] for f in explanation.ranked_factors]
        top_factor = explanation.ranked_factors[0]["factor"] if explanation.ranked_factors else ""
        top_contrib = (explanation.ranked_factors[0]["contribution"]
                       if explanation.ranked_factors else 0.0)
        narrative_excerpt = explanation.narrative[:120]

        rows.append({
            "assessment_id": assessment.assessment_id,
            "rule_ids_fired": ";".join(rule_ids_fired),
            "top_factor": top_factor,
            "top_contribution": top_contrib,
            "narrative_excerpt": narrative_excerpt,
            "narrative": explanation.narrative,
        })
        snapshots.append(_state_to_dict(state))

    # write explanations.csv
    csv_path = os.path.join(args.out, "explanations.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["assessment_id", "rule_ids_fired", "top_factor",
                        "top_contribution", "narrative_excerpt"])
        for r in rows:
            writer.writerow([r["assessment_id"], r["rule_ids_fired"], r["top_factor"],
                            r["top_contribution"], r["narrative_excerpt"]])

    # explanations.json
    json_path = os.path.join(args.out, "explanations.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "NOTE": "illustrative, synthetic",
                "scenario": scenario.name,
                "metadata": {"timestep_count": len(rows),
                             "weather_window": args.weather_window,
                             "rules_path": args.rules_path},
                "explanations": [
                    {
                        "assessment_id": r["assessment_id"],
                        "rule_ids_fired": r["rule_ids_fired"].split(";") if r["rule_ids_fired"] else [],
                        "top_factor": r["top_factor"],
                        "top_contribution": r["top_contribution"],
                        "narrative": r["narrative"],
                    } for r in rows
                ],
            },
            f,
            indent=2,
            default=str,
        )

    # state_snapshots.json
    snap_path = os.path.join(args.out, "state_snapshots.json")
    with open(snap_path, "w", encoding="utf-8") as f:
        json.dump(
            {"NOTE": "illustrative, synthetic", "snapshots": snapshots},
            f,
            indent=2,
            default=str,
        )

    # summary.txt
    fired = sum(1 for r in rows if r["rule_ids_fired"])
    rule_counter = Counter()
    for r in rows:
        for rid in (r["rule_ids_fired"].split(";") if r["rule_ids_fired"] else []):
            rule_counter[rid] += 1
    zero_match_ts = [i + 1 for i, r in enumerate(rows) if not r["rule_ids_fired"]]
    top5 = rule_counter.most_common(5)
    summary_path = os.path.join(args.out, "summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"Scenario: {scenario.name} (illustrative, synthetic)\n")
        f.write(f"Timesteps: {len(rows)} (illustrative, synthetic)\n")
        f.write(f"Timesteps with >=1 rule fired: {fired} (illustrative)\n")
        f.write(f"Rule frequency counts: {dict(rule_counter)} (illustrative)\n")
        f.write(f"Top-5 rules by frequency: {top5} (illustrative)\n")
        f.write(f"Timesteps with zero matched rules: {zero_match_ts} (illustrative)\n")

    # README.txt
    readme_path = os.path.join(args.out, "README.txt")
    cmd = (f"python -m sim.p4_runner --scenario {args.scenario} --out {args.out} "
           f"--weather-window {args.weather_window} --rules-path {args.rules_path}")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(f"Reproduction command:\n{cmd}\n")

    print(f"Wrote {len(rows)} explanations to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
