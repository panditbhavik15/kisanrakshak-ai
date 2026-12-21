# KisanRakshak AI — Data Flow

This document traces one recommendation request from input ingestion to advisory output.

## Sequence diagram

```mermaid
sequenceDiagram
  participant U as User (farmer)
  participant UI as React UI
  participant Mock as Mock data (src/data/mock.ts)
  participant Inf as Simulated inference (setTimeout)
  participant Dec as Decision / risk level
  participant Esc as Escalation check
  participant Exp as Expert review
  participant Adv as Advisory output
  U->>UI: Upload leaf or pest-trap image
  UI->>Inf: Start analysis (timed delay)
  Inf->>Mock: Read simulatedDetection / simulatedPestResult
  Inf->>Dec: Disease / pest result + confidence
  Dec->>Mock: Read weather, crop stage, location, history
  Dec->>Esc: Check confidence threshold (60%)
  alt Low confidence
    Esc->>Exp: Route to expert / lab review
    Exp->>Adv: Corrected diagnosis
  else High confidence
    Esc->>Adv: Proceed with AI result
  end
  Dec->>Adv: Risk level and recommendation
  Adv-->>U: Advisory + follow-up
```

## Hop table

| # | Hop | Input | Processing file | Output | Known gaps |
|---|---|---|---|---|---|
| 1 | Image upload | Leaf / pest-trap image (browser object URL) | `src/pages/DiseaseDetection.tsx`, `src/pages/PestDetection.tsx`, `src/components/shared/UploadZone.tsx` | Preview URL | No image persistence; no real capture device integration |
| 2 | Simulated inference | Preview URL | `setTimeout` in detection pages; `simulatedDetection` / `simulatedPestResult` in `src/data/mock.ts` | Fixed disease / pest result | No real model; result is constant mock |
| 3 | Decision / risk | Detection result + context | `src/pages/RiskPrediction.tsx`, `src/pages/DiseaseDetection.tsx` | Risk level, severity | Risk values are hardcoded mock strings |
| 4 | Context join | Weather, crop stage, location, history | `src/data/mock.ts` (`weather`, `currentFarm`, `hotspots`, `riskTrend`) | Context factors | All context is mock; no live feeds |
| 5 | Escalation check | Confidence score | `src/pages/DiseaseDetection.tsx` (threshold 60%), `src/pages/ExpertValidation.tsx` | Route to expert / lab | Threshold is a UI constant, not a validated policy |
| 6 | Hotspot aggregation | Hotspot list | `src/pages/HotspotMap.tsx`, `src/pages/AdminDashboard.tsx` | Map markers, regional trends | Aggregation is over mock data |
| 7 | Advisory output | Risk + context + escalation | `src/pages/*`, `src/data/mock.ts` (`advisories`) | Advisory cards, follow-up | Advisories are static mock text |
path"