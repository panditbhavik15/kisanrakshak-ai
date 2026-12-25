"""Model-agnostic attribution with occlusion sensitivity.

Occlusion sensitivity is compatible with Grad-CAM in purpose: it shows which
image regions change the model's output. It is not proof of biological
causation or a confirmed disease location.
"""

from __future__ import annotations

import base64
import io

import numpy as np
from PIL import Image

from .features import extract_features_from_image
from .models import BaseModel

ATTRIBUTION_NOTE = (
    "Heatmaps show model attribution: regions whose occlusion changed this "
    "model's output most. They are not proof of biological causation or a "
    "confirmed disease location."
)


def _jet(values: np.ndarray) -> np.ndarray:
    v = np.clip(values, 0.0, 1.0)
    red = np.clip(1.5 - np.abs(4.0 * v - 3.0), 0.0, 1.0)
    green = np.clip(1.5 - np.abs(4.0 * v - 2.0), 0.0, 1.0)
    blue = np.clip(1.5 - np.abs(4.0 * v - 1.0), 0.0, 1.0)
    return np.stack([red, green, blue], axis=-1)


def _region_name(row: int, col: int, grid: int) -> str:
    vertical = "top" if row < grid / 3 else ("middle" if row < 2 * grid / 3 else "bottom")
    horizontal = "left" if col < grid / 3 else ("center" if col < 2 * grid / 3 else "right")
    return f"{vertical}-{horizontal}"


def occlusion_sensitivity(
    model: BaseModel, image: Image.Image, grid: int = 8
) -> dict:
    """Measure predicted-class probability drop when each image cell is occluded."""
    grid = max(2, min(int(grid), 16))
    work = image.convert("RGB")
    feature_size = model.image_size
    pixel_size = max(feature_size, grid * 8)
    work = work.resize((pixel_size, pixel_size), Image.Resampling.BILINEAR)

    base_probs = model.predict_proba(extract_features_from_image(work, feature_size)[None, :])[0]
    target_index = int(np.argmax(base_probs))
    base_probability = float(base_probs[target_index])

    heatmap = np.zeros((grid, grid), dtype=np.float64)
    cell_w = pixel_size / grid
    cell_h = pixel_size / grid
    occluder = tuple(int(v) for v in np.asarray(work, dtype=np.float32).mean(axis=(0, 1)))
    work_array = np.asarray(work).copy()

    for row in range(grid):
        for col in range(grid):
            occluded = work_array.copy()
            y0 = int(round(row * cell_h))
            y1 = max(y0 + 1, int(round((row + 1) * cell_h)))
            x0 = int(round(col * cell_w))
            x1 = max(x0 + 1, int(round((col + 1) * cell_w)))
            occluded[y0:y1, x0:x1, :] = occluder
            probs = model.predict_proba(
                extract_features_from_image(Image.fromarray(occluded), feature_size)[None, :]
            )[0]
            drop = base_probability - float(probs[target_index])
            heatmap[row, col] = max(0.0, drop)

    maximum = float(heatmap.max())
    normalized = heatmap / maximum if maximum > 0 else heatmap
    flat_order = np.argsort(heatmap.ravel())[::-1]
    total_drop = float(heatmap.sum())
    top_regions = []
    for flat_index in flat_order:
        value = float(heatmap.ravel()[flat_index])
        if value <= 0 or len(top_regions) >= 3:
            break
        row, col = divmod(int(flat_index), grid)
        top_regions.append(
            {
                "region": _region_name(row, col, grid),
                "row": row,
                "col": col,
                "probability_drop": round(value, 6),
                "share": round(value / total_drop, 4) if total_drop > 0 else 0.0,
            }
        )

    return {
        "method": "occlusion sensitivity (model-agnostic region attribution)",
        "grid": grid,
        "target_class": model.classes_[target_index],
        "base_probability": round(base_probability, 6),
        "max_probability_drop": round(maximum, 6),
        "total_probability_drop": round(total_drop, 6),
        "heatmap": [[round(float(v), 4) for v in row] for row in normalized],
        "top_regions": top_regions,
        "attribution_note": ATTRIBUTION_NOTE,
    }


def overlay_heatmap(image: Image.Image, heatmap: np.ndarray, size: int = 256) -> Image.Image:
    base = image.convert("RGB").resize((size, size), Image.Resampling.BILINEAR)
    heat = Image.fromarray((np.clip(heatmap, 0.0, 1.0) * 255).astype(np.uint8)).resize(
        (size, size), Image.Resampling.BILINEAR
    )
    values = np.asarray(heat, dtype=np.float32) / 255.0
    base_array = np.asarray(base, dtype=np.float32) / 255.0
    colors = _jet(values)
    alpha = (0.65 * np.clip(values * 1.6, 0.0, 1.0))[..., None]
    blended = base_array * (1.0 - alpha) + colors * alpha
    return Image.fromarray(np.clip(blended * 255.0, 0, 255).astype(np.uint8))


def explain_image(model: BaseModel, image: Image.Image, grid: int = 8) -> dict:
    """Return attribution data and an overlay PNG as bytes."""
    rgb = image.convert("RGB")
    result = occlusion_sensitivity(model, rgb, grid=grid)
    heat = np.asarray(result["heatmap"], dtype=np.float32)
    overlay = overlay_heatmap(rgb, heat)
    buffer = io.BytesIO()
    overlay.save(buffer, format="PNG")
    result["overlay_png_bytes"] = buffer.getvalue()
    return result


def explain_to_json(result: dict) -> dict:
    """Convert an explanation result to JSON-safe data (PNG as base64)."""
    output = {k: v for k, v in result.items() if k != "overlay_png_bytes"}
    overlay = result.get("overlay_png_bytes")
    if isinstance(overlay, (bytes, bytearray)):
        output["overlay_png_base64"] = base64.b64encode(bytes(overlay)).decode("ascii")
    return output
