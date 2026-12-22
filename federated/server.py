"""Federated server aggregation."""

from __future__ import annotations

from typing import Any, Dict, List

from federated.client import load_config
from federated.fedavg import federated_average_statistics


class FederatedServer:
    def __init__(self, config_path: str = "federated/config.yaml") -> None:
        self.config = load_config(config_path)

    def run_round(self, round_id: int, client_updates: List[Dict[str, Any]],
                  timeout_client_ids: List[str] | None = None) -> Dict[str, Any]:
        timeout_client_ids = timeout_client_ids or []
        stats: List[Dict[str, Any]] = []
        for update in client_updates:
            stat = update["statistics"] if "statistics" in update else update
            stat["round_id"] = str(round_id)
            stats.append(stat)

        agg = federated_average_statistics(stats)
        agg["clients_skipped"] = agg.get("clients_skipped", 0) + len(timeout_client_ids)
        agg["round_id"] = str(round_id)
        agg["schema_version"] = "1.0.0"
        return agg
