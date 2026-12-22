# Placeholder register for Paper P3

| # | Type | Location | What is needed | Suggested action | Priority |
|---|---|---|---|---|---|
| 1 | AUTHOR | `main.tex` front matter, `\author` (comment `% TODO: author metadata`) | Real author name(s), order, corresponding author | Replace `Author Name` | HIGH |
| 2 | AFFILIATION | `main.tex` front matter, `\affiliation` (comment `% TODO: affiliation`) | Real institution, city, country | Replace placeholder values | HIGH |
| 3 | CITATION | Section 2.1; `\cite{TODO_calibration_agricultural_models}` | Verified source on calibration diagnostics for crop disease or pest risk models | Add BibTeX entry, replace key, update audit | HIGH |
| 4 | CITATION | Section 2.2; `\cite{TODO_conformal_agricultural_abstention}` | Verified source on conformal prediction or selective classification in agricultural decision support | Add BibTeX entry, replace key, update audit | HIGH |
| 5 | CITATION | Section 2.3; `\cite{TODO_expert_escalation_agriculture}` | Verified source on human-in-the-loop or expert escalation in agricultural decision support | Add BibTeX entry, replace key, update audit | HIGH |
| 6 | CITATION | Section 2.4; `\cite{TODO_budgeted_review_streams}` | Verified source on budgeted review or selective prediction over risk streams | Add BibTeX entry, replace key, update audit | HIGH |
| 7 | SELF-CITATION | Sections 1, 4, 8; `\cite{pandit_p1_preprint_pending}` | P1 preprint posted | Update title/venue/DOI once posted | LOW |
| 8 | SELF-CITATION | Sections 1, 4, 8; `\cite{pandit_p2_preprint_pending}` | P2 preprint posted | Update title/venue/DOI once posted | LOW |
| 9 | BACK MATTER | `main.tex`, Declaration of Competing Interest | Competing interest statement | Fill before submission | MEDIUM |
| 10 | BACK MATTER | `main.tex`, Data Availability Statement | Data availability statement | Fill before submission | MEDIUM |
| 11 | BACK MATTER | `main.tex`, CRediT statement | Author contribution statement | Fill before submission | MEDIUM |

No FIGURE PLACEHOLDER entries: all six figures exist as PNG files. Figures 2-5 are copies of Phase 3 captures; Figures 1 and 6 are rendered by `manuscripts/P3/figures/render_figures.py`.