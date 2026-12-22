# Phase 8d Paper P5 captures

## Captures

- `01_test_suite.txt` — pytest summary (202 passed, 1 skipped, 6 subtests passed)
- `02_manifest_validate.txt` — P5 manifest validation (PASS)
- `03_latex_build.txt` — CI latex-compile build summary (to be filled after CI run)
- `04_word_count.txt` — section and total word counts (6044 total)
- `05_forbidden_phrases.txt` — forbidden-phrase scan
- `06_p5_causal_overclaim.txt` — causal overclaim grep
- `07_p5_explanation_quality.txt` — explanation-quality grep
- `08_p5_digital_twin_overclaim.txt` — digital twin overclaim grep
- `09_citation_audit.txt` — citation audit
- `10_placeholder_register.txt` — placeholder register
- `11_figure_inventory.txt` — figure/table inventory
- `12_rule_provenance_check.txt` — rule provenance check (PASS)

## Rendered pages

PNG files in `pages/` at 150 dpi via PyMuPDF, to be added after the PDF is built.

## How to screenshot

Use the CI-built PDF at `manuscripts/P5/main.pdf` or `eval/outputs/phase8/paper_p5/main.pdf`. Render with `pdftoppm -png -r 150` if available; otherwise use PyMuPDF as in Phase 8c.