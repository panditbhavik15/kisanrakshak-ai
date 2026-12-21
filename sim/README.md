# KisanRakshak simulation harness (minimal)

These are design-level simulations using synthetic data. They are not field trials.

## Reproduce

```
python -m sim.runner --scenario early_blight_onset --out eval/outputs/phase2/early_blight_onset
python -m sim.runner --scenario missing_weather --out eval/outputs/phase2/missing_weather
```

Each run writes `results.csv`, `results.json`, `summary.txt`, and `README.txt` to the output directory.
