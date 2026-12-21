"""Scenario definition and loader."""

import os
from dataclasses import dataclass, field
from typing import Any

import yaml

from utils.schema_validator import validate_record

MODALITY_TO_SCHEMA = {
    "leaf_image": "leaf_image",
    "pest_trap": "pest_trap",
    "weather": "weather",
    "crop_stage": "crop_stage",
    "outbreak": "outbreak",
}


@dataclass
class Scenario:
    name: str
    omitted: list[str] = field(default_factory=list)
    timesteps: list[dict] = field(default_factory=list)

    def validate(self):
        for ts in self.timesteps:
            records = ts.get("records", {})
            for modality, record in records.items():
                schema_name = MODALITY_TO_SCHEMA.get(modality)
                if schema_name is None:
                    raise ValueError(f"Unknown modality: {modality}")
                res = validate_record(record, schema_name)
                if not res.ok:
                    raise ValueError(f"Schema validation failed for {modality}: {res.errors}")


def load_scenario(name: str, scenarios_dir: str = "sim/scenarios") -> Scenario:
    path = os.path.join(scenarios_dir, f"{name}.yaml")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Scenario not found: {path}")
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    scenario = Scenario(
        name=data.get("name", name),
        omitted=data.get("omitted", []) or [],
        timesteps=data.get("timesteps", []) or [],
    )
    scenario.validate()
    return scenario
