# Digital twin and causal explainability

KisanRakshak AI explains risk drivers, not just classification output. The twin is a lightweight, derived view of already-ingested records.

## Why Python

The research layer uses Python for schemas, validator, and tests. Python has the standard ecosystem for figures (matplotlib), statistics, and reproducible evaluation scripts that journals expect to be cited. Mixing research code into the TypeScript frontend would make code-to-claim traceability in the paper harder to defend.

## Architecture

```mermaid
flowchart LR
  records --> updater[FieldStateUpdater]
  updater --> state[FieldState]
  state --> graph[CausalGraph]
  graph --> explainer[CausalExplainer]
  explainer --> explanation[ExplanationRecord]
  explanation --> advisory[advisory surface]
```

## Design decisions

| Decision | Alternative | Why chosen |
|---|---|---|
| Dataclass FieldState | Pydantic model | Simpler, no extra dependency |
| EMA disease pressure | Physics-based model | Illustrative, no field data |
| Rule-based causal graph | Learned causal model | Citable, auditable |
| Deterministic explainer | LLM narrative | Reproducible |

## Rule provenance

- blight_humidity_stage -> Agrios GN. 2005. Plant Pathology. 5th ed. Elsevier.
- blight_leaf_wetness -> Agrios GN. 2005. Plant Pathology. 5th ed. Elsevier.
- rust_warm_humidity -> Strange RN, Scott PR. 2005. Plant Disease: A Threat to Global Food Security. Annual Review of Phytopathology 43:83-116.
- pressure_from_assessment -> Strange RN, Scott PR. 2005. Plant Disease: A Threat to Global Food Security. Annual Review of Phytopathology 43:83-116.
- blight_humidity_wetness -> Agrios GN. 2005. Plant Pathology. 5th ed. Elsevier.
- rust_stage_warm -> Agrios GN. 2005. Plant Pathology. 5th ed. Elsevier.
- blight_all_three -> Agrios GN. 2005. Plant Pathology. 5th ed. Elsevier.

## Limitations

No physics-based twin. No field sensor data. No validated causal model. Rules are illustrative design artifacts. All numbers come from mock or synthetic records.
