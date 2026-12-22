# Paper P1 manuscript

This directory contains the LaTeX manuscript for Paper P1, the anchor architecture paper of KisanRakshak AI.

## What the paper argues

The paper presents KisanRakshak AI as an open, design-level decision-support architecture for multi-factor crop disease and pest risk in smallholder agriculture. It specifies typed data contracts, availability-aware weighted late fusion, a calibrated escalation gate with a bounded review budget and audit log, a rule-based digital twin, an inspectable economic urgency model, a template-grounded role-aware multilingual advisory layer, and a federated decision-aggregation design. The paper explicitly states that all quantitative outputs are illustrative and synthetic and that no field validation, hardware testing, farmer study, or predictive-performance claim is made.

## Compile

Local TeX Live is not installed on the current Windows host because Application Control blocks unsigned LaTeX installers. The manuscript is verified through the `latex-compile` CI job in `.github/workflows/ci.yml`, which installs TeX Live on Ubuntu, checks `pdflatex`, `bibtex`, `latexmk`, and `elsarticle.cls`, and runs:

```bash
cd manuscripts/P1
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

On a machine with TeX Live and `elsarticle` available, the direct sequence is:

```bash
cd manuscripts/P1
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

The compiled PDF is stored at `manuscripts/P1/main.pdf`.

## Structure

- `main.tex`: elsarticle wrapper, front matter, abstract, keywords, and section inputs.
- `sections/`: twelve section files (`01_introduction.tex` through `12_conclusion.tex`).
- `tables/`: five booktabs table files.
- `figures/`: five captured PNG figures copied from `eval/outputs/`.
- `references.bib`: curated seed bibliography only (eight entries).
- `notes/`: source notes, evidence map, citation audit, placeholder register, and figure/table inventory.

## Placeholders and limitations

- Author and affiliation fields are placeholders marked with `TODO` comments in `main.tex`.
- Figures 1-3 are visible placeholders for Mermaid diagrams in `docs/architecture/` that have no rendered image capture yet.
- Three citation keys are visible `TODO_` placeholders for literature that must be supplied before submission.
- Every placeholder is listed in `notes/placeholder_register.md`.
- All synthetic outputs are labelled illustrative, synthetic data in the manuscript and in their source files.
