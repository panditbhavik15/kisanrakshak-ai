# Proto inventory

Source: proto/kisanrakshak/federated/v1/federation.proto

Messages (6 total):

1. RoundStart — round_id, schema_version, config_json. Purpose: server broadcasts round id and config.
2. UrgencyHistogram — tier, count. Purpose: per-tier count entry.
3. ClientStatistics — schema_version, client_id, round_id, urgency_counts (repeated), escalation_count, total_decisions, dp_epsilon, dp_noise_applied. Purpose: per-client aggregate decision statistics.
4. ClientUpdate — statistics (ClientStatistics), timestamp_unix. Purpose: wrapper with timestamp.
5. AggregatedStatistics — round_id, schema_version, aggregated_urgency_counts (repeated), aggregated_escalation_count, aggregated_total_decisions, clients_participated, clients_skipped. Purpose: server-side aggregate result.
6. AggregationResult — aggregated (AggregatedStatistics), timestamp_unix. Purpose: wrapper with timestamp.

All 6 messages appear in Table 2.
