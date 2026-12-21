"""Phase 4 evaluation sweeps (illustrative, synthetic)."""

from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from collections import Counter

PY = sys.executable
SCENARIOS = ["blight_onset_twin", "ambiguous_explanation"]
WINDOWS = [3, 5, 7]
OUT_ROOT = "eval/outputs/phase4"


def run_scenario(scenario, window, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cmd = [PY, "-m", "sim.p4_runner", "--scenario", scenario, "--out", out_dir,
           "--weather-window", str(window)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def main():
    sweep_dir = os.path.join(OUT_ROOT, "sweeps")
    os.makedirs(sweep_dir, exist_ok=True)
    # regenerate from scratch
    for f in os.listdir(sweep_dir):
        if f.endswith(".csv"):
            os.remove(os.path.join(sweep_dir, f))

    rows = []
    for scenario in SCENARIOS:
        for w in WINDOWS:
            out_dir = os.path.join(OUT_ROOT, f"_sweep_{scenario}_w{w}")
            run_scenario(scenario, w, out_dir)
            # read explanations.csv
            import csv as _csv
            with open(os.path.join(out_dir, "explanations.csv")) as f:
                data = list(_csv.DictReader(f))
            fired = sum(1 for r in data if r["rule_ids_fired"].strip())
            zero = sum(1 for r in data if not r["rule_ids_fired"].strip())
            counter = Counter()
            for r in data:
                for rid in (r["rule_ids_fired"].split(";") if r["rule_ids_fired"].strip() else []):
                    counter[rid] += 1
            if counter:
                for rid, freq in sorted(counter.items()):
                    rows.append({
                        "scenario": scenario,
                        "weather_window_size": w,
                        "rule_id": rid,
                        "frequency": freq,
                        "timesteps_with_fired": fired,
                        "zero_match_timesteps": zero,
                        "source": "illustrative_synthetic",
                    })
            else:
                rows.append({
                    "scenario": scenario,
                    "weather_window_size": w,
                    "rule_id": "NONE",
                    "frequency": 0,
                    "timesteps_with_fired": fired,
                    "zero_match_timesteps": zero,
                    "source": "illustrative_synthetic",
                })
            # cleanup temp dir
            import shutil
            shutil.rmtree(out_dir, ignore_errors=True)

    csv_path = os.path.join(sweep_dir, "rule_frequency_sweep.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["scenario", "weather_window_size", "rule_id",
                                              "frequency", "timesteps_with_fired",
                                              "zero_match_timesteps", "source"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {csv_path}")


if __name__ == "__main__":
    main()
