"""Evaluation sweeps for Phase 4."""

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import yaml

PY = sys.executable
SCENARIOS = ["twin_onset_extended", "twin_stable"]


def make_rules_without(rule_id):
    with open("twin/rules.yaml", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    data["rules"] = [r for r in data["rules"] if r["id"] != rule_id]
    d = tempfile.mkdtemp()
    path = os.path.join(d, "rules.yaml")
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, sort_keys=False)
    return path


def make_twin_config(rules_path):
    with open("twin/config.yaml", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    data["rules_path"] = rules_path
    d = tempfile.mkdtemp()
    path = os.path.join(d, "twin_config.yaml")
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, sort_keys=False)
    return path


def run_scenario(scenario, out_dir, twin_config=None):
    os.makedirs(out_dir, exist_ok=True)
    cmd = [PY, "-m", "sim.p4_runner", "--scenario", scenario, "--out", out_dir]
    if twin_config:
        cmd += ["--twin-config", twin_config]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    # read outputs
    with open(os.path.join(out_dir, "twin_state.csv")) as f:
        rows = list(csv.DictReader(f))
    pressures = [float(r["pressure"]) for r in rows]
    avg_pressure = sum(pressures) / len(pressures) if pressures else 0.0
    last_pressure = pressures[-1] if pressures else 0.0
    # escalation count from summary? parse
    esc = 0
    with open(os.path.join(out_dir, "summary.txt")) as f:
        for line in f:
            if "Escalation count" in line:
                esc = int(line.split(":")[1].split("(")[0].strip())
    top_effects = [r["top_effect"] for r in rows]
    from collections import Counter
    top_dist = Counter(top_effects)
    return {
        "avg_pressure": avg_pressure,
        "last_pressure": last_pressure,
        "escalation_count": esc,
        "top_effect_mode": top_dist.most_common(1)[0][0] if top_dist else "",
    }


def rule_ablation(out_base):
    out_dir = os.path.join(out_base, "sweeps")
    os.makedirs(out_dir, exist_ok=True)
    # baseline
    baseline = {}
    for scen in SCENARIOS:
        tmp = os.path.join(out_base, "_tmp", f"base_{scen}")
        baseline[scen] = run_scenario(scen, tmp)
    # ablate each rule
    with open("twin/rules.yaml", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    rule_ids = [r["id"] for r in data["rules"]]
    rows = []
    for rid in rule_ids:
        rp = make_rules_without(rid)
        tc = make_twin_config(rp)
        for scen in SCENARIOS:
            tmp = os.path.join(out_base, "_tmp", f"ablate_{rid}_{scen}")
            res = run_scenario(scen, tmp, twin_config=tc)
            base = baseline[scen]
            rows.append({
                "rule_id": rid,
                "scenario": scen,
                "pressure_change": res["avg_pressure"] - base["avg_pressure"],
                "escalation_count_change": res["escalation_count"] - base["escalation_count"],
                "top_effect_change": res["top_effect_mode"] != base["top_effect_mode"],
                "source": "illustrative_synthetic",
            })
    csv_path = os.path.join(out_dir, "rule_ablation.csv")
    fields = ["rule_id", "scenario", "pressure_change", "escalation_count_change",
              "top_effect_change", "source"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})
    print(f"Wrote {len(rows)} rows to {csv_path}")


def pressure_timeline(out_base):
    out_dir = os.path.join(out_base, "sweeps")
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for scen in SCENARIOS:
        tmp = os.path.join(out_base, "_tmp", f"pt_{scen}")
        os.makedirs(tmp, exist_ok=True)
        # run to ensure outputs
        run_scenario(scen, tmp)
        with open(os.path.join(tmp, "twin_state.csv")) as f:
            tr = list(csv.DictReader(f))
        with open(os.path.join(tmp, "explanations.json")) as f:
            exp = json.load(f)["explanations"]
        for i, (trow, e) in enumerate(zip(tr, exp)):
            top = e["top_factors"][0] if e["top_factors"] else {}
            rows.append({
                "scenario": scen,
                "timestep": i + 1,
                "pressure": trow["pressure"],
                "top_factor": top.get("condition", ""),
                "top_effect": top.get("effect", ""),
                "source": "illustrative_synthetic",
            })
    csv_path = os.path.join(out_dir, "pressure_timeline.csv")
    fields = ["scenario", "timestep", "pressure", "top_factor", "top_effect", "source"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})
    print(f"Wrote {len(rows)} rows to {csv_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="eval/outputs/phase4")
    parser.add_argument("--sweep", choices=["ablation", "timeline", "all"], default="all")
    args = parser.parse_args()
    if args.sweep in ("ablation", "all"):
        rule_ablation(args.out)
    if args.sweep in ("timeline", "all"):
        pressure_timeline(args.out)


if __name__ == "__main__":
    main()
