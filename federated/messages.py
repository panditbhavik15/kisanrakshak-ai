"""Thin wrapper around generated protobuf classes."""

from __future__ import annotations

import os
import sys
from typing import Any, Dict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GEN = os.path.join(ROOT, "build", "generated")
if GEN not in sys.path:
    sys.path.insert(0, GEN)

try:
    from kisanrakshak.federated.v1 import federation_pb2 as pb2
except Exception as e:
    pb2 = None
    _import_error = e
else:
    _import_error = None


def _require_pb2():
    if pb2 is None:
        raise ImportError("Generated protobuf code not found. Run proto/compile.sh. Original: %s" % (_import_error,))


def to_proto(stats: Dict[str, Any]):
    _require_pb2()
    if "aggregated" in stats or "clients_participated" in stats and "aggregated_urgency_counts" in stats:
        # AggregatedStatistics or AggregationResult
        if "aggregated" in stats:
            agg = stats["aggregated"]
            ts = stats.get("timestamp_unix", 0)
        else:
            agg = stats
            ts = stats.get("timestamp_unix", 0)
        a = pb2.AggregatedStatistics()
        a.round_id = str(agg.get("round_id", ""))
        a.schema_version = str(agg.get("schema_version", "1.0.0"))
        for h in agg.get("aggregated_urgency_counts", agg.get("urgency_counts", [])):
            uh = a.aggregated_urgency_counts.add()
            uh.tier = str(h.get("tier", ""))
            uh.count = int(h.get("count", 0))
        a.aggregated_escalation_count = int(agg.get("aggregated_escalation_count", agg.get("escalation_count", 0)))
        a.aggregated_total_decisions = int(agg.get("aggregated_total_decisions", agg.get("total_decisions", 0)))
        a.clients_participated = int(agg.get("clients_participated", 0))
        a.clients_skipped = int(agg.get("clients_skipped", 0))
        if "aggregated" in stats:
            res = pb2.AggregationResult()
            res.aggregated.CopyFrom(a)
            res.timestamp_unix = int(ts)
            return res
        return a
    # ClientStatistics
    cs = pb2.ClientStatistics()
    cs.schema_version = str(stats.get("schema_version", "1.0.0"))
    cs.client_id = str(stats.get("client_id", ""))
    cs.round_id = str(stats.get("round_id", ""))
    for h in stats.get("urgency_counts", []):
        uh = cs.urgency_counts.add()
        uh.tier = str(h.get("tier", ""))
        uh.count = int(h.get("count", 0))
    cs.escalation_count = int(stats.get("escalation_count", 0))
    cs.total_decisions = int(stats.get("total_decisions", 0))
    cs.dp_epsilon = float(stats.get("dp_epsilon", 0.0))
    cs.dp_noise_applied = bool(stats.get("dp_noise_applied", False))
    return cs


def from_proto(proto: Any) -> Dict[str, Any]:
    _require_pb2()
    name = type(proto).__name__
    if name == "AggregationResult":
        agg = from_proto(proto.aggregated)
        agg["timestamp_unix"] = int(proto.timestamp_unix)
        return {"aggregated": agg, "timestamp_unix": int(proto.timestamp_unix)}
    if name == "AggregatedStatistics":
        return {
            "round_id": proto.round_id,
            "schema_version": proto.schema_version,
            "aggregated_urgency_counts": [{"tier": h.tier, "count": h.count} for h in proto.aggregated_urgency_counts],
            "aggregated_escalation_count": proto.aggregated_escalation_count,
            "aggregated_total_decisions": proto.aggregated_total_decisions,
            "clients_participated": proto.clients_participated,
            "clients_skipped": proto.clients_skipped,
        }
    if name == "ClientStatistics":
        return {
            "schema_version": proto.schema_version,
            "client_id": proto.client_id,
            "round_id": proto.round_id,
            "urgency_counts": [{"tier": h.tier, "count": h.count} for h in proto.urgency_counts],
            "escalation_count": proto.escalation_count,
            "total_decisions": proto.total_decisions,
            "dp_epsilon": proto.dp_epsilon,
            "dp_noise_applied": proto.dp_noise_applied,
        }
    raise ValueError("Unsupported proto type: %s" % name)
