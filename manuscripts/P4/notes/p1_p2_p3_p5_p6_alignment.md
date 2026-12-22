# P1/P2/P3/P5/P6 alignment notes (Paper P4)

## Voice
Impersonal academic voice: "This paper specifies...", "The component sits...", "No field validation is claimed." Design-level framing: every quantitative output is illustrative and synthetic. Explicit scope statements in abstract and introduction. Limitations as numbered items; threats to validity as internal/external/construct/conclusion. Back matter: Declaration of Competing Interest, Data Availability Statement, CRediT as % TODO comments.

## Terminology
- "UrgencyDecision" (economics layer) is the input type to federation.
- "RiskAssessment", "ExplanationRecord" (companion papers).
- "FedAvg over decision statistics (not model weights)" qualified every time.
- "simulated clients" / "synthetic" required in abstract, intro, section 04.
- "privacy mechanism is specified, not formally verified".
- "measured on a development machine, not an edge device".

## Citation style
elsarticle-num, \cite{key}. Self-citation placeholders: pandit_p1..p6_preprint_pending. No fabricated citations; TODO_ placeholders tracked in citation_audit.md.

## P1 abstract excerpt (voice alignment)
"This paper presents KisanRakshak AI, an open decision-support architecture for crop disease and pest risk in smallholder agriculture... The contribution is architectural and design-level: all quantitative outputs are illustrative and synthetic, and no field validation, hardware deployment, farmer study, or predictive-performance claim is made."

## P3 abstract excerpt
"This paper specifies the calibration, escalation-gate, and bounded-review-budget component... The contribution is architectural and design-level: calibration is fitted on synthetic labels, the budget parameters are illustrative placeholders, and no field validation, expert workload study, or predictive-performance claim is made."

## P5 abstract excerpt
"This paper presents the digital-twin and explainability component... The twin is not a physics-based simulation... The paper does not perform causal inference in the sense of Pearl; the graph is a design artifact..."

## P6 abstract excerpt
"This paper presents the advisory layer... faithfulness is therefore guaranteed by construction... The contribution is architectural and design-level: all quantitative outputs are illustrative and synthetic..."

## P4 framing anchor (must appear verbatim)
"This paper proposes Federated Decision Aggregation (FDA): clients run the existing decision pipeline locally and transmit only decision statistics. Unlike federated learning, FDA does not aggregate model weights, does not exchange gradients, and does not perform model training. The privacy mechanism is specified, not formally verified; the clients are simulated; no real device or network is involved."
