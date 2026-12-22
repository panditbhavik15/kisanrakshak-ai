# Evidence map (Paper P4)

Claim: FDA turns per-farm UrgencyDecision streams into regional surveillance statistics without transmitting raw records, via a protobuf protocol, with specified (not verified) privacy, simulated clients, and illustrative synthetic outputs.

| Claim element | Supporting file |
|---|---|
| Clients run existing pipeline locally | federated/client.py (run_local_pipeline) |
| Transmit only decision statistics | federated/client.py (stats dict) |
| Server FedAvg over decision statistics | federated/fedavg.py, federated/server.py |
| Regional outputs (tier histograms, escalation counts, coverage) | federated/fedavg.py; rounds.csv |
| No raw records transmitted | docs/architecture/federated_privacy.md; proto |
| Protocol specified in protobuf | proto/.../federation.proto; federated/messages.py |
| Client participation recorded per round | federated/server.py; rounds.csv |
| Deterministic given same stats + seed | federated/fedavg.py; federated/privacy.py |
| DP noise illustrative | federated/privacy.py docstring; federated/config.yaml |
| Non-IID partitions deliberate | federated/partitioning.py; partition_report.json |
| Failure handling (skip, not impute) | federated/fedavg.py; federated/server.py |
| Simulated clients | federated/config.yaml; federated_sim.md |
| Development-machine timings | stage_timings.csv; summary.txt |
| Companion papers P1/P2/P3/P5/P6 | manuscripts/P*/main.tex |
| Economics input type | docs/architecture/economics.md; federated/client.py |

CLAIM_UNSUPPORTED: none. All claims trace to files above.
Note: no formal DP guarantee, no real device, no real network, no model training stated as limitations.
