"""Generate Phase 4 figures (illustrative, synthetic)."""

from __future__ import annotations

import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "eval/outputs/phase4"


def load_explanations(scenario):
    path = os.path.join(OUT, scenario, "explanations.csv")
    with open(path) as f:
        return list(csv.DictReader(f))


def rule_freq(rows):
    from collections import Counter
    c = Counter()
    for r in rows:
        if r["rule_ids_fired"].strip():
            for rid in r["rule_ids_fired"].split(";"):
                c[rid] += 1
    return c


def fig_bar(scenario, fname):
    rows = load_explanations(scenario)
    c = rule_freq(rows)
    fig, ax = plt.subplots(figsize=(8, 4))
    if c:
        ids = sorted(c)
        vals = [c[i] for i in ids]
        ax.bar(ids, vals)
        ax.set_xticklabels(ids, rotation=45, ha="right")
    ax.set_title(f"Rule frequency - {scenario} (illustrative, synthetic data)")
    ax.set_ylabel("Frequency")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "figures", fname), dpi=100)
    plt.close(fig)


def fig_top_factor_timeline():
    rows = load_explanations("blight_onset_twin")
    xs = list(range(1, len(rows) + 1))
    ys = [float(r["top_contribution"]) for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(xs, ys, marker="o")
    ax.set_title("Top factor contribution per timestep - blight_onset_twin (illustrative, synthetic data)")
    ax.set_xlabel("Timestep")
    ax.set_ylabel("Top contribution")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "figures", "top_factor_timeline.png"), dpi=100)
    plt.close(fig)


def fig_zero_match():
    rows = load_explanations("blight_onset_twin")
    xs = list(range(1, len(rows) + 1))
    ys = [1 if r["rule_ids_fired"].strip() else 0 for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(xs, ys, marker="o")
    # mark zero-match timesteps
    for i, v in enumerate(ys):
        if v == 0:
            ax.annotate("zero-match", (xs[i], v), textcoords="offset points", xytext=(0, 10))
    ax.set_title("Zero-match annotated timeline - blight_onset_twin (illustrative, synthetic data)")
    ax.set_xlabel("Timestep")
    ax.set_ylabel("Has fired rule (1/0)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "figures", "zero_match_annotated.png"), dpi=100)
    plt.close(fig)


def main():
    os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
    fig_bar("blight_onset_twin", "rule_frequency_blight_onset.png")
    fig_bar("ambiguous_explanation", "rule_frequency_ambiguous.png")
    fig_top_factor_timeline()
    fig_zero_match()
    print("figures done")


if __name__ == "__main__":
    main()
