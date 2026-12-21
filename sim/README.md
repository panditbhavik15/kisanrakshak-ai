# KisanRakshak simulation harness (minimal)

These are design-level simulations using synthetic data. They are not field trials.

## Reproduce

```
python -m sim.runner --scenario early_blight_onset --out eval/outputs/phase2/early_blight_onset
python -m sim.runner --scenario missing_weather --out eval/outputs/phase2/missing_weather
```

Each run writes `results.csv`, `results.json`, `summary.txt`, and `README.txt` to the output directory.

## Phase 3 scenarios

```
python -m sim.p3_runner --scenario high_uncertainty_stream --out eval/outputs/phase3/high_uncertainty_stream
python -m sim.p3_runner --scenario budget_constrained --out eval/outputs/phase3/budget_constrained
```

All Phase 3 numbers are design-level simulations.

## Phase 4 scenarios

```
python -m sim.p4_runner --scenario blight_onset_twin --out eval/outputs/phase4/blight_onset_twin
python -m sim.p4_runner --scenario ambiguous_explanation --out eval/outputs/phase4/ambiguous_explanation
```

Phase 4 numbers are design-level simulations, not field results.
