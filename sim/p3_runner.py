"""CLI runner for Phase 3 uncertainty/escalation scenarios."""

import argparse
import csv
import json
import os
import sys

from fusion.risk_scorer import score
from sim.scenario import load_scenario
from uncertainty.calibration import TemperatureScaler, expected_calibration_error
from uncertainty.gate import EscalationGate
from uncertainty.budget import ReviewBudget
from uncertainty.audit import AuditLog
from uncertainty import load_config


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a Phase 3 uncertainty scenario.")
    parser.add_argument("--scenario", required=True, help="Scenario name.")
    parser.add_argument("--out", required=True, help="Output directory.")
    parser.add_argument("--config", default="uncertainty/config.yaml", help="Uncertainty config path.")
    parser.add_argument("--fusion-config", default="fusion/config.yaml", help="Fusion config path.")
    parser.add_argument("--threshold", type=float, default=None, help="Threshold override.")
    parser.add_argument("--window", type=int, default=None, help="Window size override.")
    parser.add_argument("--max-reviews", type=int, default=None, help="Max reviews override.")
    parser.add_argument("--temperature", default="FIT", help="FIT or numeric T.")
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    threshold = args.threshold if args.threshold is not None else float(cfg.get("threshold", 0.75))
    budget_cfg = cfg.get("budget", {}) or {}
    window = args.window if args.window is not None else int(budget_cfg.get("window_size", 100))
    max_reviews = args.max_reviews if args.max_reviews is not None else int(budget_cfg.get("max_reviews_per_window", 20))

    scenario = load_scenario(args.scenario)
    os.makedirs(args.out, exist_ok=True)

    # First pass: fusion scores
    assessments = []
    labels = []
    for ts in scenario.timesteps:
        records = ts.get("records", {})
        a = score(records, config_path=args.fusion_config)
        assessments.append((ts, a))
        labels.append(bool(ts.get("synthetic_truth", False)))

    raw_confs = [a.confidence for _, a in assessments]

    # Temperature
    ts_scaler = TemperatureScaler()
    fitted_T = None
    if str(args.temperature).upper() == "FIT":
        ts_scaler.fit(raw_confs, labels)
        fitted_T = ts_scaler.T
    else:
        ts_scaler.T = float(args.temperature)
        fitted_T = ts_scaler.T

    calibrated = [ts_scaler.transform(c) for c in raw_confs]

    # Run gate
    budget = ReviewBudget(window_size=window, max_reviews_per_window=max_reviews)
    gate = EscalationGate(threshold=threshold, budget=budget, policy=cfg.get("policy", "degrade"))
    audit = AuditLog()

    rows = []
    for i, (ts, a) in enumerate(assessments):
        incoming_flag = bool(getattr(a, "escalation_flag", False))
        decision = gate.decide(
            assessment_id=a.assessment_id,
            raw_confidence=a.confidence,
            calibrated_confidence=calibrated[i],
            incoming_escalation_flag=incoming_flag,
            timestep_index=i,
        )
        audit.append(decision)
        rows.append({
            "assessment_id": a.assessment_id,
            "raw_confidence": a.confidence,
            "calibrated_confidence": calibrated[i],
            "threshold": threshold,
            "budget_remaining": decision.budget_state_after.get("remaining"),
            "escalate": decision.escalate,
            "reason": decision.reason,
        })

    # decisions.csv
    csv_path = os.path.join(args.out, "decisions.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["assessment_id", "raw_confidence", "calibrated_confidence",
                        "threshold", "budget_remaining", "escalate", "reason"])
        for r in rows:
            writer.writerow([
                r["assessment_id"], r["raw_confidence"], r["calibrated_confidence"],
                r["threshold"], r["budget_remaining"], r["escalate"], r["reason"],
            ])

    # decisions.json
    json_path = os.path.join(args.out, "decisions.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "NOTE": "illustrative, synthetic",
                "scenario": scenario.name,
                "metadata": {"timestep_count": len(rows), "threshold": threshold,
                             "window": window, "max_reviews": max_reviews,
                             "fitted_T": fitted_T},
                "decisions": rows,
            },
            f,
            indent=2,
            default=str,
        )

    # audit.jsonl
    audit_path = os.path.join(args.out, "audit.jsonl")
    audit.write_jsonl(audit_path)

    # summary.txt
    esc_count = sum(1 for r in rows if r["escalate"])
    rate = esc_count / len(rows) if rows else 0.0
    from collections import Counter
    reason_counts = Counter(r["reason"] for r in rows)
    ece_before = expected_calibration_error(raw_confs, labels)
    ece_after = expected_calibration_error(calibrated, labels)
    budget_util = (max_reviews - budget.state()["remaining"]) / max_reviews if max_reviews > 0 else 0.0
    summary_path = os.path.join(args.out, "summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"Scenario: {scenario.name}\n")
        f.write(f"Timesteps: {len(rows)} (illustrative, synthetic)\n")
        f.write(f"Escalation count: {esc_count} (illustrative)\n")
        f.write(f"Escalation rate: {rate:.4f} (illustrative)\n")
        f.write(f"Reason breakdown: {dict(reason_counts)} (illustrative)\n")
        f.write(f"Fitted T: {fitted_T} (illustrative)\n")
        f.write(f"Budget utilization: {budget_util:.4f} (illustrative)\n")
        f.write(f"ECE before calibration: {ece_before:.4f} (illustrative, synthetic)\n")
        f.write(f"ECE after calibration: {ece_after:.4f} (illustrative, synthetic)\n")

    # README.txt
    readme_path = os.path.join(args.out, "README.txt")
    cmd = (f"python -m sim.p3_runner --scenario {args.scenario} --out {args.out} "
           f"--threshold {threshold} --window {window} --max-reviews {max_reviews} "
           f"--temperature {args.temperature}")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(f"Reproduction command:\n{cmd}\n")

    print(f"Wrote {len(rows)} decisions to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
PY