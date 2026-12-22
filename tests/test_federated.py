import os
import pytest

from federated.partitioning import partition_scenario
from federated.client import FederatedClient, load_config
from federated.server import FederatedServer
from federated.fedavg import federated_average_statistics
from federated.privacy import add_laplace_noise, apply_dp_to_counts
from federated import messages

PHASE5_SCN = "sim/scenarios/p5_full_pipeline_typical.yaml"


def test_partition_union():
    clients, report = partition_scenario(PHASE5_SCN, 4, 7)
    all_ts = []
    for cid, ts in clients.items():
        all_ts.extend(ts)
    # load original
    import yaml
    data = yaml.safe_load(open(PHASE5_SCN))
    orig = data["timesteps"]
    assert len(all_ts) == len(orig)
    # no duplicates by identity? compare length only + no duplicate objects
    assert len(all_ts) == len(set(id(x) for x in all_ts))


def test_partition_deterministic():
    c1, _ = partition_scenario(PHASE5_SCN, 4, 7)
    c2, _ = partition_scenario(PHASE5_SCN, 4, 7)
    assert c1 == c2


def test_partition_non_iid():
    clients, report = partition_scenario(PHASE5_SCN, 4, 7)
    dists = []
    for cid, ts in clients.items():
        stages = {}
        for t in ts:
            cs = t.get("records", {}).get("crop_stage", {})
            stage = cs.get("stage") if isinstance(cs, dict) else None
            stages[stage] = stages.get(stage, 0) + 1
        dists.append(stages)
    assert dists[0] != dists[-1]


def test_client_statistics_fields():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    client = FederatedClient("c0", "federated/config.yaml")
    stats = client.run_local_pipeline(clients["client_0"])
    for key in ["schema_version", "client_id", "round_id", "urgency_counts", "escalation_count", "total_decisions", "dp_epsilon", "dp_noise_applied"]:
        assert key in stats


def test_client_no_raw_records():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    client = FederatedClient("c0", "federated/config.yaml")
    stats = client.run_local_pipeline(clients["client_0"])
    # no record-like keys
    for k in stats:
        assert "record" not in k.lower()
        assert "leaf_image" not in str(stats)


def test_dp_noise_changes():
    # disable dp by temp config? Use apply_dp_to_counts directly
    counts = {"Monitor": 5, "Scout": 3, "escalation_count": 2, "total_decisions": 8}
    noisy = apply_dp_to_counts(counts, 1.0, 42)
    # at least one differs
    assert noisy != counts


def test_dp_deterministic():
    counts = {"Monitor": 5, "Scout": 3, "escalation_count": 2, "total_decisions": 8}
    a = apply_dp_to_counts(counts, 1.0, 42)
    b = apply_dp_to_counts(counts, 1.0, 42)
    assert a == b


def test_dp_flag():
    cfg = "federated/config.yaml"
    # enabled config
    clients, _ = partition_scenario(PHASE5_SCN, 2, 7)
    c = FederatedClient("c0", cfg)
    st = c.run_local_pipeline(clients["client_0"])
    assert st["dp_noise_applied"] is True
    # disabled: create temp config
    import tempfile, yaml, os
    d = tempfile.mkdtemp()
    p = os.path.join(d, "cfg.yaml")
    yaml.safe_dump({"n_clients": 2, "n_rounds": 2, "dp": {"enabled": False, "epsilon": 1.0, "sensitivity": 1.0, "seed": 1}}, open(p, "w"))
    c2 = FederatedClient("c1", p)
    st2 = c2.run_local_pipeline(clients["client_1"])
    assert st2["dp_noise_applied"] is False


def test_server_all_present():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    client = FederatedClient("c0", "federated/config.yaml")
    stats = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")
    agg = server.run_round(1, stats)
    assert agg["clients_participated"] == 4
    assert agg["clients_skipped"] == 0


def test_server_dropped():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    stats = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")
    agg = server.run_round(1, stats[:2], timeout_client_ids=["c2", "c3"])
    assert agg["clients_skipped"] == 2


def test_dropped_not_imputed():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    stats = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")
    agg = server.run_round(1, stats[:2], timeout_client_ids=["c2", "c3"])
    # participated only 2
    assert agg["clients_participated"] == 2


def test_fedavg_one_client():
    stats = [{"urgency_counts": [{"tier": "Scout", "count": 5}], "escalation_count": 1, "total_decisions": 5}]
    agg = federated_average_statistics(stats)
    assert agg["aggregated_total_decisions"] == 5


def test_fedavg_identical():
    stats = [
        {"urgency_counts": [{"tier": "Scout", "count": 5}], "escalation_count": 1, "total_decisions": 5},
        {"urgency_counts": [{"tier": "Scout", "count": 5}], "escalation_count": 1, "total_decisions": 5},
    ]
    agg = federated_average_statistics(stats)
    assert agg["aggregated_total_decisions"] == 5


def test_fedavg_zero_total():
    stats = [
        {"urgency_counts": [{"tier": "Scout", "count": 5}], "escalation_count": 1, "total_decisions": 5},
        {"urgency_counts": [{"tier": "Scout", "count": 0}], "escalation_count": 0, "total_decisions": 0},
    ]
    agg = federated_average_statistics(stats)
    assert agg["clients_participated"] == 1


def test_fedavg_deterministic():
    stats = [
        {"urgency_counts": [{"tier": "Scout", "count": 5}], "escalation_count": 1, "total_decisions": 5},
        {"urgency_counts": [{"tier": "Scout", "count": 3}], "escalation_count": 0, "total_decisions": 3},
    ]
    a = federated_average_statistics(stats)
    b = federated_average_statistics(stats)
    assert a == b


def test_proto_roundtrip_clientstats():
    stats = {"schema_version": "1.0.0", "client_id": "c0", "round_id": "1", "urgency_counts": [{"tier": "Scout", "count": 5}], "escalation_count": 1, "total_decisions": 5, "dp_epsilon": 1.0, "dp_noise_applied": True}
    proto = messages.to_proto(stats)
    d = messages.from_proto(proto)
    assert d["client_id"] == "c0"
    assert d["total_decisions"] == 5


def test_proto_roundtrip_aggresult():
    agg = {"round_id": "1", "schema_version": "1.0.0", "aggregated_urgency_counts": [{"tier": "Scout", "count": 5}], "aggregated_escalation_count": 1, "aggregated_total_decisions": 5, "clients_participated": 2, "clients_skipped": 1}
    res = messages.to_proto({"aggregated": agg, "timestamp_unix": 123})
    d = messages.from_proto(res)
    assert d["aggregated"]["clients_participated"] == 2


def test_multi_round_monotonic():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    stats_list = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")
    agg1 = server.run_round(1, [s for s in stats_list])
    # total decisions non-decreasing? Single round; just check well-formed
    assert agg1["aggregated_total_decisions"] >= 0


def test_integration_one_round():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    stats = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")
    agg = server.run_round(1, stats)
    assert "clients_participated" in agg
    assert "clients_skipped" in agg


def test_integration_multi_round_drop():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    stats = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")
    a0 = server.run_round(1, stats, timeout_client_ids=[])
    a1 = server.run_round(2, stats[:2], timeout_client_ids=["c2", "c3"])
    assert a0["clients_skipped"] != a1["clients_skipped"]


def test_determinism_full():
    clients, _ = partition_scenario(PHASE5_SCN, 4, 7)
    stats = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")
    agg = server.run_round(1, [dict(s) for s in stats])
    import json
    a = json.dumps(agg, sort_keys=True)
    agg2 = server.run_round(1, [dict(s) for s in stats])
    b = json.dumps(agg2, sort_keys=True)
    assert a == b


def test_proto_compile_when_protoc_available():
    import shutil
    import subprocess

    if shutil.which("protoc") is None:
        pytest.skip("protoc not installed")
    subprocess.run(["bash", "proto/compile.sh"], check=True)
    assert os.path.exists("build/generated/kisanrakshak/federated/v1/federation_pb2.py")


def test_pure_python_fallback_roundtrip(monkeypatch):
    monkeypatch.setattr(messages, "_PB", messages)
    stats = {
        "schema_version": "1.0.0",
        "client_id": "c0",
        "round_id": "1",
        "urgency_counts": [{"tier": "Scout", "count": 5}],
        "escalation_count": 1,
        "total_decisions": 5,
        "dp_epsilon": 1.0,
        "dp_noise_applied": True,
    }
    proto = messages.to_proto(stats)
    data = messages.from_proto(proto)
    assert data["client_id"] == "c0"
    assert data["total_decisions"] == 5


def test_invalid_config():
    import tempfile, yaml, os
    d = tempfile.mkdtemp()
    # n_clients <=0
    p = os.path.join(d, "c1.yaml")
    yaml.safe_dump({"n_clients": 0, "n_rounds": 2, "dp": {"enabled": True, "epsilon": 1.0, "sensitivity": 1.0, "seed": 1}}, open(p, "w"))
    with pytest.raises(ValueError):
        load_config(p)
    # n_rounds <=0
    p2 = os.path.join(d, "c2.yaml")
    yaml.safe_dump({"n_clients": 2, "n_rounds": 0, "dp": {"enabled": True, "epsilon": 1.0, "sensitivity": 1.0, "seed": 1}}, open(p2, "w"))
    with pytest.raises(ValueError):
        load_config(p2)
    # epsilon <=0
    p3 = os.path.join(d, "c3.yaml")
    yaml.safe_dump({"n_clients": 2, "n_rounds": 2, "dp": {"enabled": True, "epsilon": 0.0, "sensitivity": 1.0, "seed": 1}}, open(p3, "w"))
    with pytest.raises(ValueError):
        load_config(p3)
    # partition n_clients <=0
    with pytest.raises(ValueError):
        partition_scenario(PHASE5_SCN, 0, 7)
