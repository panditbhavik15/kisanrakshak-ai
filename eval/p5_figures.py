"""Phase 5 paper figures (matplotlib)."""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIGDIR = "eval/outputs/phase5/figures"
os.makedirs(FIGDIR, exist_ok=True)


def _load_decisions(name):
    path = os.path.join("eval/outputs/phase5", name, "decisions_phase5.csv")
    with open(path) as f:
        return list(csv.DictReader(f))


def urgency_tier_timeline():
    rows = _load_decisions("p5_full_pipeline_typical")
    tiers = [r["urgency_tier"] for r in rows]
    color = {"Monitor": "#9ecae9", "Scout": "#a1d99b", "Treat-now": "#fdae6b", "Escalate": "#f16913"}
    fig, ax = plt.subplots(figsize=(8, 3))
    for i, t in enumerate(tiers):
        ax.bar(i + 1, 1, color=color.get(t, "grey"))
    ax.set_xticks(range(1, len(rows) + 1))
    ax.set_xlabel("Timestep")
    ax.set_yticks([])
    ax.set_title("Urgency tier across timesteps (typical) — illustrative, synthetic data")
    for i, t in enumerate(tiers):
        ax.text(i + 1, 0.5, t, ha="center", va="center", fontsize=7, rotation=90)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGDIR, "urgency_tier_timeline.png"))
    plt.close(fig)


def net_benefit_timeline():
    rows = _load_decisions("p5_full_pipeline_typical")
    nbs = [float(r["net_benefit"]) for r in rows]
    costs = [float(r["action_cost"]) for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(range(1, len(rows) + 1), nbs, marker="o", label="net_benefit")
    ax.plot(range(1, len(rows) + 1), costs, marker="s", label="action_cost")
    ax.axhline(0, color="grey", linestyle="--")
    ax.set_xlabel("Timestep")
    ax.set_ylabel("INR (illustrative)")
    ax.set_title("Net benefit and action cost — illustrative, synthetic data")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(FIGDIR, "net_benefit_timeline.png"))
    plt.close(fig)


def tier_threshold_sweep_fig():
    import csv as _csv
    path = "eval/outputs/phase5/sweeps/tier_threshold_sweep.csv"
    with open(path) as f:
        rows = list(_csv.DictReader(f))
    # aggregate by threshold
    thr = sorted(set(float(r["treat_threshold"]) for r in rows))
    esc = [sum(int(r["Escalate"]) for r in rows if float(r["treat_threshold"]) == t) for t in thr]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(thr, esc, marker="o")
    ax.set_xlabel("Treat threshold")
    ax.set_ylabel("Escalate row count")
    ax.set_title("Tier threshold sweep — illustrative, synthetic data")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGDIR, "tier_threshold_sweep.png"))
    plt.close(fig)


if __name__ == "__main__":
    urgency_tier_timeline()
    net_benefit_timeline()
    tier_threshold_sweep_fig()
    print("figures done")