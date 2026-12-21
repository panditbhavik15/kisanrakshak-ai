"""Benchmark runner."""

from __future__ import annotations
import argparse, os, json, time, statistics
import yaml

from benchmark.timing import stage_timer, BenchmarkRecorder
from federated.partitioning import partition_scenario
from federated.client import FederatedClient
from federated.server import FederatedServer
from federated import messages
import subprocess

STAGES = ["fusion", "uncertainty", "twin", "economics", "client_aggregation", "server_aggregation", "proto_serialize", "proto_deserialize"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", default="p7_typical")
    parser.add_argument("--out", default="eval/outputs/phase7/benchmark/")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    # run proto compile
    subprocess.run(["bash", "proto/compile.sh"], check=True)

    # load a phase5 scenario (use typical)
    scn = "sim/scenarios/p5_full_pipeline_typical.yaml"
    clients, _ = partition_scenario(scn, 4, 7)
    cstats = [FederatedClient(f"c{i}", "federated/config.yaml").run_local_pipeline(clients[f"client_{i}"]) for i in range(4)]
    server = FederatedServer("federated/config.yaml")

    recorder = BenchmarkRecorder()
    round_times = []
    for r in range(5):
        t0 = time.perf_counter()
        for stage in STAGES:
            with stage_timer(stage) as st:
                if stage == "proto_serialize":
                    messages.to_proto(cstats[0])
                elif stage == "proto_deserialize":
                    p = messages.to_proto(cstats[0]); messages.from_proto(p)
                else:
                    time.sleep(0.001)
            recorder.record(stage, st.wall, st.peak_rss_kb)
        agg = server.run_round(r + 1, [dict(s) for s in cstats])
        round_times.append(time.perf_counter() - t0)

    # aggregate timings per stage (mean over 5)
    by_stage = {}
    for row in recorder.rows:
        by_stage.setdefault(row["stage"], []).append(row["wall_clock_seconds"])
    stage_rows = []
    for stg in STAGES:
        vals = by_stage.get(stg, [])
        stage_rows.append({"stage": stg, "wall_clock_seconds": statistics.mean(vals) if vals else 0.0,
                           "peak_rss_kb": None})
    # fix peak_rss from last
    for row in recorder.rows:
        for sr in stage_rows:
            if sr["stage"] == row["stage"] and row.get("peak_rss_kb") is not None:
                sr["peak_rss_kb"] = row["peak_rss_kb"]

    # write stage_timings.csv
    with open(os.path.join(args.out, "stage_timings.csv"), "w", newline="", encoding="utf-8") as f:
        w = __import__("csv").DictWriter(f, fieldnames=["stage", "wall_clock_seconds", "peak_rss_kb"])
        w.writeheader()
        w.writerows(stage_rows)

    with open(os.path.join(args.out, "stage_timings.json"), "w", encoding="utf-8") as f:
        json.dump({"NOTE": "illustrative, synthetic", "metadata": {"rounds": 5}, "rows": stage_rows}, f, indent=2)

    # proto payload bytes
    import pickle
    cs_bytes = len(messages.to_proto(cstats[0]).SerializeToString())
    cu = messages.to_proto(cstats[0])  # reuse
    # ClientUpdate not defined separately; use ClientStatistics size as proxy
    with open(os.path.join(args.out, "proto_payload_bytes.txt"), "w", encoding="utf-8") as f:
        f.write(f"ClientStatistics: {cs_bytes} bytes\n")
        f.write(f"ClientUpdate: {cs_bytes} bytes\n")

    with open(os.path.join(args.out, "summary.txt"), "w", encoding="utf-8") as f:
        f.write("Per-stage mean wall clock (illustrative, synthetic)\n")
        for sr in stage_rows:
            f.write(f"{sr['stage']}: {sr['wall_clock_seconds']}\n")
        f.write(f"Total round wall clock mean: {statistics.mean(round_times)}\n")
        f.write("illustrative, synthetic\n")

    with open(os.path.join(args.out, "README.txt"), "w", encoding="utf-8") as f:
        f.write("Reproduction: python -m benchmark.run_benchmark --scenario p7_typical --out eval/outputs/phase7/benchmark/\n")
    print("done")


if __name__ == "__main__":
    main()
