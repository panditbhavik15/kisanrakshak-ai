"""Render P4 diagrams and copy Phase 7 captures.

Run from repository root:
    python manuscripts/P4/figures/render_figures.py
"""
from __future__ import annotations

import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PHASE7 = os.path.join(ROOT, "eval", "outputs", "phase7")


def box(ax, x, y, w, h, text, color="#d9e6f2", fontsize=9, bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                      linewidth=1.2, edgecolor="#333", facecolor=color)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->", mutation_scale=14,
                       linewidth=1.2, color="#333")
    ax.add_patch(a)


def fig1():
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 11); ax.set_ylim(0, 7); ax.axis("off")
    box(ax, 0.3, 4.6, 2.6, 2.0, "Client (edge device)\nSIMULATED in this paper", color="#ffe6cc", bold=True)
    box(ax, 0.3, 3.6, 2.6, 0.8, "local pipeline:\nfusion -> uncertainty -> twin -> economics", fontsize=8)
    box(ax, 0.3, 2.6, 2.6, 0.8, "UrgencyDecision", fontsize=9)
    box(ax, 0.3, 1.6, 2.6, 0.8, "client-side aggregator:\ndecision statistics (not weights)", fontsize=8)
    arrow(ax, 1.6, 4.6, 1.6, 4.4)
    arrow(ax, 1.6, 3.6, 1.6, 3.4)
    arrow(ax, 1.6, 2.6, 1.6, 2.4)
    box(ax, 4.0, 3.0, 2.6, 1.2, "Network (protobuf)\nRoundStart -> ClientUpdate ->\nAggregationResult", color="#e6f2ff", fontsize=8)
    arrow(ax, 2.9, 2.0, 4.0, 3.4)
    box(ax, 7.4, 5.2, 3.0, 1.2, "Server\nfederated aggregator\n(FedAvg over decision statistics)", color="#e6ffe6", bold=True, fontsize=8)
    box(ax, 7.4, 3.8, 3.0, 1.0, "regional hotspot view", fontsize=8)
    box(ax, 7.4, 2.4, 3.0, 1.0, "escalation pattern view", fontsize=8)
    box(ax, 7.4, 1.0, 3.0, 1.0, "urgency histogram", fontsize=8)
    arrow(ax, 6.6, 3.6, 7.4, 5.6)
    arrow(ax, 8.9, 5.2, 8.9, 4.8)
    arrow(ax, 8.9, 3.8, 8.9, 3.4)
    arrow(ax, 8.9, 2.4, 8.9, 2.0)
    ax.text(5.5, 0.3, "Design-level diagram; clients simulated", fontsize=8, style="italic", ha="center")
    plt.tight_layout()
    plt.savefig(os.path.join(HERE, "fig1_federation_architecture.png"), dpi=150)
    plt.close()


def fig2():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.text(2.5, 5.6, "Transmitted to server", fontsize=12, fontweight="bold", ha="center", color="#1a6b3a")
    ax.text(7.5, 5.6, "Not transmitted", fontsize=12, fontweight="bold", ha="center", color="#8b1a1a")
    left = ["tier histograms (urgency_counts)", "escalation counts", "total counts",
            "DP-noise metadata (dp_epsilon, dp_noise_applied)", "schema_version",
            "client_id", "round_id"]
    right = ["leaf images", "weather records", "crop-stage records",
             "pest-trap records", "per-farm identifiers"]
    for i, t in enumerate(left):
        box(ax, 0.5, 4.9 - i * 0.62, 4.0, 0.5, t, color="#e6ffe6", fontsize=8)
    for i, t in enumerate(right):
        box(ax, 5.5, 4.9 - i * 0.62, 4.0, 0.5, t, color="#ffe6e6", fontsize=8)
    ax.plot([5.0, 5.0], [0.6, 5.3], linestyle="--", color="#555", linewidth=1.5)
    ax.text(5.0, 5.45, "client-server boundary", fontsize=8, style="italic", ha="center")
    ax.text(5.0, 0.25, "Design-level diagram", fontsize=8, style="italic", ha="center")
    plt.tight_layout()
    plt.savefig(os.path.join(HERE, "fig2_privacy_data_flow.png"), dpi=150)
    plt.close()


def fig4():
    import json
    rep = json.load(open(os.path.join(PHASE7, "p7_typical", "partition_report.json")))
    clients = list(rep.keys())
    stages = set()
    for c in clients:
        stages.update(rep[c]["crop_stages"].keys())
    stages = sorted(s for s in stages if s != "None")
    fig, ax = plt.subplots(figsize=(8, 5))
    bottom = [0] * len(clients)
    for st in stages:
        vals = [rep[c]["crop_stages"].get(st, 0) for c in clients]
        ax.bar(clients, vals, bottom=bottom, label=st)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_ylabel("timestep count")
    ax.set_title("Non-IID partitions by crop stage (illustrative, synthetic)")
    ax.legend(title="crop stage", fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(HERE, "fig4_non_iid_partitions.png"), dpi=150)
    plt.close()


def fig6():
    pb = {}
    with open(os.path.join(PHASE7, "benchmark", "proto_payload_bytes.txt")) as f:
        for line in f:
            if ":" in line:
                k, v = line.strip().split(":")
                pb[k.strip()] = v.strip()
    fig, ax = plt.subplots(figsize=(7, 4))
    names = list(pb.keys())
    vals = [int(v.split()[0]) for v in pb.values()]
    ax.bar(names, vals, color="#9ecae9")
    ax.set_ylabel("bytes")
    ax.set_title("Serialized protobuf payload size (development machine)")
    for i, v in enumerate(vals):
        ax.text(i, v + 1, str(v), ha="center", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(HERE, "fig6_communication_cost.png"), dpi=150)
    plt.close()


def fig7():
    import csv
    rounds = list(csv.DictReader(open(os.path.join(PHASE7, "p7_typical", "rounds.csv"))))
    xs = [int(r["round_id"]) for r in rounds]
    part = [int(r["clients_participated"]) for r in rounds]
    skip = [int(r["clients_skipped"]) for r in rounds]
    tot = [int(r["aggregated_total_decisions"]) for r in rounds]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(xs, part, marker="o", label="clients_participated")
    ax.plot(xs, skip, marker="s", label="clients_skipped")
    ax.plot(xs, tot, marker="^", label="aggregated_total_decisions")
    ax.set_xlabel("round")
    ax.set_ylabel("count")
    ax.set_title("Round timeline, p7_typical (illustrative, synthetic)")
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(HERE, "fig7_round_timeline.png"), dpi=150)
    plt.close()


def main():
    fig1(); fig2(); fig4(); fig6(); fig7()
    src3 = os.path.join(PHASE7, "figures", "nclients_sweep.png")
    if os.path.exists(src3):
        shutil.copyfile(src3, os.path.join(HERE, "fig3_fedavg_trace.png"))
    src5 = os.path.join(PHASE7, "figures", "epsilon_sweep.png")
    if os.path.exists(src5):
        shutil.copyfile(src5, os.path.join(HERE, "fig5_dp_epsilon_sweep.png"))
    print("done")


if __name__ == "__main__":
    main()
