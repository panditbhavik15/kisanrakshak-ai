# Source notes (Paper P7)

- docs/architecture/economics.md: cost formulas, decision table, provenance note.
- economics/config.yaml: 13 illustrative parameters (incl. thresholds, sensitivity ranges).
- economics/params_provenance.yaml: every parameter tagged ILLUSTRATIVE — no literature source.
- economics/cost_model.py: CostComparison dataclass, compare(), load_config_dict().
- economics/urgency.py: UrgencyDecision, decide_tier(), priority rules.
- economics/sensitivity.py: tornado_analysis, monte_carlo, break_even_sweep.
- economics/provenance.py: load_config, check_provenance.
- eval/outputs/phase5/p5_full_pipeline_typical/summary.txt: 12 timesteps, Scout 11 / Monitor 1, mean 2601.79, 0 escalations.
- eval/outputs/phase5/p5_full_pipeline_escalation_heavy/summary.txt: 15 timesteps, Scout 6 / Treat-now 4 / Escalate 5, mean 3360.32, 5 escalations.
- eval/outputs/phase5/sweeps/tornado.csv, monte_carlo.csv, break_even.csv, tier_threshold_sweep.csv.
- docs/data_sources.md, docs/limitations.md.
- docs/plan.md, README.md.
