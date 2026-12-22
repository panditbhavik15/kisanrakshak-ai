import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

# Figure 1: advisory pipeline
fig, ax = plt.subplots(figsize=(12, 4))
ax.set_xlim(0, 12)
ax.set_ylim(0, 4)
ax.axis("off")

boxes = [
    (0.2, 1.5, "UrgencyDecision\nExplanationRecord\nRiskAssessment"),
    (2.2, 1.5, "Query builder"),
    (4.0, 1.5, "BM25 retriever"),
    (5.8, 1.5, "Refusal policy"),
    (7.6, 1.5, "Template generator"),
    (9.4, 1.5, "Multilingual\nscaffolding"),
    (11.0, 1.5, "AdvisoryResponse\nAudit log"),
]
for x, y, label in boxes:
    patch = FancyBboxPatch((x, y), 1.5, 1.0, boxstyle="round,pad=0.05",
                           facecolor="#e8f0fe", edgecolor="#333333")
    ax.add_patch(patch)
    ax.text(x + 0.75, y + 0.5, label, ha="center", va="center", fontsize=8)

for i in range(len(boxes) - 1):
    x1 = boxes[i][0] + 1.5
    y1 = boxes[i][1] + 0.5
    x2 = boxes[i + 1][0]
    y2 = boxes[i + 1][1] + 0.5
    arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->", mutation_scale=12)
    ax.add_patch(arrow)

ax.text(6, 0.3, "Design-level diagram", ha="center", fontsize=9, style="italic")
fig.tight_layout()
fig.savefig("manuscripts/P6/figures/fig1_advisory_pipeline.png", dpi=150)
plt.close(fig)

# Figure 2: refusal decision tree
fig, ax = plt.subplots(figsize=(10, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")

def box(x, y, text, color="#fde9e9"):
    p = FancyBboxPatch((x, y), 2.0, 0.8, boxstyle="round,pad=0.05",
                       facecolor=color, edgecolor="#333333")
    ax.add_patch(p)
    ax.text(x + 1.0, y + 0.4, text, ha="center", va="center", fontsize=8)

box(4.0, 5.0, "Query + results +\nUrgencyDecision", "#e8f0fe")
box(1.0, 3.5, "no_kb_match\n(BM25 empty)")
box(3.5, 3.5, "low_retrieval_score\n(top score < threshold)")
box(6.0, 3.5, "tier_not_covered\n(no entry matches tier)")
box(8.0, 3.5, "escalation_required\n(escalated and no\nTreat-now/Escalate)")

for x in (2.0, 4.5, 7.0, 9.0):
    arrow = FancyArrowPatch((5.0, 5.0), (x, 4.3), arrowstyle="->", mutation_scale=12)
    ax.add_patch(arrow)

ax.text(5, 0.3, "Design-level diagram", ha="center", fontsize=9, style="italic")
fig.tight_layout()
fig.savefig("manuscripts/P6/figures/fig2_refusal_decision_tree.png", dpi=150)
plt.close(fig)
print("rendered")