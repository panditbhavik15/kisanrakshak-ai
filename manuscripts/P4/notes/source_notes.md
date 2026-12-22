# Source notes (Paper P4)

## Architecture docs
- federated_edge.md: clients run full local pipeline, transmit aggregate counts; server FedAvg. Mermaid: C1/C2/C3 -> Server FedAvg -> Aggregated statistics.
- federated_protocol.md: RoundStart -> ClientStatistics -> AggregatedStatistics. Clients with zero total decisions skipped; dropped clients not imputed. DP Laplace on aggregates (illustrative).
- federated_privacy.md: threat model honest-but-curious server; clients may drop out. DP Laplace on aggregate counts, illustrative, no formal guarantee. Raw records never transmitted.
- federated_sim.md: p7_typical (10 rounds, 4 clients), p7_failure_heavy (12 rounds, 4 clients, 30% drop). Deterministic partitioning by crop stage (non-IID).

## Proto inventory (6 messages)
RoundStart, UrgencyHistogram, ClientStatistics, ClientUpdate, AggregatedStatistics, AggregationResult. See notes/proto_inventory.md.

## Federated code
- client.py: runs full pipeline per timestep, computes tier counts, escalation count, total; applies DP noise if enabled.
- server.py: run_round; aggregates via FedAvg; adds timeout skips; sets round_id/schema_version.
- fedavg.py: filters clients with total_decisions>0; averages tier counts, escalation count, total; counts participated/skipped.
- partitioning.py: sorts by crop_stage, contiguous chunks => non-IID partitions; partition report with crop stage counts.
- privacy.py: Laplace noise; illustrative; no formal guarantee.
- messages.py: protobuf wrapper (build/generated required).

## Phase 7 outputs
- p7_typical: 10 rounds, 4 clients, 0 skipped, 3 aggregated decisions last round, timing ~1.9e-5s/round.
- p7_failure_heavy: 12 rounds, mean 2.5 participated, 1.5 skipped, 4 aggregated decisions, 1 Treat-now + 1 Escalate last round.
- sweeps.csv: epsilon (0.1/1.0/10.0), n_clients (2/4/8), failure_rate (0.0/0.1/0.3).
- benchmark: per-stage wall-clock ~1.5-1.65 ms each; total round ~9.7 ms; proto serialize 3.36e-5 s, deserialize 1.75e-5 s; ClientStatistics 73 bytes, ClientUpdate 73 bytes.
- figures: epsilon_sweep.png, failure_rate_sweep.png, nclients_sweep.png.

## Companion papers
- P1: architecture overview; geospatial layer references federation; cites TODO_geospatial_surveillance_agriculture.
- P3: escalation; UrgencyDecision consumes escalation decisions.
- P5: twin/explanation; UrgencyDecision input.
- P6: advisory; UrgencyDecision input.

## Economics
- UrgencyDecision is the input type (from economics layer). No economics contribution claimed in P4. Pointer to docs/architecture/economics.md.

## Limitations (docs/limitations.md) relevant to P4
All 12 items relevant as design-level.
