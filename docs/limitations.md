# KisanRakshak AI — Limitations

The list below applies to the original farmer-facing mock workflow. Phase 9 adds a research engine that resolves some evaluation gaps for that engine only. It does not validate the farmer workflow, add hardware, or create field evidence.

1. Mock / synthetic data: all inputs in the farmer app (images, weather, crop stage, location, outbreak history) are mock values. Consequence: research papers cannot claim empirical field performance from that workflow.
2. No hardware validation: no sensor, camera capture pipeline, or field device is integrated or tested. Consequence: no claims about on-farm capture reliability.
3. No field trial: the system has not been deployed to or tested with real farms. Consequence: usability and adoption claims are unsupported.
4. No longitudinal deployment: no time-series of real farm outcomes exists. Consequence: follow-up and monitoring claims are illustrative only.
5. No benchmark evaluation in the farmer workflow: the mock prediction path has no evaluation harness. Consequence: no accuracy, precision, recall, or F1 claims can be made for that mock path.
6. No real ML inference in the farmer workflow: disease and pest detection return fixed mock results after a timed delay. Consequence: no model performance claims for that path.
7. No persistence: farmer app data lives in frontend mock modules; nothing is stored or served. Consequence: multi-user, sync, and scale claims are unsupported.
8. Thresholds are UI constants in the farmer app: the 60% escalation threshold is a frontend constant, not a validated policy. Consequence: escalation behaviour there is illustrative.
9. Assumption A1 is FALSE for the farmer app: there is no Python web backend for it. Phase 9 adds a separate local research API for evaluation demos.
10. Assumption A2 is FALSE for the farmer app: no leaf-image classification model is connected to it; detection is simulated. Phase 9 adds lightweight baselines for research evaluation only.
11. Assumption A3 remains TRUE with caveat: pest-trap pathway exists as UI and mock counts only, with no image analysis model.
12. Assumption A10 was TRUE before Phase 9: there was no evaluation harness. Phase 9 adds an evaluation harness for its own baselines.

## Phase 9 research engine limitations

1. **Small public sample.** The bundled subset has 150 PlantVillage training images, 60 PlantVillage test images, and 17 PlantDoc test images. Metrics verify the pipeline; they are not a benchmark and do not support broad performance claims.
2. **Missing classes in PlantDoc.** The bundled PlantDoc subset has only `early_blight` and `late_blight`. Missing classes are reported and excluded from macro averages. Predictions outside present labels lower accuracy and are listed separately.
3. **Split quality.** The PlantVillage split is deterministic by filename and is not verified with the upstream leaf-group metadata. Near-duplicate leaves may appear across train and test splits.
4. **Baseline models only.** `nearest_centroid` and `softmax_linear` use handcrafted color/spatial/texture features. They are not deep CNNs and are not deployed diagnostic models. No retraining of a production model was performed.
5. **Domain-shift scope.** PlantVillage versus PlantDoc is one small domain shift. It does not establish robustness or optimality.
6. **Calibration scope.** Temperature scaling is fitted on a held-out part of the training split only and is not farm-validated. Calibrated confidence, uncertainty scores and abstention are not guarantees of correctness.
7. **Attribution is not causation.** Occlusion sensitivity shows which image regions changed the model output. It is compatible with Grad-CAM in purpose, not a biological explanation or a confirmed lesion location.
8. **Timing and memory scope.** Inference time includes feature extraction on one CPU and varies by hardware and load. Peak fit memory uses `tracemalloc`, not full process memory.
9. **Local API only.** The stdlib API server has no authentication, no rate limiting and no TLS. Use it only on `127.0.0.1` for development.
10. **No field or regulatory validation.** No field trial, expert adjudication, clinical/agricultural diagnostic validation or regulatory review was performed.
