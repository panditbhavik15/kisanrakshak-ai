"""Evaluation sweeps for Phase 3."""

import argparse
import csv
import os
import subprocess
import sys

PY = sys.executable
SCENARIOS = ["high_uncertainty_stream", "budget_constrained"]


def run_scenario(scenario, out_dir, threshold, window, max_reviews, temperature="FIT"):
    os.makedirs(out_dir, exist_ok=True)
    cmd = [PY, "-m", "sim.p3_runner", "--scenario", scenario, "--out", out_dir,
           "--threshold", str(threshold), "--window", str(window),
           "--max-reviews", str(max_reviews), "--temperature", str(temperature)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    # read summary? We'll parse decisions.csv
    import csv as c
    dec_path = os.path.join(out_dir, "decisions.csv")
    rows = list(c.DictReader(open(dec_path)))
    esc = sum(1 for r in rows if r["escalate"] == "True")
    reasons = {}
    for r in rows:
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    # ECE before/after from summary? parse summary.txt
    ece_before = None
    ece_after = None
    with open(os.path.join(out_dir, "summary.txt")) as f:
        for line in f:
            if "ECE before" in line:
                ece_before = float(line.split(":")[1].split("(")[0].strip())
            if "ECE after" in line:
                ece_after = float(line.split(":")[1].split("(")[0].strip())
    budget_util = None
    with open(os.path.join(out_dir, "summary.txt")) as f:
        for line in f:
            if "Budget utilization" in line:
                budget_util = float(line.split(":")[1].split("(")[0].strip())
    return {
        "scenario": scenario,
        "threshold": threshold,
        "window_size": window,
        "max_reviews_per_window": max_reviews,
        "timestep_count": len(rows),
        "escalation_count": esc,
        "escalation_rate": esc / len(rows) if rows else 0.0,
        "reason_breakdown": str(reasons),
        "budget_utilization": budget_util if budget_util is not None else 0.0,
        "ece_before": ece_before if ece_before is not None else 0.0,
        "ece_after": ece_after if ece_after is not None else 0.0,
        "source": "illustrative_synthetic",
    }


def threshold_sweep(out_base):
    out_dir = os.path.join(out_base, "sweeps")
    os.makedirs(out_dir, exist_ok=True)
    thresholds = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90]
    rows = []
    for thr in thresholds:
        for scen in SCENARIOS:
            tmp_out = os.path.join(out_base, "_tmp", f"thr_{thr}_{scen}")
            r = run_scenario(scen, tmp_out, thr, 100, 20)
            rows.append(r)
    csv_path = os.path.join(out_dir, "threshold_sweep.csv")
    fields = ["scenario", "threshold", "window_size", "max_reviews_per_window",
              "timestep_count", "escalation_count", "escalation_rate",
              "reason_breakdown", "budget_utilization", "ece_before", "ece_after", "source"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})
    print(f"Wrote {len(rows)} rows to {csv_path}")


def budget_sweep(out_base):
    out_dir = os.path.join(out_base, "sweeps")
    os.makedirs(out_dir, exist_ok=True)
    max_reviews_list = [5, 10, 15, 20, 25, 30]
    rows = []
    for mr in max_reviews_list:
        for scen in SCENARIOS:
            tmp_out = os.path.join(out_base, "_tmp", f"bud_{mr}_{scen}")
            r = run_scenario(scen, tmp_out, 0.75, 100, mr)
            # count low-confidence not escalated and budget_exhausted
            import csv as c
            decs = list(c.DictReader(open(os.path.join(tmp_out, "decisions.csv"))))
            low_not_esc = sum(1 for d in decs if d["reason"] == "budget_exhausted")
            be_count = sum(1 for d in decs if d["reason"] == "budget_exhausted")
            r["budget_exhausted_count"] = be_count
            r["low_confidence_not_escalated"] = low_not_esc
            rows.append(r)
    csv_path = os.path.join(out_dir, "budget_sweep.csv")
    fields = ["scenario", "threshold", "window_size", "max_reviews_per_window",
              "timestep_count", "escalation_count", "escalation_rate",
              "budget_exhausted_count", "low_confidence_not_escalated",
              "budget_utilization", "source"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})
    print(f"Wrote {len(rows)} rows to {csv_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="eval/outputs/phase3")
    parser.add_argument("--sweep", choices=["threshold", "budget", "all"], default="all")
    args = parser.parse_args()
    if args.sweep in ("threshold", "all"):
        threshold_sweep(args.out)
    if args.sweep in ("budget", "all"):
        budget_sweep(args.out)


if __name__ == "__main__":
    main()
PY