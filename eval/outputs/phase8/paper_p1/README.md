# Phase 8a output capture for Paper P1

This directory contains the captured verification output and rendered PDF pages for the Paper P1 manuscript. The manuscript is at `manuscripts/P1/` and the compiled PDF is at `manuscripts/P1/main.pdf` (also copied here as `main.pdf`).

## CI build

Local LaTeX is not installed on the current Windows host because Application Control blocks unsigned LaTeX installers. The manuscript was compiled and verified through the `latex-compile` CI job on GitHub Actions:

- Final manuscript commit: `61561a2` (`Fix figure and table numbering order`)
- Branch: `phase-8a-paper-p1-draft`
- CI run: 51026470619 (pull request event)
- `latex-compile` job: 157539270465, result `success`
- Tool versions: pdfTeX 3.141592653-2.6-1.40.28 (TeX Live 2025/Debian); BibTeX 0.99d (TeX Live 2025/Debian); Latexmk 4.87; elsarticle.cls at `/usr/share/texlive/texmf-dist/tex/latex/elsarticle/elsarticle.cls`
- Compiled PDF: 31 pages, 363,240 bytes, copied to `manuscripts/P1/main.pdf` and `eval/outputs/phase8/paper_p1/main.pdf`.

Earlier loop iterations are recorded in `docs/reports/phase-8a-loop-history.md` (Loop 1 fixed a Table 5 column specification error; Loop 2 fixed figure/table numbering).

## Captures

All files are in `eval/outputs/phase8/paper_p1/_captures/`:

| File | Content |
|---|---|
| `01_test_suite.txt` | Full stdout+stderr of `python -m pytest -q`: `202 passed, 1 skipped, 6 subtests passed`. |
| `02_manifest_validate.txt` | Manifest validation result: PASS; all 8 required fields exist and all referenced directories/files exist (15 code directories, 8 figures, 8 tables, 12 test files). |
| `03_pdflatex_version.txt` | CI tool-version check for `pdflatex`, `bibtex`, `latexmk`, and `kpsewhich elsarticle.cls`. |
| `04_latex_build.txt` | Final BibTeX pass, final pdflatex pass, and final warnings summary from the CI `latex-compile` job log. Zero errors; zero undefined references; four intentional `TODO_` citation warnings. |
| `05_word_count.txt` | Per-section and total body word count with target comparison: 8,259 total words (in the 6,500-8,500 range). |
| `06_forbidden_phrases.txt` | Forbidden-phrase scan across `main.tex`, sections, and tables: zero hits. |
| `07_citation_audit.txt` | Copy of `manuscripts/P1/notes/citation_audit.md`. |
| `08_placeholder_register.txt` | Copy of `manuscripts/P1/notes/placeholder_register.md`. |
| `09_figure_inventory.txt` | Copy of `manuscripts/P1/notes/figure_table_inventory.md`. |

## Rendered pages

Generated from `manuscripts/P1/main.pdf` with PyMuPDF at 150 dpi (equivalent to `pdftoppm -png -r 150`; `pdftoppm` is not installed locally because no local TeX distribution is available). Files are in `eval/outputs/phase8/paper_p1/pages/`:

| File | PDF page | Content |
|---|---|---|
| `page_01_title.png` | 1 | Title and front matter. |
| `page_02_abstract.png` | 1 | Abstract; elsarticle places title and abstract on page 1, so this is the same page image as `page_01_title.png`. |
| `page_03_intro_start.png` | 2 | Start of Section 1 (Introduction). |
| `page_07_related_work.png` | 7 | Related-work positioning table (Table 3). |
| `page_09_architecture.png` | 9 | Section 4 and Figure 1 placeholder (system architecture overview). |
| `page_19_escalation_flow.png` | 19 | Figure 3 placeholder (escalation workflow) and Figure 4 (escalation rate vs threshold). |
| `page_24_gold_eval_table.png` | 24 | Table 5 (advisory gold-set evaluation records). |
| `page_27_limitations.png` | 27 | Section 10 (Limitations) start and Figure 7 (Docker reproduce). |
| `page_last_references.png` | 30 | References start page. |

Additional PDF page locations for inventory checks: Figure 2 placeholder on page 10, Table 1 on page 11, Table 2 on page 16, Figure 8 on page 22, Table 4 on page 23, Figures 5 and 6 on page 26, references continue on page 31.

## How to screenshot

The PNG files above are ready screenshot candidates. To regenerate them on a machine with Poppler and a compiled PDF:

```bash
cd manuscripts/P1
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
cd ../..
pdftoppm -png -r 150 -f 1 -l 1 manuscripts/P1/main.pdf eval/outputs/phase8/paper_p1/pages/page_01_title
pdftoppm -png -r 150 -f 2 -l 2 manuscripts/P1/main.pdf eval/outputs/phase8/paper_p1/pages/page_03_intro_start
pdftoppm -png -r 150 -f 7 -l 7 manuscripts/P1/main.pdf eval/outputs/phase8/paper_p1/pages/page_07_related_work
pdftoppm -png -r 150 -f 9 -l 9 manuscripts/P1/main.pdf eval/outputs/phase8/paper_p1/pages/page_09_architecture
pdftoppm -png -r 150 -f 27 -l 27 manuscripts/P1/main.pdf eval/outputs/phase8/paper_p1/pages/page_27_limitations
pdftoppm -png -r 150 -f 30 -l 30 manuscripts/P1/main.pdf eval/outputs/phase8/paper_p1/pages/page_last_references
```

On this host, the same page images were produced with PyMuPDF (`fitz`) from the CI-built PDF because `pdftoppm` is unavailable locally.
