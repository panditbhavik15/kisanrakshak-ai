"""Phase 7 federation runner."""

from __future__ import annotations
import argparse, csv, json, os, time, yaml
from typing import Any

from federated.partitioning import partition_scenario
from federated.client import FederatedClient
from federated.server import FederatedServer
from sim.scenario import load_scenario


def load_wrapper(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def resolve_source_scenario(wrapper: dict) -> str:
    src = wrapper.get("source_scenario")
    # map to file
    if src == "p5_full_pipeline_typical":
        return "sim/scenarios/p5_full_pipeline_typical.yaml"
    if src == "p5_full_pipeline_escalation_heavy":
        return "sim/scenarios/p5_full_pipeline_escalation_heavy.yaml"
    return src


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--n-clients", type=int, default=None)
    parser.add_argument("--n-rounds", type=int, default=None)
    parser.add_argument("--dp-epsilon", type=float, default=None)
    parser.add_argument("--client-seed", type=int, default=42)
    parser.add_argument("--partition-seed", type=int, default=7)
    parser.add_argument("--failure-drop", type=float, default=None)
    args = parser.parse_args(argv)

    wrapper_path = os.path.join("sim", "scenarios", f"{args.scenario}.yaml")
    wrapper = load_wrapper(wrapper_path)
    source_path = resolve_source_scenario(wrapper)

    n_clients = args.n_clients if args.n_clients is not None else wrapper.get("n_clients", 4)
    n_rounds = args.n_rounds if args.n_rounds is not None else wrapper.get("n_rounds", 10)
    drop_prob = args.failure_drop if args.failure_drop is not None else wrapper.get("drop_probability", 0.0)
    if "client_failure_simulation" in wrapper:
        drop_prob = wrapper.get("client_failure_simulation", {}).get("drop_probability", drop_prob)

    os.makedirs(args.out, exist_ok=True)
    clients, report = partition_scenario(source_path, n_clients, args.partition_seed)

    # write partition report
    with open(os.path.join(args.out, "partition_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # client pipelines
    client_stats = {}
    for i in range(n_clients):
        cid = f"client_{i}"
        c = FederatedClient(cid, "federated/config.yaml")
        client_stats[cid] = c.run_local_pipeline(clients[cid])

    # override dp epsilon if provided
    if args.dp_epsilon is not None:
        for cid in client_stats:
            client_stats[cid]["dp_epsilon"] = args.dp_epsilon

    server = FederatedServer("federated/config.yaml")

    import random
    rng = random.Random(int(wrapper.get("client_failure_simulation", {}).get("seed", 7)))

    rounds_rows = []
    audit_lines = []
    for rnd in range(1, n_rounds + 1):
        t0 = time.perf_counter()
        # determine dropped clients
        dropped = []
        if drop_prob and drop_prob > 0:
            for cid in client_stats:
                if rng.random() < drop_prob:
                    dropped.append(cid)
        participating = [cid for cid in client_stats if cid not in dropped]
        updates = [client_stats[cid] for cid in participating]
        # set round_id
        for u in updates:
            u["round_id"] = str(rnd)
        agg = server.run_round(rnd, updates, timeout_client_ids=dropped)
        wall = time.perf_counter() - t0
        # urgency counts extraction
        hist = {h["tier"]: h["count"] for h in agg.get("aggregated_urgency_counts", [])}
        row = {
            "round_id": rnd,
            "clients_participated": agg["clients_participated"],
            "clients_skipped": agg["clients_skipped"],
            "aggregated_total_decisions": agg["aggregated_total_decisions"],
            "aggregated_escalation_count": agg["aggregated_escalation_count"],
            "urgency_Monitor": int(hist.get("Monitor", 0)),
            "urgency_Scout": int(hist.get("Scout", 0)),
            "urgency_Treat-now": int(hist.get("Treat-now", 0)),
            "urgency_Escalate": int(hist.get("Escalate", 0)),
            "wall_clock_seconds": float(wall),
        }
        rounds_rows.append(row)
        audit_lines.append({**row, "round_seed": rnd, "dp_epsilon": client_stats[next(iter(client_stats))]["dp_epsilon"]})

    # write rounds.csv
    csv_path = os.path.join(args.out, "rounds.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rounds_rows[0].keys()))
        w.writeheader()
        w.writerows(rounds_rows)

    # rounds.json
    with open(os.path.join(args.out, "rounds.json"), "w", encoding="utf-8") as f:
        json.dump({"NOTE": "illustrative, synthetic", "rounds": rounds_rows}, f, indent=2)

    # aggregation_audit.jsonl
    with open(os.path.join(args.out, "aggregation_audit.jsonl"), "w", encoding="utf-8") as f:
        for line in audit_lines:
            f.write(json.dumps(line) + "\n")

    # summary.txt
    import statistics
    parts = [r["clients_participated"] for r in rounds_rows]
    skips = [r["clients_skipped"] for r in rounds_rows]
    totals = [r["aggregated_total_decisions"] for r in rounds_rows]
    last = rounds_rows[-1]
    with open(os.path.join(args.out, "summary.txt"), "w", encoding="utf-8") as f:
        f.write(f"n_rounds: {n_rounds}\n")
        f.write(f"mean clients_participated: {statistics.mean(parts):.4f}\n")
        f.write(f"median clients_participated: {statistics.median(parts):.4f}\n")
        f.write(f"mean clients_skipped: {statistics.mean(skips):.4f}\n")
        f.write(f"total aggregated decisions (last round): {last['aggregated_total_decisions']}\n")
        f.write(f"tier histogram final round: Monitor={last['urgency_Monitor']}, Scout={last['urgency_Scout']}, Treat-now={last['urgency_Treat-now']}, Escalate={last['urgency_Escalate']}\n")
        f.write(f"timing mean per round: {statistics.mean([r['wall_clock_seconds'] for r in rounds_rows]):.6f}\n")
        f.write("illustrative, synthetic\n")

    with open(os.path.join(args.out, "README.txt"), "w", encoding="utf-8") as f:
        f.write(f"Reproduction: python -m sim.p7_runner --scenario {args.scenario} --out {args.out}\n")

    print(f"Wrote {n_rounds} rounds to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
PY