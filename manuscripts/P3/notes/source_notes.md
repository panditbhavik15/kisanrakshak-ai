# Source notes for Paper P3

## docs/architecture/uncertainty.md
- Component flow: RiskAssessment -> TemperatureScaler -> EscalationGate <-> ReviewBudget -> AuditLog -> expert review queue.
- Design decisions: temperature scaling (single T) over Platt scaling; bounded sliding-window budget over unlimited escalation; abstain policy overrides budget; JSONL audit log over database.
- Calibration provenance: fitted on synthetic labels only; no field calibration.
- Limitations: no field calibration data, no real expert workload data, no deployment telemetry, ECE illustrative on synthetic labels.

## uncertainty/config.yaml
- initial_temperature 1.0; threshold 0.75; window_size 100; max_reviews_per_window 20; policy degrade; calibration_source synthetic. All illustrative.

## uncertainty/calibration.py
- TemperatureScaler: single scalar T, grid search 0.05 to 10.0 step 0.01, minimizing binary cross-entropy.
- ConformalGate: optional wrapper, threshold from score quantile, alpha 0.1.
- expected_calibration_error: 10 bins, illustrative on synthetic labels.

## uncertainty/gate.py
- EscalationDecision dataclass with all required fields.
- Reason codes: abstain_policy, low_confidence, budget_exhausted, ok.
- Priority: incoming escalation flag grants review regardless of budget.

## uncertainty/budget.py
- Sliding window: reset when timestep outside current window.
- Hard cap: grant only if used < max.
- State: window_start, used, remaining, max.

## uncertainty/audit.py
- AuditLog appends assessment_id, timestamp, raw_confidence, calibrated_confidence, threshold, budget states, escalate, reason, note "illustrative, synthetic".
- write_jsonl returns record count.

## Phase 3 captures
- high_uncertainty_stream: 20 timesteps, escalation count 15, rate 0.75, reasons low_confidence 15 and ok 5, T 1.08, budget utilization 0.75, ECE before 0.0159, ECE after 0.0106.
- budget_constrained: 30 timesteps, escalation count 20, rate 0.6667, reasons low_confidence 20 and budget_exhausted 10, T 1.34, budget utilization 1.00, ECE before 0.0380, ECE after 0.0196.

## docs/data_sources.md and docs/limitations.md
- All inputs mock/synthetic; no hardware, field trial, longitudinal deployment, benchmark, real ML inference, backend, or persistence.
- Thresholds are UI constants, not validated policies.