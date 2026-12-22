"""Render P7 diagrams (fig1 economics architecture, fig2 tier decision tree).

Run from repository root:
  python manuscripts/P7/figures/render_figures.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def box(ax, x, y, w, h, text, color="#d9e2f3"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                       facecolor=color, edgecolor="black", linewidth=1.0)
    ax.add_patch(p)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=9, wrap=True)


def arrow(ax, x1, y1, x2, y2):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->", mutation_scale=12,
                        linewidth=1.0, color="black")
    ax.add_patch(a)


def fig1():
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
    # inputs
    box(ax, 0.2, 2.6, 1.6, 0.8, "RiskAssessment\n(risk_score,\nconfidence)", "#fde9d9")
    box(ax, 0.2, 1.2, 1.6, 0.8, "crop_stage /\narea_hectares", "#fde9d9")
    box(ax, 0.2, 0.0, 1.6, 0.8, "EscalationDecision\n(escalate, reason)", "#fde9d9")
    # cost_model.compare
    box(ax, 2.6, 1.8, 2.0, 1.2, "economics.compare\n(cost_model)\nCostComparison", "#d9e2f3")
    # urgency.decide_tier
    box(ax, 5.4, 1.8, 2.0, 1.2, "economics.decide_tier\n(urgency)\nUrgencyDecision", "#d9e2f3")
    # output
    box(ax, 8.2, 1.8, 1.6, 1.2, "UrgencyDecision\n(tier, reason,\ncost_comparison,\nescalated)", "#e2efda")
    arrow(ax, 1.8, 3.0, 2.6, 2.6)
    arrow(ax, 1.8, 1.6, 2.6, 2.2)
    arrow(ax, 1.8, 0.4, 5.4, 1.9)
    arrow(ax, 4.6, 2.4, 5.4, 2.4)
    arrow(ax, 7.4, 2.4, 8.2, 2.4)
    ax.text(5.0, 0.2, "Design-level diagram; illustrative parameters", ha="center", fontsize=8, style="italic")
    fig.tight_layout()
    fig.savefig("manuscripts/P7/figures/fig1_economics_architecture.png", dpi=150)
    plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 9); ax.set_ylim(0, 6); ax.axis("off")
    # decision tree nodes
    def node(x, y, text, color="#d9e2f3"):
        box(ax, x, y, 2.0, 0.7, text, color)
    node(3.5, 5.0, "Input: risk_score,\ncost_comparison,\nescalation_decision", "#fde9d9")
    # branches
    node(0.5, 3.6, "escalate == True\n-> Escalate\n(uncertainty_escalation)", "#f8cbad")
    node(3.0, 3.6, "risk_score >= treat (0.75)\n-> Treat-now\n(risk_above_treat_threshold)", "#f8cbad")
    node(5.5, 3.6, "net_benefit > 0\n-> Scout\n(positive_net_benefit_...)", "#f8cbad")
    node(7.0, 2.0, "risk_score >= monitor (0.30)\n-> Monitor\n(risk_between_...)", "#f8cbad")
    node(7.0, 0.6, "else\n-> Monitor\n(risk_below_...)", "#f8cbad")
    arrow(ax, 4.5, 5.0, 1.5, 4.3)
    arrow(ax, 4.5, 5.0, 4.0, 4.3)
    arrow(ax, 4.5, 5.0, 6.5, 4.3)
    arrow(ax, 6.5, 3.6, 8.0, 2.7)
    arrow(ax, 6.5, 3.6, 8.0, 1.3)
    ax.text(4.5, 0.1, "Design-level diagram; thresholds illustrative", ha="center", fontsize=8, style="italic")
    fig.tight_layout()
    fig.savefig("manuscripts/P7/figures/fig2_tier_decision_tree.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    print("rendered fig1, fig2")