"""Federated server aggregation."""

from __future__ import annotations

import yaml
from typing import Any, Dict, List

from federated.fedavg import federated_average_statistics
from federated.client import load_config


class FederatedServer:
    def __init__(self, config_path: str = "federated/config.yaml") -> None:
        self.config = load_config(config_path)
        self.config_path = config_path

    def run_round(self, round_id: int, client_updates: List[Dict[str, Any]],
                  timeout_client_ids: List[str] | None = None) -> Dict[str, Any]:
        timeout_client_ids = timeout_client_ids or []
        # attach round_id to stats
        for u in client_updates:
            if isinstance(u, dict):
                st = u.get("statistics", u)
                if isinstance(st, dict):
                    st["round_id"] = str(round_id)
        agg = federated_average_statistics(client_updates if not client_updates or "statistics" not in client_updates[0] else [u.get("statistics", u) for u in client_updates])
        # if client_updates contain wrapped updates, unwrap
        stats_list = []
        for u in client_updates:
            if isinstance(u, dict) and "statistics" in u:
                stats_list.append(u["statistics"])
            else:
                stats_list.append(u)
        agg = federated_average_statistics(stats_list)
        # adjust skipped count to include timeouts
        agg["clients_skipped"] = agg.get("clients_skipped", 0) + len(timeout_client_ids)
        agg["round_id"] = str(round_id)
        agg["schema_version"] = "1.0.0"
        # normalize keys
        agg.setdefault("aggregated_urgency_counts", [])
        return agg
