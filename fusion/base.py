"""Abstract base classes for fusion strategies and availability policies.

This is a design-level abstraction. No accuracy or performance claims are made.
"""

from abc import ABC, abstractmethod
from typing import Any


class FusionStrategy(ABC):
    """Abstract fusion strategy.

    Combines per-modality records into a single risk assessment dict.
    This is a design-level abstraction; no accuracy claims are made.
    """

    @abstractmethod
    def fuse(self, records: dict[str, Any]) -> dict:
        """Fuse *records* (modality name -> record dict) into a result dict."""
        raise NotImplementedError


class AvailabilityPolicy(ABC):
    """Abstract availability policy.

    Decides which records are usable and which modalities are missing.
    This is a design-level abstraction; no accuracy claims are made.
    """

    @abstractmethod
    def handle(self, records: dict[str, Any]) -> tuple[dict, list[str], list[str]]:
        """Return (usable_records, inputs_used, inputs_missing)."""
        raise NotImplementedError
