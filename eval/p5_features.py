"""Phase 5 feature figures (screenshot-ready)."""

import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from economics.cost_model import _compare_from_config, load_config_dict
from economics.sensitivity import tornado_analysis, monte_carlo

FEAT = "eval/outputs/phase5/_features"
CAP = "eval/outputs/phase5/_captures"
os.makedirs(FEAT, exist_ok=True)
os.makedirs(CAP, exist_ok=True)
os.makedirs("eval/outputs/phase5/figures", exist_ok=True)

CFG = load_config_dict("economics/config.yaml")


def f1_tier_ladder():
    rows = list(csv.DictReader(open("eval/outputs/phase5/p5_full_pipeline_typical/decisions_phase5.csv")))
    risks = [float(r["risk_score"]) for r in rows]
    fig, ax = plt.subplots(figsize=(9, 3))
    # stacked bar of tiers as ranges
    thresholds = [0.0, 0.3, 0.5, 0.75, 1.0]
    colors = ["#9ecae9", "#a1d99b", "#fdae6b", "#f16913"]
    labels = ["Monitor", "Scout", "Treat-now", "Escalate"]
    left = 0.0
    for i in range(4):
        w = thresholds[i + 1] - thresholds[i]
        ax.barh(0, w, left=thresholds[i], color=colors[i], label=labels[i], height=0.5)
    for r in risks:
        ax.plot(r, 0.5, "ko", markersize=4)
    ax.axvline(0.3, color="black", linestyle=":")
    ax.axvline(0.5, color="black", linestyle=":")
    ax.axvline(0.75, color="black", linestyle=":")
    ax.set_xlim(0, 1)
    ax.set_yticks([])
    ax.set_xlabel("risk_score")
    ax.set_title("Urgency tier ladder — illustrative, synthetic data")
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FEAT, "f1_tier_ladder.png"))
    plt.close(fig)


def f2_cost_comparison():
    rows = list(csv.DictReader(open("eval/outputs/phase5/p5_full_pipeline_typical/decisions_phase5.csv")))
    n = len(rows)
    x = range(n)
    a = [float(r["expected_loss_no_action"]) for r in rows]
    b = [float(r["action_cost"]) * 0 + float(r["expected_loss_no_action"]) * 0.0 for r in rows]  # placeholder
    # expected_loss_if_action not in csv; recompute approx = no_action*0 (residual 1) -> 0; use no_action - net_benefit - cost
    action = [float(r["action_cost"]) for r in rows]
    loss_action = [float(r["expected_loss_no_action"]) - float(r["net_benefit"]) - float(r["action_cost"]) for r in rows]
    width = 0.25
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar([i - width for i in x], a, width, label="loss_no_action")
    ax.bar(x, loss_action, width, label="loss_if_action")
    ax.bar([i + width for i in x], action, width, label="action_cost")
    ax.set_xlabel("Timestep")
    ax.set_ylabel("INR (illustrative)")
    ax.set_title("Cost comparison per timestep — illustrative, synthetic data")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FEAT, "f2_cost_comparison.png"))
    plt.close(fig)


def f3_break_even():
    scores = [round(i * 0.05, 2) for i in range(0, 21)]
    fig, ax = plt.subplots(figsize=(8, 4))
    for stage in ["vegetative", "flowering", "fruiting"]:
        rows = []
        for r in scores:
            cc = _compare_from_config(r, stage, 1.0, CFG)
            rows.append((r, cc.net_benefit_of_action_inr, cc.break_even_risk_score))
        xs = [x[0] for x in rows]
        ys = [x[1] for x in rows]
        ax.plot(xs, ys, marker=".", label=stage)
        be = rows[0][2]
        ax.plot(be, 0, "o", label=f"{stage} break-even {be}")
    ax.axhline(0, color="grey", linestyle="--")
    ax.set_xlabel("risk_score")
    ax.set_ylabel("net_benefit (INR, illustrative)")
    ax.set_title("Break-even curve — illustrative, synthetic data")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(FEAT, "f3_break_even.png"))
    plt.close(fig)


def f4_tornado():
    rows = tornado_analysis(0.6, "flowering", config_path="economics/config.yaml")
    params = [r["parameter"] for r in rows]
    swings = [r["swing_abs"] for r in rows]
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(params[::-1], swings[::-1])
    ax.set_xlabel("swing_abs (INR, illustrative)")
    ax.set_title("Tornado sensitivity (base_risk=0.6) — illustrative, synthetic data")
    fig.tight_layout()
    fig.savefig(os.path.join(FEAT, "f4_tornado.png"))
    plt.close(fig)


def f5_monte_carlo():
    ranges = CFG["sensitivity"]["ranges"]
    seed = 42
    rng = random.Random(seed)
    vals = []
    for _ in range(1000):
        cfg_t = __import__("copy").deepcopy(CFG)
        from economics.sensitivity import _set_nested
        for param, (lo, hi) in ranges.items():
            _set_nested(cfg_t, param, rng.uniform(float(lo), float(hi)))
        from economics.cost_model import _compare_from_config
        cc = _compare_from_config(0.6, "flowering", 1.0, cfg_t)
        vals.append(cc.net_benefit_of_action_inr)
    mc = monte_carlo(0.6, "flowering", trials=1000, seed=42, config_path="economics/config.yaml")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(vals, bins=30, color="#9ecae9", edgecolor="black")
    for v, c in [(mc["net_benefit_p05"], "red"), (mc["net_benefit_p50"], "green"), (mc["net_benefit_p95"], "red")]:
        ax.axvline(v, color=c, linestyle="--")
    ax.axvspan(mc["net_benefit_p05"], mc["net_benefit_p95"], alpha=0.1, color="grey")
    ax.set_xlabel("net_benefit (INR, illustrative)")
    ax.set_title("Monte Carlo net benefit (base_risk=0.6) — illustrative, synthetic data")
    fig.tight_layout()
    fig.savefig(os.path.join(FEAT, "f5_monte_carlo.png"))
    plt.close(fig)


def f6_pipeline_trace():
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.axis("off")
    steps = ["records", "fusion.score", "uncertainty gate", "twin explain", "economics.compare", "decide_tier", "UrgencyDecision"]
    for i, s in enumerate(steps):
        ax.text(0.1, 1 - i * 0.12, f"{i+1}. {s}", fontsize=11, family="monospace")
    ax.text(0.1, 0.05, "illustrative, synthetic data", fontsize=9, style="italic")
    fig.tight_layout()
    fig.savefig(os.path.join(FEAT, "f6_pipeline_trace.png"))
    plt.close(fig)


if __name__ == "__main__":
    f1_tier_ladder()
    f2_cost_comparison()
    f3_break_even()
    f4_tornado()
    f5_monte_carlo()
    f6_pipeline_trace()
    print("feature figures done")