# Evidence map for Paper P5

| Manifest claim clause | Supporting files | Manuscript location |
|---|---|---|
| Lightweight derived-state digital twin | twin/state.py; twin/updater.py; docs/architecture/twin.md | Sections 4.1, 4.2 |
| FieldState updated deterministically from input records | twin/updater.py; twin/config.yaml | Section 4.3 |
| No imputation of missing values | twin/updater.py (skip branch) | Section 4.4 |
| Causal-rule graph derived from extension literature | twin/rules.yaml; twin/causal_graph.py | Sections 5.1, 5.3, 7 |
| Rules carry antecedents, consequent, weight, citation | twin/rules.yaml; twin/causal_graph.py | Section 5.3, Table 1 |
| Rules without source rejected at load time | twin/causal_graph.py | Section 5.5 |
| Contribution function monotone in antecedent satisfaction | twin/causal_graph.py (effect_for) | Section 5.4 |
| No rule matched handled explicitly | twin/explainer.py; twin/causal_graph.py | Section 5.6 |
| Deterministic explainer ranks matched rules by weight | twin/explainer.py | Section 6.3 |
| Narrative cites rule identifiers, no LLM | twin/explainer.py | Section 6.4 |
| ExplanationRecord schema | twin/explainer.py | Section 6.6, Table 3 |
| Two synthetic scenarios | eval/outputs/phase4/twin_onset_extended; eval/outputs/phase4/twin_stable | Section 8, Table 4 |
| Rule ablation | eval/outputs/phase4/sweeps/rule_ablation.csv | Section 8, Table 5 |
| Limitations reproduced | docs/limitations.md | Section 10 |

No CLAIM_UNSUPPORTED items. All claims map to files in the repository.