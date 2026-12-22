# Source notes for Paper P6

## advisory.md
- Farmers need actionable sourced advice, not model outputs.
- Pipeline: UrgencyDecision, ExplanationRecord, RiskAssessment -> query builder -> BM25 retriever -> refusal policy -> template generator -> multilingual scaffolding -> AdvisoryResponse -> audit log.
- Template-based generator is the CI path; LLM-based generator is interface only.
- KB provenance: entries require non-empty citations.
- Multilingual scope: template scaffolding translated; KB content English-only.
- Limitations: synthetic questions, template-only generation, English KB, no farmer evaluation, no LLM path executed.

## advisory/config.yaml
- min_retrieval_score: 0.1 (illustrative)
- top_k: 3
- allowed_urgency_tiers: Monitor, Scout, Treat-now, Escalate
- supported_languages: en, hi, mr

## advisory/kb_loader.py
- Required fields: entry_id, crop, disease_or_pest, summary, recommended_action, urgency_tier, citation, source_type.
- Entries without citation are rejected at load time.
- Forbidden numeric claims: "probability", "accuracy".

## advisory/retriever.py
- Pure-Python BM25 (k1=1.5, b=0.75).
- Tokenizer: lowercase alphanumeric regex.
- Ranking: score desc, then entry_id asc.
- Empty query or top score <= 0 returns [].

## advisory/refusal.py
- Four refusal reasons: no_kb_match, low_retrieval_score, tier_not_covered, escalation_required.
- escalation_required ties to Phase 3 escalation signal.
- If escalated and no Treat-now/Escalate entry available, refusal.

## advisory/generator_template.py
- AdvisoryResponse fields: response_id, language, urgency_tier, text, citations, kb_entry_ids_used, refusal, refusal_reason, source="mock".
- Template inserts KB fields only; no free text generation.
- Citations list includes top entry and any retrieved entry with matching urgency tier.

## advisory/multilingual.py
- Labels translated for en, hi, mr.
- KB content remains English.

## advisory/audit.py
- Audit log records response_id, timestamp, language, urgency_tier, kb_entry_ids_used, citations, refusal, refusal_reason, query, top retriever entry/score, synthetic_note.

## advisory/generator_llm_interface.py
- LLM interface specified but not implemented. No LLM is instantiated or called.

## Gold eval
- 20 synthetic questions: 15 answerable, 5 refusal-expected.
- Languages: en, hi, mr.
- refusal_rate: 0.4 (8/20)
- faithfulness_rate: 1.0
- expected_entry_match_rate: 0.65
- Results are illustrative, synthetic.

## docs/limitations.md
- No field trial, no benchmark, no real ML inference, no farmer evaluation, synthetic data only.

## economics.md
- UrgencyDecision is an abstract input to P6. P6 does not include economics figures or results. docs/architecture/economics.md is cited as the source of UrgencyDecision field definitions.