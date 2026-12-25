"""Research Experiment Manager: versioned configs, reproducibility metadata,
evaluation history, experiment comparison, and JSON/CSV exports.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import platform
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np
from PIL import __version__ as pil_version


def _git_commit_sha(cwd: Optional[Path] = None) -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(cwd) if cwd else None,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.strip()
    except Exception:
        return "unknown"


def collect_reproducibility_metadata(seed: int, repo_root: Optional[Path] = None) -> Dict[str, Any]:
    return {
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "seed": int(seed),
        "git_commit": _git_commit_sha(repo_root),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "numpy_version": np.__version__,
        "pillow_version": pil_version,
    }


class ExperimentManager:
    """Offline JSON/CSV experiment registry under a local directory."""

    def __init__(self, base_dir: str | Path = "eval/outputs/robustness/experiments"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.registry_path = self.base_dir / "registry.json"

    def _load_registry(self) -> List[Dict[str, Any]]:
        if not self.registry_path.exists():
            return []
        with self.registry_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _save_registry(self, entries: List[Dict[str, Any]]) -> None:
        with self.registry_path.open("w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2)

    def record_experiment(
        self,
        experiment_id: str,
        model_name: str,
        model_version: str,
        dataset_name: str,
        dataset_version: str,
        config: Dict[str, Any],
        metrics: Dict[str, Any],
        seed: int = 42,
        repo_root: Optional[Path] = None,
    ) -> Dict[str, Any]:
        record: Dict[str, Any] = {
            "experiment_id": experiment_id,
            "model_name": model_name,
            "model_version": model_version,
            "dataset_name": dataset_name,
            "dataset_version": dataset_version,
            "config": config,
            "metrics": metrics,
            "reproducibility": collect_reproducibility_metadata(seed=seed, repo_root=repo_root),
        }
        exp_path = self.base_dir / f"{experiment_id}.json"
        with exp_path.open("w", encoding="utf-8") as f:
            json.dump(record, f, indent=2)

        entries = self._load_registry()
        entries = [e for e in entries if e.get("experiment_id") != experiment_id]
        entries.append(
            {
                "experiment_id": experiment_id,
                "model_name": model_name,
                "model_version": model_version,
                "dataset_name": dataset_name,
                "dataset_version": dataset_version,
                "seed": int(seed),
                "timestamp_utc": record["reproducibility"]["timestamp_utc"],
                "git_commit": record["reproducibility"]["git_commit"],
                "clean_accuracy": metrics.get("clean_accuracy"),
                "clean_macro_f1": metrics.get("clean_macro_f1"),
                "mean_corrupted_accuracy": metrics.get("mean_corrupted_accuracy"),
                "domain_accuracy": metrics.get("domain_accuracy"),
                "ece": metrics.get("ece"),
                "brier_score": metrics.get("brier_score"),
                "scorecard_composite": metrics.get("scorecard_composite"),
            }
        )
        self._save_registry(entries)
        return record

    def list_experiments(self) -> List[Dict[str, Any]]:
        return self._load_registry()

    def load_experiment(self, experiment_id: str) -> Dict[str, Any]:
        exp_path = self.base_dir / f"{experiment_id}.json"
        if not exp_path.exists():
            raise FileNotFoundError(f"Experiment '{experiment_id}' not found at {exp_path}")
        with exp_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def compare_experiments(self, experiment_ids: Optional[Sequence[str]] = None) -> List[Dict[str, Any]]:
        entries = self._load_registry()
        if experiment_ids is not None:
            wanted = set(experiment_ids)
            entries = [e for e in entries if e.get("experiment_id") in wanted]
        return entries

    def export_json(self, out_path: str | Path) -> Path:
        path = Path(out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(self._load_registry(), f, indent=2)
        return path

    def export_csv(self, out_path: str | Path) -> Path:
        entries = self._load_registry()
        path = Path(out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = [
            "experiment_id",
            "model_name",
            "model_version",
            "dataset_name",
            "dataset_version",
            "seed",
            "timestamp_utc",
            "git_commit",
            "clean_accuracy",
            "clean_macro_f1",
            "mean_corrupted_accuracy",
            "domain_accuracy",
            "ece",
            "brier_score",
            "scorecard_composite",
        ]
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for e in entries:
                writer.writerow({k: e.get(k, "") for k in fieldnames})
        return path
