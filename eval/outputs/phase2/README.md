# Phase 2 outputs (illustrative, synthetic)

Design-level captures. Not validation results.

## Captured files

- `_captures/01_test_suite.txt` — command: `python -m pytest -q`
- `_captures/02_schema_validator.txt` — command: `python -m utils.schema_validator`
- `_captures/03_fusion_tests.txt` — command: `python -m pytest tests/test_fusion.py -v`
- `_captures/04_sim_early_blight.txt` — command: `python -m sim.runner --scenario early_blight_onset --out eval/outputs/phase2/early_blight_onset`
- `_captures/05_sim_missing_weather.txt` — command: `python -m sim.runner --scenario missing_weather --out eval/outputs/phase2/missing_weather`
- `_captures/06_summary_early.txt` — command: `cat eval/outputs/phase2/early_blight_onset/summary.txt`
- `_captures/07_summary_missing.txt` — command: `cat eval/outputs/phase2/missing_weather/summary.txt`

## Figures

- `figures/risk_timeline_early_blight_onset.png`
- `figures/risk_timeline_missing_weather.png`

## How to screenshot

- Terminal outputs: open the `.txt` files in an editor and screenshot.
- Figures: open the PNG files in an image viewer and screenshot.
