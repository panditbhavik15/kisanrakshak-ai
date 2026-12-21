# KisanRakshak AI — Multimodal Fusion Layer

The fusion layer combines per-modality records into a single `RiskAssessment` with availability handling and a documented missing-modality policy.

## Diagram

```mermaid
flowchart LR
  M[Modalities: leaf_image, pest_trap, weather, crop_stage, outbreak] --> AP[Availability policy: degrade/abstain/reject]
  AP --> FS[Fusion strategy: WeightedLateFusion]
  FS --> RS[Risk scorer]
  RS --> RA[RiskAssessment]
```

## Design decisions

| Decision | Alternative considered | Why chosen |
|---|---|---|
| Late fusion (weighted average) | Early fusion of raw features | Keeps existing inference paths untouched; simpler availability handling |
| Degrade as default policy | Abstain or reject | Maximizes usefulness when a modality is missing |
| No imputation | Fill missing with defaults | Avoids inventing numbers |
| ILLUSTRATIVE weights in YAML | Learned weights | No training data or validation available |

## Limitations

- All inputs are mock/synthetic. No field validation.
- Per-modality scores are illustrative placeholders, not model outputs.
- No accuracy, precision, recall, or F1 claims are made.
