# Phase 5 inputs

- RiskAssessment fields: assessment_id, risk_score, confidence, escalation_flag, source
- Explanation fields: assessment_id, top_factors, narrative
- EscalationDecision fields: assessment_id, escalate, reason, calibrated_confidence
- CropStage: stage, crop, sowing_date
- Schema version: 1.0.0
- Fusion config keys: weights, missing_modality_policy, confidence_floor
- Uncertainty config keys: threshold, budget, policy
- fusion.risk_scorer.score signature: score(records, config_path="fusion/config.yaml")
- twin updater: FieldStateUpdater.update(state, record)
- twin explainer: Explainer.explain(state, risk_assessment)