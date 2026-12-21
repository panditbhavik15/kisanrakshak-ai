diff --git a/README.md b/README.md
index 4b7b299..31959c9 100644
--- a/README.md
+++ b/README.md
@@ -4,10 +4,10 @@ Design and architecture research platform for early crop-health detection, risk
 
 ## Status
 
-Design and architecture research phase; no hardware validation, no field trials, no peer-reviewed publication yet.
+Design and architecture research phase; no hardware validation, no field trials, no peer-reviewed publication yet. Economic parameters are illustrative; no farm-budget or market-price field data is included.
 
-- Complete phases: 0 (architecture baseline), 1 (data contracts), 2 (fusion layer), 3 (calibrated uncertainty and escalation), 4 (digital twin and causal explainability).
-- Planned phases: 5 (economics and urgency), 6 (advisory), 7 (federated/review).
+- Complete phases: 0 (architecture baseline), 1 (data contracts), 2 (fusion layer), 3 (calibrated uncertainty and escalation), 4 (digital twin and causal explainability), 5 (economics and decision urgency).
+- Planned phases: 6 (advisory), 7 (federated/review).
 
 ## Architecture
 
@@ -32,6 +32,7 @@ Detailed diagrams live in docs/architecture/.
 | fusion | Multimodal late fusion | docs/architecture/fusion.md |
 | uncertainty | Calibration, gate, budget, audit | docs/architecture/uncertainty.md |
 | twin | Digital twin and causal explainer | docs/architecture/twin.md |
+| economics | Cost model, urgency tiers, sensitivity | docs/architecture/economics.md |
 | sim | Scenario runners | sim/README.md |
 | eval | Sweeps and outputs | eval/outputs/ |
 
@@ -73,6 +74,12 @@ Run one Phase 4 sim scenario:
 python -m sim.p4_runner --scenario twin_onset_extended --out eval/outputs/phase4/twin_onset_extended
 ```
 
+Run one Phase 5 sim scenario:
+
+```
+python -m sim.p5_runner --scenario p5_full_pipeline_typical --out eval/outputs/phase5/p5_full_pipeline_typical
+```
+
 ### Frontend (dashboard)
 
 1. Clone the repository
@@ -110,6 +117,12 @@ python -m sim.p4_runner --scenario twin_onset_extended --out eval/outputs/phase4
 
 See docs/limitations.md. Summary: no hardware, no field validation, synthetic calibration, synthetic causal rules, illustrative parameters.
 
+## Research artifacts map
+
+| Phase | Code paths |
+|---|---|
+| P5 | economics/, sim/ (Phase 5 scenarios), eval/outputs/phase5/ |
+
 ## Paper → code traceability
 
 See docs/paper_map.md (placeholder).
