# Evidence map for Paper P6

## Manifest claim clause -> supporting files -> manuscript location
| Clause | Supporting files | Manuscript location |
|---|---|---|
| Retrieval-grounded advisory layer | advisory/generator_template.py; advisory/retriever.py | Sections 5, 6 |
| UrgencyDecision, ExplanationRecord, RiskAssessment inputs | docs/architecture/advisory.md; docs/architecture/economics.md | Section 3 |
| BM25 retrieval | advisory/retriever.py | Section 5 |
| Citation enforcement at load time | advisory/kb_loader.py | Section 4.2 |
| Template-based generation; faithfulness by construction | advisory/generator_template.py | Section 6.1, 6.2 |
| Template scaffolding in en/hi/mr; English-only KB | advisory/multilingual.py; advisory/config.yaml | Section 8.1 |
| Refusal as first-class outcome; four reasons | advisory/refusal.py | Section 7.2, Table 3 |
| Escalation-required branch tied to Phase 3 | advisory/refusal.py; docs/architecture/uncertainty.md (referenced) | Section 7.3 |
| Audit log | advisory/audit.py | Section 8.3 |
| LLM interface specified but not executed | advisory/generator_llm_interface.py | Section 6.4 |
| Synthetic gold set evaluation | advisory/eval/gold_set.yaml; eval/outputs/phase6/advisory_eval/* | Section 9 |
| Limitations | docs/limitations.md | Section 11 |

No CLAIM_UNSUPPORTED items.