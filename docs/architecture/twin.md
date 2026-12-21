# KisanRakshak AI — Digital Twin and Causal Explainability

Risk scores without explanation are not actionable for farmers. The twin and causal attribution provide a design-level explanation contract.

## Diagram

```mermaid
flowchart LR
  REC[Records] --> UPD[FieldStateUpdater]
  UPD --> FS[FieldState]
  FS --> CG[Causal graph rules.yaml]
  CG --> EXP[Explainer]
  EXP --> EX[Explanation]
  EX --> ADV[Advisory surface planned]
```

## Design decisions

| Decision | Alternative | Why chosen |
|---|---|---|
| Rule-based causal graph | Learned causal model | Transparent, auditable, no training data |
| Deterministic template narrative | LLM generation | Reproducible, no external dependency |
| Rolling weather window | Full history | Bounded memory, recent focus |
| No imputation | Fill missing | Preserves data honesty |

## Causal provenance

Every rule in twin/rules.yaml carries a source field. Rules without a confident real citation use "illustrative_placeholder_pending_citation". No claim of validated causal inference is made.

## Limitations

- Synthetic causal graph, unvalidated rules.
- No field trial.
- No real causal identification.
