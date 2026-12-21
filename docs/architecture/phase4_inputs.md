# Phase 4 inputs

## RiskAssessment (schemas/risk_assessment.py)
- assessment_id: str
- created_at: datetime
- inputs_used: list[str]
- inputs_missing: list[str]
- risk_score: float (0..1, illustrative)
- confidence: float (0..1, illustrative)
- escalation_flag: bool
- explanation_ref: str | None
- source: Literal["real","mock"]

## EscalationDecision (uncertainty/gate.py)
- assessment_id: str
- raw_confidence: float
- calibrated_confidence: float
- threshold: float
- budget_state_before: dict
- budget_state_after: dict
- escalate: bool
- reason: str

## Sim runner call sites
- sim/runner.py: main() (Phase 2)
- sim/p3_runner.py: main() (Phase 3)
- sim/p4_runner.py: main() (Phase 4, new)

## Role identifier for expert
- "expert" (src/types/index.ts, src/lib/role.tsx). No queue/notification mechanism exists.

## Modality status
- leaf_image: MOCK
- pest_trap: MOCK
- weather: MOCK
- crop_stage: MOCK
- outbreak: MOCK
