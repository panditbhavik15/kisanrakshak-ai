# Evidence map for Paper P3

The P3 claim statement is mapped clause by clause to repository files and manuscript locations. No clause is unsupported.

| Claim clause | Supporting files | Manuscript location |
|---|---|---|
| Calibration, escalation-gate, and bounded-review-budget component downstream of RiskAssessment | docs/architecture/uncertainty.md; uncertainty/calibration.py; uncertainty/gate.py; uncertainty/budget.py; uncertainty/audit.py | Sections 4, 5, 6, 7 |
| Temperature scaling applied to raw confidences | uncertainty/calibration.py; docs/architecture/uncertainty.md | Section 4.1 |
| Deterministic escalation gate with explicit reason code | uncertainty/gate.py; uncertainty/gate.py EscalationDecision | Sections 5.1, 5.2 |
| Hard review-budget cap over a sliding window | uncertainty/budget.py; docs/architecture/uncertainty.md | Sections 6.1, 6.2 |
| JSONL audit log for every decision | uncertainty/audit.py | Section 7 |
| Upstream abstention overrides budget for safety | uncertainty/gate.py priority rule | Section 5.3 |
| Open research artifact with deterministic simulation runners | sim/p3_runner.py; eval/outputs/phase3; tests/test_uncertainty.py; tests/test_sim_p3.py | Sections 8, 10 |
| Quantitative outputs illustrative and synthetic; no field calibration, workload, or deployment telemetry | docs/limitations.md; docs/data_sources.md; uncertainty/calibration.py docstrings; Phase 3 summaries | Abstract; Sections 4, 8, 10 |

Result: every clause in the claim statement appears in the manuscript and is traceable to repository files. No unsupported-claim flags are present.