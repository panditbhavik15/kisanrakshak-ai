# Phase 3 inputs

## RiskAssessment (schemas/risk_assessment.py)
- assessment_id: str (required)
- created_at: datetime (required, ISO8601)
- inputs_used: list[str] (required)
- inputs_missing: list[str] (required)
- risk_score: float (required, 0.0-1.0, ILLUSTRATIVE if mock)
- confidence: float (required, 0.0-1.0, ILLUSTRATIVE if mock)
- escalation_flag: bool (required)
- explanation_ref: str | None (optional)
- source: Literal["real","mock"] (required)

## validate_record signature
utils/schema_validator.py: validate_record(record: dict, schema_name: str) -> ValidationResult
ValidationResult fields: ok (bool), errors (list[str]), schema_version (str).

## Schema version
schemas/VERSION: 1.0.0

## Fusion entry point
fusion/risk_scorer.py: score(records: dict[str, Any], config_path: str = "fusion/config.yaml") -> RiskAssessment

## Sim runner call site
sim/runner.py: main() loads scenario, calls score per timestep.
sim/p3_runner.py (new): loops timesteps, calls score then calibrate/gate/budget/audit.

## Role model
Role identifier for expert: "expert" (src/types/index.ts, src/lib/role.tsx).
No notification/queue mechanism exists in the repo; escalation is UI-level only.

## Modality status
- leaf_image: MOCK
- pest_trap: MOCK
- weather: MOCK
- crop_stage: MOCK
- outbreak: MOCK
