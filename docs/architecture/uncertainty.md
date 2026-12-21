# KisanRakshak AI — Calibrated Uncertainty and Expert Escalation

Expert review is treated as an architectural component with a calibrated gate and a bounded budget, not an ad-hoc fallback.

## Diagram

```mermaid
flowchart LR
  RA[RiskAssessment] --> CAL[Calibration: TemperatureScaler]
  CAL --> GATE[EscalationGate]
  GATE <-> BUD[ReviewBudget]
  GATE --> AUD[AuditLog]
  AUD --> EXP[Expert review queue]
```

## Design decisions

| Decision | Alternative | Why chosen |
|---|---|---|
| Temperature scaling (single T) | Platt scaling | Simple, monotonic, one parameter |
| Bounded sliding-window budget | Unlimited escalation | Prevents expert overload |
| Abstain policy overrides budget | Budget-first | Safety: abstain always escalates |
| Audit log as JSONL | Database | No new infrastructure |

## Calibration provenance

Calibration is fitted on synthetic labels only. No field calibration performed.

## Limitations

- No field calibration data.
- No real expert workload data.
- No deployment telemetry.
- ECE reported is illustrative on synthetic labels.
