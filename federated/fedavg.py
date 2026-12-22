"""FedAvg over decision statistics."""

from __future__ import annotations
from typing import Any, Dict, List


def federated_average_statistics(client_statistics: List[Dict[str, Any]]) -> Dict[str, Any]:
    active = [c for c in client_statistics if int(c.get("total_decisions", 0)) > 0]
    if not active:
        return {
            "aggregated_urgency_counts": [],
            "aggregated_escalation_count": 0,
            "aggregated_total_decisions": 0,
            "clients_participated": 0,
            "clients_skipped": len(client_statistics),
        }
    n = len(active)
    # average tier counts
    tiers = set()
    for c in active:
        for h in c.get("urgency_counts", []):
            tiers.add(h.get("tier"))
    avg_counts = []
    for t in sorted(tiers):
        vals = []
        for c in active:
            cnt = 0
            for h in c.get("urgency_counts", []):
                if h.get("tier") == t:
                    cnt = h.get("count", 0)
            vals.append(cnt)
        avg_counts.append({"tier": t, "count": int(round(sum(vals) / n))})
    esc = sum(c.get("escalation_count", 0) for c in active) / n
    tot = sum(c.get("total_decisions", 0) for c in active) / n
    return {
        "aggregated_urgency_counts": avg_counts,
        "aggregated_escalation_count": int(round(esc)),
        "aggregated_total_decisions": int(round(tot)),
        "clients_participated": n,
        "clients_skipped": len(client_statistics) - n,
    }
