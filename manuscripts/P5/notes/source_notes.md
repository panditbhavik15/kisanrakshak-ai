# Source notes for Paper P5

- docs/architecture/twin.md: Mermaid flowchart and design decisions. Mermaid not rendered locally; Figure 1 redrawn in matplotlib.
- twin/rules.yaml: 10 rules, R1-R10. Antecedents, consequent, weight, confidence, source. Two rules cite Agrios 2005; eight are illustrative placeholders.
- twin/state.py: FieldState dataclass. Fields field_id, crop, crop_stage, geo, weather_window, disease_pressure, soil_proxy, last_updated, source.
- twin/updater.py: deterministic updater. Weather window keeps last N. Pressure decays by 0.95, then adds matched rule weights, capped at 1.0. Missing or unknown records are skipped with no imputation.
- twin/causal_graph.py: loads rules, requires source, evaluates antecedents, aggregates weights per effect.
- twin/explainer.py: deterministic narrative, top five factors by weight, empty-match branch.
- twin/config.yaml: weather_window_size 10, pressure_decay_per_step 0.95, pressure_ceiling 1.0, rules_path twin/rules.yaml.
- eval/outputs/phase4/twin_onset_extended: 20 timesteps, pressure min/mean/max 0.2925/0.9322/1.0000, 20 activations, top effects high_rust_pressure 7 and high_blight_pressure 13.
- eval/outputs/phase4/twin_stable: 20 timesteps, pressure 0.0000 throughout, 0 activations, no_matching_rules 20.
- eval/outputs/phase4/sweeps/rule_ablation.csv: 20 rows, 10 rules x 2 scenarios. Only R10 changes pressure in the onset scenario (-0.282).
- eval/outputs/phase4/sweeps/pressure_timeline.csv: 40 rows, 20 per scenario.
- eval/outputs/phase4/figures: active_rule_heatmap.png, explanation_factor_distribution.png, rule_ablation_impact.png, twin_pressure_timeline.png.
- docs/data_sources.md and docs/limitations.md: limitations reproduced in Section 10.