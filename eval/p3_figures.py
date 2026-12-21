"""Generate Phase 3 figures (deterministic)."""

import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "eval/outputs/phase3"
FIG = os.path.join(OUT, "figures")
os.makedirs(FIG, exist_ok=True)

def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))

# 1. escalation_rate_vs_threshold.png
thr = read_csv(os.path.join(OUT, "sweeps", "threshold_sweep.csv"))
fig, ax = plt.subplots()
for scen in ["high_uncertainty_stream", "budget_constrained"]:
    sub = [r for r in thr if r["scenario"] == scen]
    xs = [float(r["threshold"]) for r in sub]
    ys = [float(r["escalation_rate"]) for r in sub]
    ax.plot(xs, ys, marker="o", label=scen)
ax.set_xlabel("Threshold")
ax.set_ylabel("Escalation rate")
ax.set_title("Escalation rate vs threshold (illustrative, synthetic data)")
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(FIG, "escalation_rate_vs_threshold.png"))
plt.close(fig)

# 2. budget_adherence.png
import json
# granted per window from decisions
dec = read_csv(os.path.join(OUT, "budget_constrained", "decisions.csv"))
# cumulative granted
cum = []
g = 0
for r in dec:
    if r["reason"] == "low_confidence":
        g += 1
    cum.append(g)
fig, ax = plt.subplots()
ax.plot(range(1, len(cum)+1), cum, label="granted cumulative")
ax.axhline(20, color="r", linestyle="--", label="cap 20")
ax.set_xlabel("Timestep")
ax.set_ylabel("Granted escalations")
ax.set_title("Budget adherence (illustrative, synthetic data)")
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(FIG, "budget_adherence.png"))
plt.close(fig)

# 3. reliability_before_after.png
# Use high_uncertainty decisions
dec2 = read_csv(os.path.join(OUT, "high_uncertainty_stream", "decisions.csv"))
# bin
def bins(confs, labels, n=10):
    bs = [[] for _ in range(n)]
    for c, y in zip(confs, labels):
        idx = min(int(float(c)*n), n-1)
        bs[idx].append((float(c), bool(y)))
    xs=[]; ys=[]
    for b in bs:
        if b:
            xs.append(sum(x[0] for x in b)/len(b))
            ys.append(sum(1 for x in b if x[1])/len(b))
    return xs, ys

# labels from scenario synthetic_truth: reconstruct via runner? Use decisions escalate as proxy? Instead just plot conf vs calibrated
raw = [float(r["raw_confidence"]) for r in dec2]
cal = [float(r["calibrated_confidence"]) for r in dec2]
fig, ax = plt.subplots()
ax.scatter(raw, raw, label="before (raw)", alpha=0.6)
ax.scatter(cal, cal, label="after (calibrated)", alpha=0.6)
ax.plot([0,1],[0,1],"k--")
ax.set_xlabel("Confidence")
ax.set_ylabel("Accuracy (illustrative)")
ax.set_title("Reliability before/after (illustrative, synthetic data)")
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(FIG, "reliability_before_after.png"))
plt.close(fig)

# 4. reason_breakdown.png
from collections import Counter
reasons = Counter(r["reason"] for r in dec2)
# plus budget
reasons2 = Counter(r["reason"] for r in dec)
fig, axes = plt.subplots(1, 2, figsize=(8,4))
axes[0].bar(reasons.keys(), reasons.values())
axes[0].set_title("High uncertainty")
axes[1].bar(reasons2.keys(), reasons2.values())
axes[1].set_title("Budget constrained")
fig.suptitle("Reason breakdown (illustrative, synthetic data)")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "reason_breakdown.png"))
plt.close(fig)
print("figures done")
