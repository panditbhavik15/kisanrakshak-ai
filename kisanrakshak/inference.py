"""Single-image prediction with calibration, uncertainty and abstention."""

from __future__ import annotations

from PIL import Image

from .calibration import ABSTAIN_MESSAGE, normalized_entropy, softmax
from .explain import explain_image, explain_to_json
from .features import extract_features_from_image
from .models import BaseModel

CALIBRATION_NOTE = (
    "Calibrated confidence is an estimate from a small public sample. "
    "It is not a guarantee that the prediction is correct."
)


def predict_image(
    model: BaseModel,
    image: Image.Image,
    threshold: float = 0.6,
    explain: bool = False,
    grid: int = 8,
) -> dict:
    """Run one prediction and return a JSON-serializable response."""
    threshold = float(threshold)
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be between 0 and 1.")
    if not model.classes_:
        raise ValueError("Model artifact has no classes.")

    features = extract_features_from_image(image, size=model.image_size)
    logits = model.predict_logits(features[None, :])
    calibrated = model.predict_proba(features[None, :])[0]
    raw = softmax(logits, 1.0)[0]

    best_index = int(calibrated.argmax())
    label = model.classes_[best_index]
    confidence = float(calibrated[best_index])
    raw_index = int(raw.argmax())
    raw_confidence = float(raw[raw_index])
    # A threshold of 1.0 means "never accept": no calibrated score is certainty.
    abstained = confidence < threshold or threshold >= 1.0

    order = list(map(int, calibrated.argsort()[::-1]))
    top_k = [
        {
            "label": model.classes_[i],
            "probability": round(float(calibrated[i]), 6),
            "raw_probability": round(float(raw[i]), 6),
        }
        for i in order[:5]
    ]

    result = {
        "model": model.model_type,
        "prediction": label,
        "prediction_index": best_index,
        "raw_prediction": model.classes_[raw_index],
        "raw_confidence": round(raw_confidence, 6),
        "calibrated_confidence": round(confidence, 6),
        "uncertainty_score": round(1.0 - confidence, 6),
        "entropy": normalized_entropy(calibrated),
        "temperature": round(float(model.temperature_), 6),
        "threshold": round(threshold, 6),
        "abstained": abstained,
        "abstain_message": ABSTAIN_MESSAGE if abstained else None,
        "calibration_note": CALIBRATION_NOTE,
        "top_k": top_k,
    }

    if explain:
        explanation = explain_image(model, image, grid=grid)
        result["explanation"] = explain_to_json(explanation)

    return result
