# Phase 8c self-verification loop history

## Loop 1 (initial CI compile)

- Timestamp: 2026-12-22T11:04:00Z
- Failing criterion: I4/I5 (LaTeX build completes with zero errors; no undefined references)
- Observed evidence: CI run 51039914651, `latex-compile` job failed in the compile step with `! Missing \endcsname inserted.` at `manuscripts/P3/sections/08_simulation_evaluation.tex` line 61, at `Figure~\ref{fig:reason\_breakdown}`. latexmk exit code 12; no PDF artifact was produced.
- Diagnosis: the figure reference used an escaped underscore inside `\ref{}`, which is invalid in a label reference. The label itself is `fig:reason_breakdown`.
- Fix applied: changed `\ref{fig:reason\_breakdown}` to `\ref{fig:reason_breakdown}`; committed as `871efb3`; pushed to the branch. CI run 51041035710, `latex-compile` job 157588972352 passed and produced the PDF artifact.

## Loop 2 (final verification)

- Timestamp: 2026-12-22T11:08:00Z
- Failing criterion: none
- Observed evidence: final PDF has 21 pages and is 364,868 bytes. Final LaTeX pass has zero errors and zero undefined references; the only unresolved citations are the four intentional `TODO_` placeholder occurrences listed in the build summary. Word count is 5,780 (range 5,500-7,000). Forbidden-phrase scan has zero hits for all listed phrases except negated mentions of accuracy, precision, recall, and F1. Calibration-metric attribution passes: every ECE mention is labelled illustrative/synthetic. "Calibrated" appears only in method, field, or negated contexts. Numeric budget mentions appear with illustrative/placeholder wording. Citation audit: 19 occurrences, 21 keys with multiplicity, 14 unique keys, 4 TODO keys (19.0% of occurrences, 28.6% of unique keys). All six figures and four tables appear with caption and label; Figures 2-5 are copies of Phase 3 captures and Figures 1 and 6 are newly rendered. Captures 01-11 and page PNGs are present.
- Diagnosis: no failures remained after Loop 1.
- Fix applied: none.

Final result: all criteria I1-I24 pass on Loop 2.