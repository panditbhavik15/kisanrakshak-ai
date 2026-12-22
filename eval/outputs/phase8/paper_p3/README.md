# Phase 8c Paper P3 captures

## Captures

- `01_test_suite.txt` — pytest summary (202 passed, 1 skipped, 6 subtests passed)
- `02_manifest_validate.txt` — P3 manifest validation (PASS)
- `03_latex_build.txt` — CI latex-compile build summary (zero errors)
- `04_word_count.txt` — section and total word counts (5780 total)
- `05_forbidden_phrases.txt` — forbidden-phrase scan (zero hits except negated terms)
- `06_p3_calibration_attribution.txt` — ECE/Brier/reliability grep
- `07_p3_calibrated_claims.txt` — "calibrated" grep
- `08_p3_budget_claims.txt` — numeric "budget" grep
- `09_citation_audit.txt` — citation audit
- `10_placeholder_register.txt` — placeholder register
- `11_figure_inventory.txt` — figure/table inventory

## Rendered pages

PNG files in `pages/` at 150 dpi via PyMuPDF.

## How to screenshot

Use the CI-built PDF at `manuscripts/P3/main.pdf` or `eval/outputs/phase8/paper_p3/main.pdf`. Render with `pdftoppm -png -r 150` if available; otherwise use PyMuPDF as recorded above.