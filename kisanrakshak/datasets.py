"""Dataset loading, provenance, splitting, imbalance and leakage checks."""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


class DatasetError(ValueError):
    """Raised when a configured dataset cannot be loaded."""


@dataclass(frozen=True)
class Sample:
    path: Path
    label: str
    dataset: str
    sha256: str


@dataclass
class Dataset:
    name: str
    root: Path
    domain: str = "unspecified"
    source: str = "unspecified"
    license_text: str = "unspecified"
    samples: list[Sample] = field(default_factory=list)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_image_folder(
    name: str,
    root: str | Path,
    domain: str = "unspecified",
    source: str = "unspecified",
    license_text: str = "unspecified",
) -> Dataset:
    """Load an ImageFolder-style dataset: root/<class>/<image>."""
    root_path = Path(root)
    if not root_path.is_dir():
        raise DatasetError(f"Dataset '{name}' root does not exist: {root_path}")

    samples: list[Sample] = []
    for class_dir in sorted(p for p in root_path.iterdir() if p.is_dir()):
        if class_dir.name.startswith("."):
            continue
        for image_path in sorted(class_dir.rglob("*")):
            if image_path.is_file() and image_path.suffix.lower() in IMAGE_EXTENSIONS:
                samples.append(
                    Sample(
                        path=image_path,
                        label=class_dir.name,
                        dataset=name,
                        sha256=file_sha256(image_path),
                    )
                )

    if not samples:
        raise DatasetError(
            f"Dataset '{name}' has no images. Expected root/<class>/*.jpg|png under {root_path}"
        )
    return Dataset(
        name=name,
        root=root_path,
        domain=domain,
        source=source,
        license_text=license_text,
        samples=samples,
    )


def class_counts(samples: Iterable[Sample]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for sample in samples:
        counts[sample.label] = counts.get(sample.label, 0) + 1
    return dict(sorted(counts.items()))


def summarize_dataset(samples: list[Sample], imbalance_threshold: float = 2.0) -> dict:
    counts = class_counts(samples)
    total = len(samples)
    if counts:
        largest = max(counts.values())
        smallest = min(counts.values())
        ratio = largest / smallest if smallest else 0.0
    else:
        largest = smallest = 0
        ratio = 0.0
    return {
        "images": total,
        "classes": sorted(counts),
        "class_counts": counts,
        "class_count": len(counts),
        "largest_class": largest,
        "smallest_class": smallest,
        "imbalance_ratio": round(ratio, 4),
        "imbalanced": bool(smallest > 0 and ratio > imbalance_threshold),
        "imbalance_threshold": imbalance_threshold,
    }


def deduplicate_samples(samples: Iterable[Sample]) -> tuple[list[Sample], list[Sample]]:
    """Return (unique, duplicates) by file SHA-256, preserving first occurrence."""
    unique: list[Sample] = []
    duplicates: list[Sample] = []
    seen: set[str] = set()
    for sample in samples:
        if sample.sha256 in seen:
            duplicates.append(sample)
        else:
            seen.add(sample.sha256)
            unique.append(sample)
    return unique, duplicates


def stratified_split(
    samples: list[Sample], calibration_fraction: float = 0.2, seed: int = 42
) -> tuple[list[Sample], list[Sample]]:
    """Split into fit and calibration samples per class with a fixed seed."""
    if not 0.0 <= calibration_fraction < 0.5:
        raise DatasetError("calibration_fraction must be in [0, 0.5)")
    rng = random.Random(seed)
    fit: list[Sample] = []
    calibration: list[Sample] = []
    by_label: dict[str, list[Sample]] = {}
    for sample in samples:
        by_label.setdefault(sample.label, []).append(sample)

    for label in sorted(by_label):
        group = list(by_label[label])
        rng.shuffle(group)
        if calibration_fraction <= 0 or len(group) < 2:
            n_cal = 0
        else:
            n_cal = int(round(len(group) * calibration_fraction))
            n_cal = max(1, min(n_cal, len(group) - 1))
        calibration.extend(group[:n_cal])
        fit.extend(group[n_cal:])

    fit.sort(key=lambda s: s.path.as_posix())
    calibration.sort(key=lambda s: s.path.as_posix())
    return fit, calibration


def remove_leakage(
    train_hashes: set[str], samples: Iterable[Sample]
) -> tuple[list[Sample], list[dict]]:
    """Remove evaluation samples whose exact file also appears in training data."""
    clean: list[Sample] = []
    leaks: list[dict] = []
    for sample in samples:
        if sample.sha256 in train_hashes:
            leaks.append(
                {
                    "dataset": sample.dataset,
                    "path": sample.path.as_posix(),
                    "label": sample.label,
                    "reason": "exact duplicate of a training/calibration image",
                }
            )
        else:
            clean.append(sample)
    return clean, leaks


def missing_classes(model_classes: Iterable[str], present_classes: Iterable[str]) -> list[str]:
    present = set(present_classes)
    return sorted(c for c in set(model_classes) if c not in present)
