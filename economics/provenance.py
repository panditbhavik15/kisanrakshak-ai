"""Provenance checking for economic parameters.

Every numeric parameter in economics/config.yaml must have a matching entry
in economics/params_provenance.yaml. Missing entries raise at load time.
"""

import os
from typing import Any, Dict, List

import yaml


def _resolve(path: str) -> str:
    if os.path.exists(path):
        return path
    alt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), path)
    if os.path.exists(alt):
        return alt
    raise ValueError(f"File not found: {path}")


def load_config(config_path: str = "economics/config.yaml") -> dict:
    path = _resolve(config_path)
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError("Config must be a mapping")
    # Validate urgency thresholds monotonicity.
    thr = cfg.get("urgency_tier_thresholds") or {}
    if isinstance(thr, dict) and thr:
        m = float(thr.get("monitor", 0))
        s = float(thr.get("scout", 0))
        t = float(thr.get("treat", 0))
        if not (m < s < t):
            raise ValueError(
                f"urgency tier thresholds must be strictly increasing (monitor<scout<treat), got monitor={m} scout={s} treat={t}"
            )
    # Validate ranges low<high.
    rng = (cfg.get("sensitivity") or {}).get("ranges") or {}
    for k, v in rng.items():
        if isinstance(v, (list, tuple)) and len(v) == 2:
            if not (float(v[0]) < float(v[1])):
                raise ValueError(f"range for {k} must have low<high, got {v}")
    return cfg


def load_provenance(prov_path: str = "economics/params_provenance.yaml") -> dict:
    path = _resolve(prov_path)
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError("Provenance file must be a mapping")
    return data


def _flatten(obj: Any, prefix: str = "") -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict):
                out.update(_flatten(v, key))
            else:
                out[key] = v
    return out


def _prov_names(provenance: dict) -> set:
    names = set()
    entries = provenance.get("parameters", provenance.get("entries", []))
    if isinstance(entries, list):
        for e in entries:
            if isinstance(e, dict) and "parameter" in e:
                names.add(str(e["parameter"]))
    # also support mapping form
    if isinstance(provenance, dict):
        for k in provenance:
            if k not in ("parameters", "entries"):
                pass
    return names


def check_provenance(config: dict, provenance: dict) -> List[str]:
    flat = _flatten(config)
    known = _prov_names(provenance)
    missing = [k for k in flat.keys() if k not in known]
    if missing:
        raise ValueError(f"Missing provenance entries: {missing}")
    return missing


def provenance_path_for(config_path: str) -> str:
    d = os.path.dirname(config_path) or "."
    return os.path.join(d, "params_provenance.yaml")


def main() -> int:
    cfg = load_config("economics/config.yaml")
    prov = load_provenance("economics/params_provenance.yaml")
    missing = check_provenance(cfg, prov)
    if missing:
        print("FAIL")
        for m in missing:
            print(f"  missing: {m}")
        return 1
    flat = _flatten(cfg)
    print("PASS")
    for k in sorted(flat.keys()):
        print(f"  {k}: OK")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())