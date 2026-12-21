"""Cost comparison model for Phase 5 decision urgency.

Formulas (plain algebra, all values illustrative/synthetic):

  expected_loss_if_no_action = risk_score * expected_loss_fraction *
                               crop_value_per_hectare * area_hectares
  action_cost = treatment_cost_per_hectare * area_hectares
  expected_loss_if_action = expected_loss_if_no_action *
                            (1 - post_treatment_residual_fraction)
  net_benefit_of_action = expected_loss_if_no_action -
                          expected_loss_if_action - action_cost
  break_even_risk_score = action_cost / (expected_loss_fraction *
                          crop_value_per_hectare * area_hectares), clamped to [0,1]
"""

import os
from dataclasses import dataclass
from typing import Any, Dict, Literal

from . import provenance

PROV_PATH = "economics/params_provenance.yaml"


@dataclass
class CostComparison:
    expected_loss_if_no_action_inr: float
    expected_loss_if_action_taken_inr: float
    action_cost_inr: float
    net_benefit_of_action_inr: float
    break_even_risk_score: float
    source: Literal["real", "mock"]


def _round(x: float) -> float:
    return round(float(x), 2)


def _load(config_path: str) -> dict:
    cfg = provenance.load_config(config_path)
    pp = provenance.provenance_path_for(config_path)
    prov = provenance.load_provenance(pp)
    provenance.check_provenance(cfg, prov)
    return cfg


def _compare_from_config(risk_score: float, crop_stage: str,
                         area_hectares: float, cfg: dict) -> CostComparison:
    risk_score = float(risk_score)
    area = float(area_hectares)
    crop_value = float(cfg["crop_value_per_hectare_inr"])
    treatment_cost = float(cfg["treatment_cost_per_hectare_inr"])
    loss_frac = float(cfg["expected_loss_fraction_if_untreated"])
    residual = float(cfg["post_treatment_residual_fraction"])

    expected_loss_no_action = risk_score * loss_frac * crop_value * area
    action_cost = treatment_cost * area
    expected_loss_action = expected_loss_no_action * (1.0 - residual)
    net_benefit = expected_loss_no_action - expected_loss_action - action_cost

    denom = loss_frac * crop_value * area
    if denom <= 0:
        be = 0.0
    else:
        be = action_cost / denom
    be = min(1.0, max(0.0, be))

    return CostComparison(
        expected_loss_if_no_action_inr=_round(expected_loss_no_action),
        expected_loss_if_action_taken_inr=_round(expected_loss_action),
        action_cost_inr=_round(action_cost),
        net_benefit_of_action_inr=_round(net_benefit),
        break_even_risk_score=_round(be),
        source="mock",
    )


def compare(risk_score: float, crop_stage: str,
            area_hectares: float = 1.0,
            config_path: str = "economics/config.yaml") -> CostComparison:
    cfg = _load(config_path)
    return _compare_from_config(risk_score, crop_stage, area_hectares, cfg)


# Expose for sensitivity module.
def load_config_dict(config_path: str = "economics/config.yaml") -> dict:
    return _load(config_path)