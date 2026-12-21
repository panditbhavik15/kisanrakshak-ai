# Federated Edge Decision Aggregation (Phase 7)

## Overview
Phase 7 adds a federated decision-aggregation layer over Phase 5 decision statistics.
Clients run the full local pipeline and transmit only aggregate counts; the server
performs FedAvg. All data is synthetic and illustrative.

## Mermaid
```mermaid
flowchart LR
  C1[Client 1] --> S[Server FedAvg]
  C2[Client 2] --> S
  C3[Client 3] --> S
  S --> A[Aggregated statistics]
```

## Components
- federated.client.FederatedClient
- federated.server.FederatedServer
- federated.fedavg.federated_average_statistics
- federated.partitioning.partition_scenario
- federated.privacy (Laplace DP, illustrative)
- federated.messages (protobuf wrapper)
PY