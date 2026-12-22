# Figure and table inventory for Paper P1

Every entry lists the manuscript number, source repository file, caption as it appears in the manuscript, and status. Figures 1-3 are placeholders because the source diagrams are Mermaid text without an existing PNG capture in `eval/outputs/`. Figures 4-8 are copies of existing captive PNGs. Tables 1-5 are LaTeX booktabs tables built from repository documents, CSVs, or the curated seed bibliography.

## Figures

| Number | Source repo file | Caption (verbatim) | Status |
|---|---|---|---|
| Figure 1 | `docs/architecture/overview.md` (Mermaid) | System architecture overview. Component and data-flow view as specified in `docs/architecture/overview.md`. The diagram is a design-level figure; its Mermaid source is in the repository and has not yet been rendered to an image file. | PLACEHOLDER |
| Figure 2 | `docs/architecture/data_flow.md` (Mermaid) | End-to-end data flow from input ingestion to advisory output, as specified in `docs/architecture/data_flow.md`. The seven hops cover image upload, simulated inference, decision and risk, context join, escalation check, hotspot aggregation, and advisory output. The diagram is a design-level figure and has not yet been rendered to an image file. | PLACEHOLDER |
| Figure 3 | `docs/architecture/uncertainty.md` (Mermaid) | Escalation and expert-validation workflow. The design chain runs from `RiskAssessment` through temperature calibration, the escalation gate, the review budget, and the audit log to the expert review queue, as specified in `docs/architecture/uncertainty.md`. The diagram is a design-level figure and has not yet been rendered to an image file. | PLACEHOLDER |
| Figure 4 | `eval/outputs/phase3/figures/escalation_rate_vs_threshold.png` | Escalation rate against threshold for two synthetic Phase 3 scenarios. The figure is illustrative, synthetic data from `eval/outputs/phase3/figures/escalation_rate_vs_threshold.png` and is generated from `eval/outputs/phase3/sweeps/threshold_sweep.csv`. It shows that the calibration and gate chain responds to the configured threshold in simulation; it is not a field result. | REAL-CAPTURE |
| Figure 5 | `eval/outputs/phase4/figures/twin_pressure_timeline.png` | Field pressure over 20 synthetic timesteps in the Phase 4 `twin_onset_extended` and `twin_stable` scenarios. The figure is illustrative, synthetic data from `eval/outputs/phase4/figures/twin_pressure_timeline.png` and is generated from `eval/outputs/phase4/sweeps/pressure_timeline.csv`. It illustrates that the rule-based twin state updates on synthetic inputs; it is not a field validation. | REAL-CAPTURE |
| Figure 6 | `eval/outputs/phase5/_features/f1_tier_ladder.png` | Illustrative urgency-tier ladder over the risk-score range, with the Monitor, Scout, Treat-now, and Escalate bands from the Phase 5 economic model. The figure is illustrative, synthetic data from `eval/outputs/phase5/_features/f1_tier_ladder.png` and uses the placeholder thresholds in `economics/config.yaml`; it is not a validated decision policy. | REAL-CAPTURE |
| Figure 7 | `eval/outputs/phase6/_features/f6_docker_reproduce.png` | Docker reproduction capture from Phase 6, labelled illustrative, synthetic data. The capture records the documented command `docker compose run --rm research` and the script completion marker from `scripts/reproduce_all.sh`. Source: `eval/outputs/phase6/_features/f6_docker_reproduce.png`. | REAL-CAPTURE |
| Figure 8 | `eval/outputs/phase7/figures/epsilon_sweep.png` | Aggregated total decisions against the illustrative privacy parameter epsilon in the Phase 7 federated decision-aggregation simulation. The figure is illustrative, synthetic data from `eval/outputs/phase7/figures/epsilon_sweep.png`; it is a design-level check of the simulation harness and not a privacy or utility result. | REAL-CAPTURE |

### Copied figure files

- `manuscripts/P1/figures/fig4_escalation_rate_vs_threshold.png` copied from `eval/outputs/phase3/figures/escalation_rate_vs_threshold.png`
- `manuscripts/P1/figures/fig5_twin_pressure_timeline.png` copied from `eval/outputs/phase4/figures/twin_pressure_timeline.png`
- `manuscripts/P1/figures/fig6_tier_ladder.png` copied from `eval/outputs/phase5/_features/f1_tier_ladder.png`
- `manuscripts/P1/figures/fig7_docker_reproduce.png` copied from `eval/outputs/phase6/_features/f6_docker_reproduce.png`
- `manuscripts/P1/figures/fig8_epsilon_sweep.png` copied from `eval/outputs/phase7/figures/epsilon_sweep.png`

## Tables

| Number | Source repo file | Caption (verbatim) | Status |
|---|---|---|---|
| Table 1 | `docs/data_sources.md` | Input modalities, repository sources, and data status. Every modality is currently MOCK or synthetic; no live sensor, API, or field capture is connected. Source: `docs/data_sources.md`. | REAL-CAPTURE |
| Table 2 | `docs/architecture/fusion.md`, `uncertainty.md`, `twin.md`, `economics.md`, `advisory.md`, `federated_edge.md` | Summary of design decisions across the architecture. Each row records the decision, the main alternative considered, and the design rationale stated in the corresponding architecture document. Sources: `docs/architecture/fusion.md`, `uncertainty.md`, `twin.md`, `economics.md`, `advisory.md`, and `federated_edge.md`. | REAL-CAPTURE |
| Table 3 | Curated seed bibliography in `manuscripts/P1/references.bib` | Positioning of the proposed architecture relative to works in the curated seed bibliography. External entries are characterised only at the scope indicated by their cited title and venue; no performance values or unstated system features are attributed to them. The final row states the design contribution of this paper. | REAL-CAPTURE |
| Table 4 | `eval/outputs/phase7/p7_typical/rounds.csv` | Federated decision-aggregation rounds for the synthetic scenario `p7_typical`. All values are illustrative, synthetic data generated by the Phase 7 runner. Source: `eval/outputs/phase7/p7_typical/rounds.csv`. Column headers match the CSV file. | REAL-CAPTURE |
| Table 5 | `eval/outputs/phase6/advisory_eval/gold_eval_results.csv` | Advisory gold-set evaluation records for synthetic questions across English (en), Hindi (hi), and Marathi (mr). All values are illustrative, synthetic data from the Phase 6 evaluation harness. Source: `eval/outputs/phase6/advisory_eval/gold_eval_results.csv`. Column headers match the CSV file. | REAL-CAPTURE |

### Table files

- `manuscripts/P1/tables/table1_modalities.tex`
- `manuscripts/P1/tables/table2_design_decisions.tex`
- `manuscripts/P1/tables/table3_comparison.tex`
- `manuscripts/P1/tables/table4_p7_rounds.tex`
- `manuscripts/P1/tables/table5_gold_eval.tex`

## Consistency check

- Every `\includegraphics` path in the manuscript points to an existing file in `manuscripts/P1/figures/`.
- Every figure has a `\caption` and a `\label`.
- Every table file has a `\caption` and a `\label`.
- Figure and table counts: 8 figures (5 captured PNGs and 3 registered Mermaid placeholders) and 5 tables.
