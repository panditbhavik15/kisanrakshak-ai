"""CLI runner for simulation scenarios."""

import argparse
import csv
import json
import os
import sys

from fusion.risk_scorer import score
from sim.metrics import min_mean_max, missing_modality_counts
from sim.scenario import load_scenario


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a KisanRakshak simulation scenario.")
    parser.add_argument("--scenario", required=True, help="Scenario name.")
    parser.add_argument("--out", required=True, help="Output directory.")
    parser.add_argument("--config", default="fusion/config.yaml", help="Fusion config path.")
    args = parser.parse_args(argv)

    scenario = load_scenario(args.scenario)
    os.makedirs(args.out, exist_ok=True)

    rows = []
    for ts in scenario.timesteps:
        records = ts.get("records", {})
        assessment = score(records, config_path=args.config)
        rows.append({
            "assessment_id": assessment.assessment_id,
            "risk_score": assessment.risk_score,
            "confidence": assessment.confidence,
            "inputs_used": assessment.inputs_used,
            "inputs_missing": assessment.inputs_missing,
            "escalation_flag": assessment.escalation_flag,
        })

    # results.csv
    csv_path = os.path.join(args.out, "results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["assessment_id", "risk_score", "confidence", "inputs_used", "inputs_missing", "escalation_flag"])
        for r in rows:
            writer.writerow([
                r["assessment_id"],
                r["risk_score"],
                r["confidence"],
                ";".join(r["inputs_used"]),
                ";".join(r["inputs_missing"]),
                r["escalation_flag"],
            ])

    # results.json
    risk_series = [r["risk_score"] for r in rows]
    conf_series = [r["confidence"] for r in rows]
    summary_stats = {
        "timestep_count": len(rows),
        "risk_score": min_mean_max(risk_series),
        "confidence": min_mean_max(conf_series),
        "escalated_count": sum(1 for r in rows if r["escalation_flag"]),
        "missing_modality_counts": missing_modality_counts(rows),
    }
    json_path = os.path.join(args.out, "results.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "NOTE": "illustrative, synthetic",
                "scenario": scenario.name,
                "metadata": {"timestep_count": len(rows)},
                "summary": summary_stats,
                "results": rows,
            },
            f,
            indent=2,
            default=str,
        )

    # summary.txt
    summary_path = os.path.join(args.out, "summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"Scenario: {scenario.name}\n")
        f.write(f"Timesteps: {len(rows)}\n")
        rmm = min_mean_max(risk_series)
        cmm = min_mean_max(conf_series)
        f.write(f"risk_score min/mean/max: {rmm['min']:.4f} / {rmm['mean']:.4f} / {rmm['max']:.4f}\n")
        f.write(f"confidence min/mean/max: {cmm['min']:.4f} / {cmm['mean']:.4f} / {cmm['max']:.4f}\n")
        f.write(f"Escalated timesteps: {sum(1 for r in rows if r['escalation_flag'])}\n")
        f.write(f"Absent modalities: {sorted(set(m for r in rows for m in r['inputs_missing']))}\n")

    # README.txt
    readme_path = os.path.join(args.out, "README.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(f"Reproduction command:\n")
        f.write(f"python -m sim.runner --scenario {args.scenario} --out {args.out}\n")

    print(f"Wrote {len(rows)} timesteps to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
