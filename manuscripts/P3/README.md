# Paper P3 — calibrated expert escalation and bounded review budget

Compiled PDF: `manuscripts/P3/main.pdf` (after CI build).

## Compile

```bash
cd manuscripts/P3
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

Or `latexmk -pdf main`.

## Render diagrams

```bash
python manuscripts/P3/figures/render_figures.py
```

This renders `fig1_uncertainty_architecture.png` and `fig6_budget_window_timeline.png`. Figures 2-5 are copies of Phase 3 captures.

## Notes

- All quantitative outputs are illustrative and synthetic.
- No field validation, hardware, farmer study, or predictive-performance claim is made.
- `pandit_p1_preprint_pending` and `pandit_p2_preprint_pending` are placeholders.