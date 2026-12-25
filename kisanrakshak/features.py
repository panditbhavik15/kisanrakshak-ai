"""Image validation and deterministic handcrafted pixel features."""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

FEATURE_VERSION = "spatial_color_texture_v1"
MAX_IMAGE_BYTES = 12 * 1024 * 1024


class InvalidImageError(ValueError):
    """Raised when an uploaded or dataset image is not a usable image."""


def validate_image_bytes(data: bytes, max_bytes: int = MAX_IMAGE_BYTES) -> Image.Image:
    """Validate image bytes and return a loaded RGB image.

    Rejects empty data, oversized files, unsupported or corrupted files, and
    images with invalid dimensions.
    """
    if not data:
        raise InvalidImageError("The image file is empty.")
    if len(data) > max_bytes:
        raise InvalidImageError("The image is larger than the 12 MB limit.")
    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        with Image.open(io.BytesIO(data)) as image:
            image.load()
            width, height = image.size
            if width < 2 or height < 2 or width > 20000 or height > 20000:
                raise InvalidImageError("The image dimensions are not valid.")
            return image.convert("RGB")
    except InvalidImageError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError) as exc:
        raise InvalidImageError("The file is not a valid or readable image.") from exc


def validate_image_path(path: str | Path, max_bytes: int = MAX_IMAGE_BYTES) -> Image.Image:
    image_path = Path(path)
    if not image_path.is_file():
        raise InvalidImageError(f"Image file does not exist: {image_path}")
    if image_path.stat().st_size > max_bytes:
        raise InvalidImageError("The image is larger than the 12 MB limit.")
    return validate_image_bytes(image_path.read_bytes(), max_bytes=max_bytes)


def extract_features_from_image(image: Image.Image, size: int = 64) -> np.ndarray:
    """Extract a fixed-length feature vector from an RGB leaf image.

    The feature vector combines normalized RGB/HSV histograms, 4x4 spatial color
    means, and 4x4 gradient-magnitude texture statistics. It is deterministic
    and needs no training.
    """
    rgb = image.convert("RGB").resize((size, size), Image.Resampling.BILINEAR)
    arr = np.asarray(rgb, dtype=np.float32) / 255.0
    parts: list[np.ndarray] = []

    for channel in range(3):
        hist, _ = np.histogram(arr[:, :, channel], bins=8, range=(0.0, 1.0))
        parts.append(hist.astype(np.float32) / float(arr[:, :, channel].size))

    hsv = np.asarray(rgb.convert("HSV"), dtype=np.float32) / 255.0
    for channel in range(3):
        hist, _ = np.histogram(hsv[:, :, channel], bins=8, range=(0.0, 1.0))
        parts.append(hist.astype(np.float32) / float(hsv[:, :, channel].size))

    grid = 4
    cell = max(1, size // grid)
    for row in range(grid):
        for col in range(grid):
            block = arr[row * cell : (row + 1) * cell, col * cell : (col + 1) * cell, :]
            parts.append(block.mean(axis=(0, 1)).astype(np.float32))

    gray = arr @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    grad_y, grad_x = np.gradient(gray)
    magnitude = np.sqrt(grad_x * grad_x + grad_y * grad_y)
    for row in range(grid):
        for col in range(grid):
            block = magnitude[row * cell : (row + 1) * cell, col * cell : (col + 1) * cell]
            parts.append(np.array([block.mean(), block.std()], dtype=np.float32))

    vector = np.concatenate(parts).astype(np.float32)
    if not np.all(np.isfinite(vector)):
        raise InvalidImageError("The image could not be converted to finite features.")
    return vector


def extract_features(path: str | Path, size: int = 64) -> np.ndarray:
    return extract_features_from_image(validate_image_path(path), size=size)
