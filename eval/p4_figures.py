import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
"""Generate Phase 4 figures (deterministic)."""

import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "eval/outputs/phase4"
FIG = os.path.join(OUT, "figures")
os.makedirs(FIG, exist_ok=True)


def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


# 1. twin_pressure_timeline.png
fig, ax = plt.subplots()
for scen in ["twin_onset_extended", "twin_stable"]:
    rows = read_csv(os.path.join(OUT, scen, "twin_state.csv"))
    xs = list(range(1, len(rows) + 1))
    ys = [float(r["pressure"]) for r in rows]
    ax.plot(xs, ys, marker="o", label=scen)
ax.set_xlabel("Timestep")
ax.set_ylabel("Pressure")
ax.set_title("Twin pressure timeline (illustrative, synthetic data)")
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(FIG, "twin_pressure_timeline.png"))
plt.close(fig)

# 2. active_rule_heatmap.png
import json
onset = read_csv(os.path.join(OUT, "twin_onset_extended", "twin_state.csv"))
# build activation matrix: rule ids x timesteps
with open("twin/rules.yaml") as f:
    import yaml
    rules = yaml.safe_load(f)["rules"]
rule_ids = [r["id"] for r in rules]
# determine active per timestep from active_conditions? Use explanations top_factors
exp = json.load(open(os.path.join(OUT, "twin_onset_extended", "explanations.json")))["explanations"]
# map condition sets to rules
from twin.causal_graph import CausalGraph
g = CausalGraph("twin/rules.yaml")
mat = []
for rid in rule_ids:
    row = []
    for e in exp:
        # check if rule fired: top_factors contains its effect? approximate by conditions
        r = g.rule_by_id(rid)
        fired = any(all(c in (e.get("top_factors", [{}])[0].get("condition", "").split(", ") if e.get("top_factors") else []) for c in r.conditions) for _ in [0]) if False else False
        row.append(0)
    mat.append(row)
# Instead, recompute active conditions per timestep via updater logic is complex; use a simpler heatmap based on active_conditions string
# Rebuild: for each timestep, parse active_conditions
conds_per_ts = [r["active_conditions"].split(";") if r["active_conditions"] else [] for r in onset]
# map rule -> conditions; fired if all conditions active
for i, rid in enumerate(rule_ids):
    r = g.rule_by_id(rid)
    for j, conds in enumerate(conds_per_ts):
        if all(c in conds for c in r.conditions):
            mat[i][j] = 1
fig, ax = plt.subplots()
im = ax.imshow(mat, aspect="auto", cmap="Blues")
ax.set_yticks(range(len(rule_ids)))
ax.set_yticklabels(rule_ids)
ax.set_xlabel("Timestep")
ax.set_ylabel("Rule")
ax.set_title("Active rule heatmap (illustrative, synthetic data)")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "active_rule_heatmap.png"))
plt.close(fig)

# 3. rule_ablation_impact.png
ab = read_csv(os.path.join(OUT, "sweeps", "rule_ablation.csv"))
# aggregate pressure_change per rule (mean across scenarios)
from collections import defaultdict
agg = defaultdict(list)
for r in ab:
    agg[r["rule_id"]].append(float(r["pressure_change"]))
names = list(agg.keys())
vals = [sum(agg[n]) / len(agg[n]) for n in names]
fig, ax = plt.subplots()
ax.bar(names, vals)
ax.set_xlabel("Disabled rule")
ax.set_ylabel("Avg pressure change")
ax.set_title("Rule ablation impact (illustrative, synthetic data)")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "rule_ablation_impact.png"))
plt.close(fig)

# 4. explanation_factor_distribution.png
from collections import Counter
c = Counter()
for e in exp:
    for f in e.get("top_factors", []):
        c[f.get("condition", "")] += 1
fig, ax = plt.subplots()
ax.bar(list(c.keys()), list(c.values()))
ax.set_xlabel("Top factor")
ax.set_ylabel("Frequency")
ax.set_title("Explanation factor distribution (illustrative, synthetic data)")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "explanation_factor_distribution.png"))
plt.close(fig)
print("figures done")
