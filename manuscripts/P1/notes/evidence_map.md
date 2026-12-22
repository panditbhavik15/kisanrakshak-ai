# Evidence map for the P1 manifest claim statement

The manifest claim statement is mapped clause by clause to repository files and manuscript locations. No clause is flagged CLAIM_UNSUPPORTED.

| Claim item from `docs/publication_manifest/P1.yaml` | Supporting repository file(s) | Manuscript location |
|---|---|---|
| Multi-factor crop disease and pest decision-support architecture | `docs/architecture/overview.md`, `docs/architecture/data_contracts.md`, `docs/data_sources.md`, `schemas/`, `fusion/availability.py` | Sections 3 and 4; Table 1 |
| Joins leaf and pest-trap observations with weather, crop stage, location, and historical outbreak context | `docs/data_sources.md`, `docs/architecture/data_contracts.md`, `docs/architecture/phase2_inputs.md`, `schemas/leaf_image.py`, `schemas/pest_trap.py`, `schemas/weather.py`, `schemas/crop_stage.py`, `schemas/outbreak.py`, `schemas/common.py`, `fusion/late_fusion.py` | Section 3; Section 4.1-4.3; Table 1 |
| Routes low-confidence cases through a calibrated escalation gate | `docs/architecture/uncertainty.md`, `uncertainty/calibration.py`, `uncertainty/gate.py`, `eval/outputs/phase3/high_uncertainty_stream/decisions.csv`, `eval/outputs/phase3/budget_constrained/decisions.csv` | Section 4.4; Section 6; Figure 4 |
| Bounded expert-review budget and an audit log | `docs/architecture/uncertainty.md`, `uncertainty/budget.py`, `uncertainty/audit.py`, `uncertainty/config.yaml`, `eval/outputs/phase3/*/audit.jsonl` | Section 4.4; Section 5.4; Section 6 |
| Explains risk through a rule-based digital twin | `docs/architecture/twin.md`, `twin/rules.yaml`, `twin/updater.py`, `twin/explainer.py`, `eval/outputs/phase4/twin_onset_extended/twin_state.csv`, `eval/outputs/phase4/figures/twin_pressure_timeline.png` | Section 4.5; Section 5.7; Section 9; Figure 5 |
| Maps risk to an urgency tier with an inspectable economic model | `docs/architecture/economics.md`, `economics/cost_model.py`, `economics/urgency.py`, `economics/config.yaml`, `economics/params_provenance.yaml`, `eval/outputs/phase5/p5_full_pipeline_typical/decisions_phase5.csv`, `eval/outputs/phase5/_features/f1_tier_ladder.png` | Section 4.6; Section 5.7; Section 9; Figure 6 |
| Delivers template-grounded, role-aware, multilingual advisory scaffolding | `docs/architecture/advisory.md`, `advisory/retriever.py`, `advisory/refusal.py`, `advisory/generator_template.py`, `advisory/multilingual.py`, `advisory/generator_llm_interface.py`, `src/types/index.ts`, `src/lib/role.tsx`, `src/i18n/LanguageContext.tsx`, `src/i18n/translations.ts`, `eval/outputs/phase6/advisory_eval/gold_eval_results.csv` | Section 4.7; Section 5.5; Section 8; Table 5 |
| Federated decision-aggregation design (manifest figure/table context, not in the claim sentence) | `docs/architecture/federated_edge.md`, `federated/`, `eval/outputs/phase7/p7_typical/rounds.csv`, `eval/outputs/phase7/figures/epsilon_sweep.png` | Section 4.8; Section 5.6; Section 7; Figure 8; Table 4 |
| Implemented as an open research artifact with deterministic simulation runners | `sim/`, `benchmark/`, `eval/`, `scripts/reproduce_all.sh`, `docker/Dockerfile.research`, `.github/workflows/ci.yml`, `tests/`, `eval/outputs/phase2` through `phase7` captures | Section 4.1; Section 4.9; Section 9; Section 12 |
| All quantitative outputs are illustrative and synthetic; no field validation is claimed | `docs/limitations.md`, `docs/data_sources.md`, `README.md`, all figure captions, CSV source labels, `docs/architecture/fusion.md` | Abstract; Sections 4, 9, 10, 12; all figure and table captions |

## Claim wording check

The abstract restates the same claim in compressed form: multi-factor inputs, availability-aware fusion, calibrated escalation gate with bounded review budget and audit log, rule-based twin, inspectable economic tier model, template-grounded role-aware multilingual advisory, deterministic simulation harness, illustrative/synthetic outputs, and no field validation claim. The conclusion restates the same contribution without adding new claims.

Result: every clause in the manifest claim statement appears in the manuscript and is traceable to repository files. No CLAIM_UNSUPPORTED flags.
