# Economics and decision urgency

## Problem

A farmer needs an actionable tier, not a probability. The tier must be defensible with a cost model that a reviewer can inspect.

## Pipeline

```mermaid
flowchart LR
  inputs[Inputs] --> fusion[score]
  fusion --> gate[uncertainty gate]
  gate --> twin[explain]
  twin --> compare[economics.compare]
  compare --> decide[economics.decide_tier]
  decide --> out[UrgencyDecision]
```

## Decision table

| Condition | Tier | Reason |
|---|---|---|
| escalation_decision.escalate is True | Escalate | uncertainty_escalation |
| risk_score >= treat threshold | Treat-now | risk_above_treat_threshold |
| net_benefit_of_action_inr > 0 | Scout | positive_net_benefit_but_below_treat_threshold |
| risk_score >= monitor threshold | Monitor | risk_between_monitor_and_scout |
| otherwise | Monitor | risk_below_monitor_threshold |

## Cost formulas (plain algebra)

- expected_loss_if_no_action = risk_score * expected_loss_fraction * crop_value * area
- action_cost = treatment_cost * area
- expected_loss_if_action = expected_loss_if_no_action * (1 - post_treatment_residual_fraction)
- net_benefit = expected_loss_if_no_action - expected_loss_if_action - action_cost
- break_even_risk_score = action_cost / (expected_loss_fraction * crop_value * area), clamped to [0,1]

## Parameter provenance

Every parameter in economics/config.yaml appears in economics/params_provenance.yaml tagged ILLUSTRATIVE — no literature source.

## Why Python

Python is the single canonical pipeline language for reproducibility and citation.

## Limitations

Illustrative parameters, no field economic data, no farm-budget validation, no behavioural evaluation with farmers. All numbers are synthetic.