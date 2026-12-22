"""Render P3 diagrams that do not exist as captured outputs.

Run from the repository root:
    python manuscripts/P3/figures/render_figures.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent


def box(ax, x, y, w, h, text):
    patch = FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.05",
        linewidth=1.2, edgecolor="black", facecolor="white")
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)


def arrow(ax, x0, y0, x1, y1):
    a = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="->",
                        mutation_scale=12, linewidth=1.2, color="black")
    ax.add_patch(a)


def render_fig1():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    y = 1.2
    h = 0.7
    w = 1.5
    x = [0.2, 2.1, 4.0, 5.9, 7.8]
    labels = ["RiskAssessment", "TemperatureScaler", "EscalationGate",
              "ReviewBudget", "AuditLog"]
    for xi, lab in zip(x, labels):
        box(ax, xi, y, w, h, lab)
    for i in range(len(x) - 1):
        arrow(ax, x[i] + w, y + h / 2, x[i + 1], y + h / 2)
    # bidirectional gate <-> budget
    arrow(ax, x[3], y + h / 2 + 0.15, x[2] + w, y + h / 2 + 0.15)
    ax.text(5.0, 2.35, "Design-level diagram", ha="center", va="center",
            fontsize=9, style="italic")
    fig.tight_layout()
    fig.savefig(OUT / "fig1_uncertainty_architecture.png", dpi=150)
    plt.close(fig)


def render_fig6():
    import csv
    path = ROOT / "eval" / "outputs" / "phase3" / "budget_constrained" / "decisions.csv"
    rows = list(csv.DictReader(path.open()))
    timesteps = list(range(1, len(rows) + 1))
    remaining = [int(r["budget_remaining"]) for r in rows]
    used = [20 - r for r in remaining]
    window_size = 100
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(timesteps, used, marker="o", label="Reviews used in window")
    ax.plot(timesteps, [20] * len(timesteps), linestyle="--",
            label="max_reviews_per_window = 20 (illustrative)")
    ax.set_xlabel("Timestep (synthetic stream)")
    ax.set_ylabel("Review count")
    ax.set_title("Budget window timeline, budget_constrained scenario")
    ax.legend(fontsize=8)
    ax.text(0.5, -0.18, "Illustrative, synthetic data", transform=ax.transAxes,
            ha="center", fontsize=9, style="italic")
    fig.tight_layout()
    fig.savefig(OUT / "fig6_budget_window_timeline.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    render_fig1()
    render_fig6()
    print("rendered fig1_uncertainty_architecture.png and fig6_budget_window_timeline.png")
