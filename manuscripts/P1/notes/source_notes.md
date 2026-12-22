# Source notes for Paper P1

Working notes from reading the repository documentation and code before drafting. This file is a working artifact and not part of the manuscript.

## Evidence base read

- `docs/publication_manifest/P1.yaml` (manifest fields and referenced paths)
- `docs/architecture/overview.md` (component list, Mermaid component diagram, frontend-only status)
- `docs/architecture/data_flow.md` (seven-hop table and Mermaid sequence diagram)
- `docs/architecture/data_contracts.md` (input paths to schema mapping)
- `docs/architecture/fusion.md` (late fusion, degrade policy, no imputation, illustrative weights)
- `docs/architecture/uncertainty.md` (temperature scaling, gate, sliding-window budget, abstain override, JSONL audit)
- `docs/architecture/twin.md` (rule-based causal graph, deterministic narrative, rolling window, no imputation)
- `docs/architecture/economics.md` (cost formulas, urgency tiers, illustrative provenance)
- `docs/architecture/advisory.md` (BM25 retrieval, refusal, template generator, multilingual scaffolding, English-only KB, roles)
- `docs/architecture/federated_edge.md` (federated decision aggregation, no model training claim, Laplace DP illustrative)
- `docs/architecture/phase2_inputs.md` through `phase7_inputs.md` and summaries (schema fields, runner call sites, configuration keys)
- `docs/data_sources.md` (all six modalities are MOCK)
- `docs/limitations.md` (12 limitation items, assumptions A1-A3 and A10)
- `docs/plan.md`, `README.md`, and `docs/reports/phase-*-loop-history.md`
- `eval/outputs/phase2/` through `eval/outputs/phase7/` captured summaries, CSVs, and figures
- `fusion/`, `uncertainty/`, `twin/`, `economics/`, `advisory/`, `federated/`, `sim/`, `schemas/`, `utils/`, `docker/`, `scripts/reproduce_all.sh`

## Key design facts used in the manuscript

- All six input modalities are mock or synthetic; no backend, hardware, or field deployment exists.
- Fusion consumes five modality records (`leaf_image`, `pest_trap`, `weather`, `crop_stage`, `outbreak`); location/geospatial enters through the `GeoPoint` contract and hotspot/federated context.
- Fusion weights are illustrative (leaf 0.30, pest 0.20, weather 0.25, crop stage 0.15, outbreak 0.10); missing policy default is `degrade`; no imputation; weights renormalize over present modalities.
- Uncertainty uses single-parameter temperature scaling, threshold 0.75 and sliding-window budget (window 100, max 20 reviews) as illustrative values; abstain overrides budget; audit is JSONL.
- Twin uses rule-based causal rules with source fields and deterministic template narrative.
- Economics uses plain algebra, illustrative parameters, and tier thresholds monitor 0.30, scout 0.50, treat 0.75.
- Advisory uses BM25 retrieval, refusal policy, template generator, English/Hindi/Marathi scaffolding, English-only KB, role model farmer/extension worker/expert/admin.
- Federated layer is decision aggregation (FedAvg over aggregate counts), not federated model training; Laplace DP is illustrative and not formally verified.
- `eval/outputs/phase2` through `phase7` contain deterministic synthetic captures; Phase 2 fusion tests in `eval/outputs/phase2/_captures/03_fusion_tests.txt` list 20 tests.

## Constraints carried into drafting

- No accuracy, precision, recall, F1, or field-performance claims.
- No fabricated citations; use only the eight-entry curated seed bibliography and visible `TODO_` placeholders.
- Impersonal voice; no first-person plural.
- Mermaid diagrams without existing PNG captures become clearly marked placeholders and are registered.
- All synthetic outputs and figures are labelled illustrative, synthetic in captions.
