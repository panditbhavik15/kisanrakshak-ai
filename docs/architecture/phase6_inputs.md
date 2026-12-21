# Phase 6 inputs

- RiskAssessment fields consumed by advisory: assessment_id, risk_score, confidence, escalation_flag, explanation_ref, source.
- EscalationDecision fields: assessment_id, escalate, reason.
- UrgencyDecision fields: assessment_id, urgency_tier, tier_reason, cost_comparison, escalated_from_uncertainty, source.
- ExplanationRecord fields: assessment_id, top_factors, narrative.
- Phase 5 CSV headers: tornado.csv (source, base_risk, parameter, low_value, high_value, net_benefit_at_low, net_benefit_at_high, swing_abs); monte_carlo.csv (source, base_risk, trials, seed, mean, p05, p50, p95, fraction_positive); break_even.csv (source, crop_stage, risk_score, net_benefit_of_action_inr); tier_threshold_sweep.csv (source, treat_threshold, scenario, Monitor, Scout, Treat-now, Escalate, mean_net_benefit, escalate_rows).

Cross-validation figures proposed: tornado, monte_carlo, break_even.