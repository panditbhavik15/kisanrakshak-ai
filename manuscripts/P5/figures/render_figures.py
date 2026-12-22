"""Render the three P5 diagrams that do not exist as image files.

Run from the repository root:
    python manuscripts/P5/figures/render_figures.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path("manuscripts/P5/figures")


def box(ax, x, y, w, h, text, fc="#eef3fa", ec="#2b4c7e"):
    p = FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor=fc, edgecolor=ec, linewidth=1.2)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=9, wrap=True)


def arrow(ax, x0, y0, x1, y1):
    a = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="->",
                        mutation_scale=12, linewidth=1.2, color="#2b4c7e")
    ax.add_patch(a)


def footer(ax, text):
    ax.text(0.5, 0.02, text, ha="center", va="bottom", fontsize=8,
            style="italic", color="#555555", transform=ax.transAxes)


def fig1():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    ys = 1.3
    xs = [0.2, 1.7, 3.2, 4.7, 6.2, 7.7]
    labels = ["Records", "FieldStateUpdater", "FieldState",
              "CausalGraph.evaluate", "Explainer", "ExplanationRecord"]
    widths = [1.1, 1.4, 1.1, 1.4, 1.1, 1.4]
    for x, w, lab in zip(xs, widths, labels):
        box(ax, x, ys, w, 0.7, lab)
    for i in range(len(xs) - 1):
        arrow(ax, xs[i] + widths[i], ys + 0.35, xs[i + 1], ys + 0.35)
    # advisory surface below explanation
    box(ax, 7.7, 0.3, 1.4, 0.6, "Advisory surface (planned)", fc="#f5f5f5")
    arrow(ax, 8.4, 1.3, 8.4, 0.9)
    footer(ax, "Design-level diagram. All values illustrative and synthetic.")
    fig.tight_layout()
    fig.savefig(OUT / "fig1_twin_explainer_architecture.png", dpi=150)
    plt.close(fig)


def fig6():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    ys = 1.3
    xs = [0.3, 2.0, 3.9, 5.8, 7.7]
    labels = ["FieldState", "CausalGraph.evaluate\n(list of CausalTrace)",
              "ranked_factors\n(sorted by contribution)",
              "narrative with\ncited rule_ids",
              "ExplanationRecord"]
    widths = [1.2, 1.7, 1.7, 1.7, 1.4]
    for x, w, lab in zip(xs, widths, labels):
        box(ax, x, ys, w, 0.8, lab)
    for i in range(len(xs) - 1):
        arrow(ax, xs[i] + widths[i], ys + 0.4, xs[i + 1], ys + 0.4)
    footer(ax, "Design-level diagram. All values illustrative and synthetic.")
    fig.tight_layout()
    fig.savefig(OUT / "fig6_explanation_generation_flow.png", dpi=150)
    plt.close(fig)


def fig7():
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    # cycle boxes
    box(ax, 0.4, 2.5, 1.8, 0.7, "New records\narrive")
    box(ax, 2.8, 2.5, 2.0, 0.7, "FieldStateUpdater.update")
    box(ax, 5.4, 2.5, 1.8, 0.7, "FieldState")
    box(ax, 8.0, 2.5, 1.6, 0.7, "CausalGraph.evaluate")
    arrow(ax, 2.2, 2.85, 2.8, 2.85)
    arrow(ax, 4.8, 2.85, 5.4, 2.85)
    arrow(ax, 7.2, 2.85, 8.0, 2.85)
    # updater details
    box(ax, 1.0, 0.6, 8.2, 1.3,
        "Updater steps (deterministic, illustrative):\n"
        "1. decay disease_pressure by pressure_decay_per_step\n"
        "2. weather record: append to weather_window, keep last N by observed_at\n"
        "3. recompute active conditions; add matched rule weights; cap at 1.0\n"
        "4. crop-stage record: update crop_stage and crop; recompute pressure\n"
        "5. unknown or empty record: skip and return unchanged state",
        fc="#f5f5f5")
    footer(ax, "Design-level diagram. All values illustrative and synthetic.")
    fig.tight_layout()
    fig.savefig(OUT / "fig7_field_state_update_cycle.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig1()
    fig6()
    fig7()
    print("rendered fig1, fig6, fig7")