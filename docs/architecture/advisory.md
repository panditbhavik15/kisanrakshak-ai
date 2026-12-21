# Advisory layer

Farmers need actionable sourced advice, not model outputs.

```mermaid
flowchart LR
  A[UrgencyDecision] --> Q[Query builder]
  B[ExplanationRecord] --> Q
  C[RiskAssessment] --> Q
  Q --> R[BM25 retriever]
  R --> P[Refusal policy]
  P --> G[Template generator]
  G --> M[Multilingual scaffolding]
  M --> A2[Advisory output]
  A2 --> AU[Audit log]
```

Design decisions: template-based generator is the CI path; LLM-based generator is interface only.

Knowledge base provenance: entries require non-empty citations.

Multilingual scope: template scaffolding translated; KB content English-only.

Why Python: canonical pipeline. Why R: statistical verification only, not pipeline.

Limitations: synthetic questions, template-only generation, English KB, no farmer evaluation, no LLM path executed.