# KisanRakshak AI — Limitations

1. Mock / synthetic data: all inputs (images, weather, crop stage, location, outbreak history) are mock values. Consequence: research papers cannot claim empirical field performance.
2. No hardware validation: no sensor, camera capture pipeline, or field device is integrated or tested. Consequence: no claims about on-farm capture reliability.
3. No field trial: the system has not been deployed to or tested with real farms. Consequence: usability and adoption claims are unsupported.
4. No longitudinal deployment: no time-series of real farm outcomes exists. Consequence: follow-up and monitoring claims are illustrative only.
5. No benchmark evaluation: there is no evaluation harness or benchmark script in the repository. Consequence: no accuracy, precision, recall, or F1 claims can be made.
6. No real ML inference: disease and pest detection return fixed mock results after a timed delay. Consequence: no model performance claims; fusion and uncertainty phases are not yet implemented.
7. No backend or persistence: data lives in frontend mock modules; nothing is stored or served. Consequence: multi-user, sync, and scale claims are unsupported.
8. Thresholds are UI constants: the 60% escalation threshold is a frontend constant, not a validated policy. Consequence: escalation behaviour is illustrative.
9. Assumption A1 is FALSE: no Python backend (Flask/FastAPI/Django) exists; the project is a React/TypeScript/Vite frontend. Consequence: Phase 1 schemas are added as new Python modules without an existing backend consumer.
10. Assumption A2 is FALSE: no leaf-image classification model exists; detection is simulated. Consequence: inference interfaces are documented from mock data only.
11. Assumption A3 is TRUE with caveat: pest-trap pathway exists as UI and mock counts only, with no image analysis model.
12. Assumption A10 is TRUE: no evaluation harness or benchmark script exists.
path"