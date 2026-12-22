#!/usr/bin/env bash
set -euo pipefail
python -m utils.schema_validator
python -m pytest -q
python -m sim.runner --scenario early_blight_onset --out eval/outputs/phase2/early_blight_onset
python -m sim.runner --scenario missing_weather --out eval/outputs/phase2/missing_weather
python -m sim.p3_runner --scenario high_uncertainty_stream --out eval/outputs/phase3/high_uncertainty_stream
python -m sim.p3_runner --scenario budget_constrained --out eval/outputs/phase3/budget_constrained
python -m sim.p4_runner --scenario twin_onset_extended --out eval/outputs/phase4/twin_onset_extended
python -m sim.p4_runner --scenario twin_stable --out eval/outputs/phase4/twin_stable
python -m sim.p5_runner --scenario p5_full_pipeline_typical --out eval/outputs/phase5/p5_full_pipeline_typical
python -m sim.p5_runner --scenario p5_full_pipeline_escalation_heavy --out eval/outputs/phase5/p5_full_pipeline_escalation_heavy
python eval/p3_sweeps.py
python eval/p4_sweeps.py
python eval/p5_sweeps.py
python -m advisory.eval.run_eval --gold advisory/eval/gold_set.yaml --out eval/outputs/phase6/advisory_eval
bash analysis/run_all.sh
echo "REPRODUCE_ALL OK"
python -m sim.p7_runner --scenario p7_typical --out eval/outputs/phase7/p7_typical
python -m sim.p7_runner --scenario p7_failure_heavy --out eval/outputs/phase7/p7_failure_heavy
python -m benchmark.run_benchmark --scenario p7_typical --out eval/outputs/phase7/benchmark
python eval/p7_sweeps.py
python scripts/generate_publication_manifest.py
echo "PHASE7 OK"
