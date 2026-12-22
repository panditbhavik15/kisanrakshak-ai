# Federated Protocol

Message sequence (illustrative):
1. Server broadcasts round_id and config.
2. Client runs local pipeline and sends ClientStatistics.
3. Server aggregates via FedAvg and returns AggregatedStatistics.

Policies: clients with zero total decisions are skipped; dropped clients are not imputed.
DP: Laplace noise on aggregate counts when enabled (illustrative).