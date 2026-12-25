"""Deterministic baseline image classifiers with JSON model artifacts."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .calibration import softmax
from .features import FEATURE_VERSION


class BaseModel:
    model_type = "base"

    def __init__(self, image_size: int = 64):
        self.image_size = int(image_size)
        self.feature_version = FEATURE_VERSION
        self.classes_: list[str] = []
        self.mean_: np.ndarray | None = None
        self.scale_: np.ndarray | None = None
        self.temperature_: float = 1.0

    def _prepare_fit(self, X: np.ndarray, y: list[str]) -> tuple[np.ndarray, np.ndarray]:
        features = np.asarray(X, dtype=np.float32)
        if features.ndim != 2:
            raise ValueError("X must be a 2D feature matrix.")
        self.classes_ = sorted(set(y))
        if not self.classes_:
            raise ValueError("Training labels are empty.")
        self.mean_ = features.mean(axis=0).astype(np.float32)
        scale = features.std(axis=0).astype(np.float32)
        scale[scale < 1e-6] = 1.0
        self.scale_ = scale
        index = {label: i for i, label in enumerate(self.classes_)}
        encoded = np.array([index[label] for label in y], dtype=np.int64)
        return (features - self.mean_) / self.scale_, encoded

    def _standardize(self, X: np.ndarray) -> np.ndarray:
        features = np.asarray(X, dtype=np.float32)
        if features.ndim == 1:
            features = features[None, :]
        if self.mean_ is None or self.scale_ is None:
            raise ValueError("Model is not fitted.")
        return (features - self.mean_) / self.scale_

    def predict_logits(self, X: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def predict_proba(self, X: np.ndarray, temperature: float | None = None) -> np.ndarray:
        logits = self.predict_logits(X)
        t = self.temperature_ if temperature is None else float(temperature)
        return softmax(logits, t)

    def predict(self, X: np.ndarray) -> list[str]:
        probabilities = self.predict_proba(X)
        return [self.classes_[int(i)] for i in np.argmax(probabilities, axis=1)]

    def to_dict(self, metadata: dict | None = None) -> dict:
        raise NotImplementedError

    @classmethod
    def from_dict(cls, data: dict) -> "BaseModel":
        raise NotImplementedError


class NearestCentroidModel(BaseModel):
    model_type = "nearest_centroid"

    def __init__(self, image_size: int = 64):
        super().__init__(image_size)
        self.centroids_: np.ndarray | None = None

    def fit(self, X: np.ndarray, y: list[str]) -> "NearestCentroidModel":
        standardized, encoded = self._prepare_fit(X, y)
        centroids = []
        for class_index in range(len(self.classes_)):
            rows = standardized[encoded == class_index]
            centroids.append(rows.mean(axis=0))
        self.centroids_ = np.stack(centroids).astype(np.float32)
        return self

    def predict_logits(self, X: np.ndarray) -> np.ndarray:
        standardized = self._standardize(X)
        if self.centroids_ is None:
            raise ValueError("Model is not fitted.")
        distances = np.linalg.norm(
            standardized[:, None, :] - self.centroids_[None, :, :], axis=2
        )
        return (-0.5 * distances).astype(np.float64)

    def to_dict(self, metadata: dict | None = None) -> dict:
        return {
            "model_type": self.model_type,
            "image_size": self.image_size,
            "feature_version": self.feature_version,
            "classes": list(self.classes_),
            "mean": self.mean_.tolist() if self.mean_ is not None else [],
            "scale": self.scale_.tolist() if self.scale_ is not None else [],
            "temperature": self.temperature_,
            "centroids": self.centroids_.tolist() if self.centroids_ is not None else [],
            "metadata": metadata or {},
        }

    @classmethod
    def from_dict(cls, data: dict) -> "NearestCentroidModel":
        model = cls(image_size=int(data.get("image_size", 64)))
        model.classes_ = list(data["classes"])
        model.mean_ = np.asarray(data["mean"], dtype=np.float32)
        model.scale_ = np.asarray(data["scale"], dtype=np.float32)
        model.temperature_ = float(data.get("temperature", 1.0))
        model.centroids_ = np.asarray(data["centroids"], dtype=np.float32)
        return model


class SoftmaxLinearModel(BaseModel):
    model_type = "softmax_linear"

    def __init__(self, image_size: int = 64):
        super().__init__(image_size)
        self.weights_: np.ndarray | None = None
        self.bias_: np.ndarray | None = None

    def fit(
        self,
        X: np.ndarray,
        y: list[str],
        epochs: int = 320,
        learning_rate: float = 0.25,
        l2: float = 0.001,
    ) -> "SoftmaxLinearModel":
        standardized, encoded = self._prepare_fit(X, y)
        n_samples, n_features = standardized.shape
        n_classes = len(self.classes_)
        weights = np.zeros((n_features, n_classes), dtype=np.float64)
        bias = np.zeros(n_classes, dtype=np.float64)
        onehot = np.eye(n_classes, dtype=np.float64)[encoded]
        for _ in range(epochs):
            logits = standardized @ weights + bias
            probabilities = softmax(logits)
            gradient = (probabilities - onehot) / n_samples
            grad_w = standardized.T @ gradient + l2 * weights
            grad_b = gradient.sum(axis=0)
            weights -= learning_rate * grad_w
            bias -= learning_rate * grad_b
        self.weights_ = weights.astype(np.float32)
        self.bias_ = bias.astype(np.float32)
        return self

    def predict_logits(self, X: np.ndarray) -> np.ndarray:
        standardized = self._standardize(X)
        if self.weights_ is None or self.bias_ is None:
            raise ValueError("Model is not fitted.")
        return (standardized @ self.weights_ + self.bias_).astype(np.float64)

    def to_dict(self, metadata: dict | None = None) -> dict:
        return {
            "model_type": self.model_type,
            "image_size": self.image_size,
            "feature_version": self.feature_version,
            "classes": list(self.classes_),
            "mean": self.mean_.tolist() if self.mean_ is not None else [],
            "scale": self.scale_.tolist() if self.scale_ is not None else [],
            "temperature": self.temperature_,
            "weights": self.weights_.tolist() if self.weights_ is not None else [],
            "bias": self.bias_.tolist() if self.bias_ is not None else [],
            "metadata": metadata or {},
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SoftmaxLinearModel":
        model = cls(image_size=int(data.get("image_size", 64)))
        model.classes_ = list(data["classes"])
        model.mean_ = np.asarray(data["mean"], dtype=np.float32)
        model.scale_ = np.asarray(data["scale"], dtype=np.float32)
        model.temperature_ = float(data.get("temperature", 1.0))
        model.weights_ = np.asarray(data["weights"], dtype=np.float32)
        model.bias_ = np.asarray(data["bias"], dtype=np.float32)
        return model


MODEL_REGISTRY: dict[str, type[BaseModel]] = {
    "nearest_centroid": NearestCentroidModel,
    "softmax_linear": SoftmaxLinearModel,
}


def make_model(name: str, image_size: int = 64) -> BaseModel:
    if name not in MODEL_REGISTRY:
        available = ", ".join(sorted(MODEL_REGISTRY))
        raise ValueError(f"Unknown model '{name}'. Available models: {available}")
    return MODEL_REGISTRY[name](image_size=image_size)


def save_model(model: BaseModel, path: str | Path, metadata: dict | None = None) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = model.to_dict(metadata=metadata)
    target.write_text(json.dumps(payload, separators=(",", ":"), sort_keys=True), encoding="utf-8")
    return target


def load_model(path: str | Path) -> BaseModel:
    source = Path(path)
    data = json.loads(source.read_text(encoding="utf-8"))
    model_type = data.get("model_type")
    if model_type not in MODEL_REGISTRY:
        raise ValueError(f"Unknown model type in artifact: {model_type}")
    return MODEL_REGISTRY[model_type].from_dict(data)
