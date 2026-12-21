"""Sensitivity analysis: tornado, Monte Carlo, break-even sweep.

All outputs are illustrative/synthetic.
"""

import copy
import random
from typing import Any, Dict, List

from . import cost_model
from . import provenance


def _load(config_path: str) -> dict:
    return cost_model.load_config_dict(config_path)


def tornado_analysis(base_risk: float, crop_stage: str,
                    config_path: str = "economics/config.yaml") -> List[Dict[str, Any]]:
    cfg = _load(config_path)
    ranges = (cfg.get("sensitivity") or {}).get("ranges") or {}
    rows = []
    for param, (lo, hi) in ranges.items():
        # low
        cfg_low = copy.deepcopy(cfg)
        # navigate dotted path
        _set_nested(cfg_low, param, float(lo))
        cc_low = cost_model._compare_from_config(base_risk, crop_stage, 1.0, cfg_low)
        cfg_high = copy.deepcopy(cfg)
        _set_nested(cfg_high, param, float(hi))
        cc_high = cost_model._compare_from_config(base_risk, crop_stage, 1.0, cfg_high)
        nb_low = cc_low.net_benefit_of_action_inr
        nb_high = cc_high.net_benefit_of_action_inr
        rows.append({
            "parameter": param,
            "low_value": float(lo),
            "high_value": float(hi),
            "net_benefit_at_low": nb_low,
            "net_benefit_at_high": nb_high,
            "swing_abs": round(abs(nb_high - nb_low), 2),
        })
    rows.sort(key=lambda r: r["swing_abs"], reverse=True)
    return rows


def _set_nested(cfg: dict, dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    cur = cfg
    for p in parts[:-1]:
        if p not in cur or not isinstance(cur[p], dict):
            cur[p] = {}
        cur = cur[p]
    cur[parts[-1]] = value


def monte_carlo(base_risk: float, crop_stage: str,
                trials: int = None, seed: int = None,
                config_path: str = "economics/config.yaml") -> dict:
    cfg = _load(config_path)
    sens = cfg.get("sensitivity") or {}
    if trials is None:
        trials = int(sens.get("monte_carlo_trials", 1000))
    if seed is None:
        seed = int(sens.get("monte_carlo_seed", 42))
    ranges = sens.get("ranges") or {}
    rng = random.Random(seed)
    results = []
    for _ in range(int(trials)):
        cfg_t = copy.deepcopy(cfg)
        for param, (lo, hi) in ranges.items():
            val = rng.uniform(float(lo), float(hi))
            _set_nested(cfg_t, param, val)
        cc = cost_model._compare_from_config(base_risk, crop_stage, 1.0, cfg_t)
        results.append(cc.net_benefit_of_action_inr)
    results_sorted = sorted(results)
    n = len(results)
    mean = sum(results) / n if n else 0.0
    p05 = results_sorted[int(0.05 * (n - 1))] if n else 0.0
    p50 = results_sorted[int(0.50 * (n - 1))] if n else 0.0
    p95 = results_sorted[int(0.95 * (n - 1))] if n else 0.0
    frac_pos = sum(1 for x in results if x > 0) / n if n else 0.0
    return {
        "trials": int(trials),
        "seed": int(seed),
        "net_benefit_mean": round(float(mean), 2),
        "net_benefit_p05": round(float(p05), 2),
        "net_benefit_p50": round(float(p50), 2),
        "net_benefit_p95": round(float(p95), 2),
        "fraction_positive": round(float(frac_pos), 4),
        "source": "mock",
    }


def break_even_sweep(crop_stage: str,
                     risk_scores: List[float],
                     config_path: str = "economics/config.yaml") -> List[Dict[str, Any]]:
    cfg = _load(config_path)
    out = []
    for r in risk_scores:
        cc = cost_model._compare_from_config(float(r), crop_stage, 1.0, cfg)
        out.append({
            "risk_score": round(float(r), 2),
            "net_benefit_of_action_inr": cc.net_benefit_of_action_inr,
        })
    return out