"""Availability policy for missing modalities."""

from typing import Any

from .base import AvailabilityPolicy

ALL_MODALITIES = ["crop_stage", "leaf_image", "outbreak", "pest_trap", "weather"]


class MissingModalityPolicy(AvailabilityPolicy):
    """Policy for handling missing modalities.

    Options:
      - "degrade": proceed with whatever is present.
      - "abstain": caller should produce an assessment with escalation_flag=True
        and no computed risk score.
      - "reject": raise ValueError when any required modality is missing.

    Default policy is "degrade". No imputation is performed.
    """

    def __init__(self, policy: str = "degrade", required_modalities=None):
        if policy not in ("degrade", "abstain", "reject"):
            raise ValueError(f"Unknown policy: {policy}")
        self.policy = policy
        self.required_modalities = list(required_modalities) if required_modalities else list(ALL_MODALITIES)

    def handle(self, records: dict[str, Any]) -> tuple[dict, list[str], list[str]]:
        present = [m for m in ALL_MODALITIES if m in records and records.get(m) is not None]
        missing = [m for m in ALL_MODALITIES if m not in present]

        if self.policy == "reject":
            required_missing = [m for m in self.required_modalities if m in missing]
            if required_missing:
                raise ValueError(f"Required modalities missing: {required_missing}")

        usable = {m: records[m] for m in present}
        inputs_used = sorted(present)
        inputs_missing = sorted(missing)
        return usable, inputs_used, inputs_missing
