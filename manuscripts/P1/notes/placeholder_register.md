# Placeholder register for Paper P1

Every `TODO` and `FIGURE PLACEHOLDER` in the manuscript is listed here. The register is also copied to `eval/outputs/phase8/paper_p1/_captures/08_placeholder_register.txt`.

| # | Type | Location | What is needed | Suggested action | Priority |
|---|---|---|---|---|---|
| 1 | AUTHOR | `main.tex` front matter, `\author` (line 18, comment `% TODO: author metadata`) | Real author name(s), order, and corresponding-author details | Replace `Author Name` with the author metadata required by the journal | HIGH |
| 2 | AFFILIATION | `main.tex` front matter, `\affiliation` (line 20, comment `% TODO: affiliation`) | Real institution, city, and country for each author | Replace placeholder organization/city/country values | HIGH |
| 3 | FIGURE | Section 4.1; Figure 1, label `fig:architecture_overview` | Rendered PNG/PDF of the Mermaid component diagram in `docs/architecture/overview.md` | Render the Mermaid source with a documented command, save under `manuscripts/P1/figures/`, replace the `\fbox` placeholder with `\includegraphics`, and update `notes/figure_table_inventory.md` | HIGH |
| 4 | FIGURE | Section 4.1; Figure 2, label `fig:data_flow` | Rendered PNG/PDF of the Mermaid sequence diagram in `docs/architecture/data_flow.md` | Render the Mermaid source with a documented command, save under `manuscripts/P1/figures/`, replace the `\fbox` placeholder with `\includegraphics`, and update the inventory | HIGH |
| 5 | FIGURE | Section 6; Figure 3, label `fig:escalation_workflow` | Rendered PNG/PDF of the Mermaid escalation workflow in `docs/architecture/uncertainty.md` | Render the Mermaid source with a documented command, save under `manuscripts/P1/figures/`, replace the `\fbox` placeholder with `\includegraphics`, and update the inventory | HIGH |
| 6 | CITATION | Section 2.2; `\cite{TODO_multimodal_crop_health_fusion}` | Verified peer-reviewed source on multimodal/multi-source fusion for crop disease and pest risk with heterogeneous or missing-modality handling | Find a real paper, add its entry to `references.bib`, replace the key, and update `notes/citation_audit.md` | HIGH |
| 7 | CITATION | Section 2.3; `\cite{TODO_expert_escalation_agriculture}` | Verified peer-reviewed source on human-in-the-loop or expert-escalation workflows in agricultural decision support | Find a real paper, add its entry to `references.bib`, replace the key, and update the citation audit | HIGH |
| 8 | CITATION | Section 2.5 and Section 7; `\cite{TODO_geospatial_surveillance_agriculture}` | Verified peer-reviewed source on geospatial surveillance, hotspot aggregation, or privacy-preserving/federated aggregation for crop-health decision support | Find a real paper, add its entry to `references.bib`, replace the key, and update the citation audit | HIGH |

## Notes

- No TABLE placeholder is used: all five tables are generated from repository documents, CSVs, or the curated seed bibliography.
- The three Mermaid figures have no existing PNG capture in `eval/outputs/`; the placeholder text is visible in the PDF so that a reader cannot mistake the figures for completed renderings.
- The remaining `TODO` tokens in the manuscript are the two front-matter comments and the three `TODO_` citation keys; all are covered above.
