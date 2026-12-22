# Paper P4 — Federated Decision Aggregation

Submission-ready LaTeX manuscript for Paper P4. Target venue: Internet of Things (Elsevier), elsarticle preprint.

## Build
```
cd manuscripts/P4
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## Figures
Figures 1 and 2 are rendered by matplotlib:
```
python manuscripts/P4/figures/render_figures.py
```
(run from repository root). Figures 3-7 are copies of Phase 7 captures or rendered from Phase 7 data by the same script.

## Notes
See manuscripts/P4/notes/ for source notes, alignment, evidence map, proto inventory, citation audit, placeholder register, figure/table inventory.
