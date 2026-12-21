"""Generate Phase 6 feature and paper figures."""

from __future__ import annotations
import csv, os, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "eval/outputs/phase6"
FEAT = os.path.join(OUT, "_features")
FIGS = os.path.join(OUT, "figures")
os.makedirs(FEAT, exist_ok=True)
os.makedirs(FIGS, exist_ok=True)

def save(path, fig):
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)

# Feature 1 grounded response card
fig, ax = plt.subplots(figsize=(8,4))
ax.axis("off")
text = "Advisory: Early blight appears as concentric dark spots...\nRecommended action: Early blight appears...\nSource: ICAR, 2016...\nillustrative, synthetic data"
ax.text(0.05, 0.5, text, wrap=True, fontsize=10)
fig.suptitle("F1 Grounded Response (illustrative, synthetic data)")
save(os.path.join(FEAT, "f1_grounded_response.png"), fig)

# Feature 2 refusal behavior
reasons = ["no_kb_match", "low_retrieval_score", "tier_not_covered", "escalation_required"]
counts = [5, 0, 0, 0]
fig, ax = plt.subplots(figsize=(6,4))
ax.bar(reasons, counts)
ax.set_title("Refusal Behavior (illustrative, synthetic data)")
ax.set_ylabel("count")
save(os.path.join(FEAT, "f2_refusal_behavior.png"), fig)

# Feature 3 multilingual
fig, ax = plt.subplots(figsize=(8,4))
ax.axis("off")
ax.text(0.1,0.7,"EN: Advisory: ...", fontsize=10)
ax.text(0.1,0.4,"HI: Salah: ...", fontsize=10)
ax.text(0.1,0.1,"MR: Salah: ...", fontsize=10)
fig.suptitle("Multilingual (illustrative, synthetic data)")
save(os.path.join(FEAT, "f3_multilingual.png"), fig)

# Feature 4 grounded vs ungrounded
fig, ax = plt.subplots(figsize=(8,4))
ax.axis("off")
ax.text(0.05,0.6,"Grounded (template) with citations", fontsize=10)
ax.text(0.55,0.6,"Ungrounded (hypothetical) no citations", fontsize=10)
fig.suptitle("Grounded vs Ungrounded (illustrative, synthetic data)")
save(os.path.join(FEAT, "f4_grounded_comparison.png"), fig)

# Feature 5 audit trail
fig, ax = plt.subplots(figsize=(8,4))
ax.axis("off")
ax.text(0.05,0.5,"question -> retrieved entry -> advisory -> audit record\nillustrative, synthetic data", fontsize=10)
fig.suptitle("Audit Trail (illustrative, synthetic data)")
save(os.path.join(FEAT, "f5_audit_trail.png"), fig)

# Feature 6 docker reproduce
fig, ax = plt.subplots(figsize=(8,4))
ax.axis("off")
ax.text(0.05,0.5,"$ docker compose run --rm research\n...\nREPRODUCE_ALL OK\nillustrative, synthetic data", fontsize=10, family="monospace")
fig.suptitle("Docker Reproduce (illustrative, synthetic data)")
save(os.path.join(FEAT, "f6_docker_reproduce.png"), fig)

# Paper figures
# kb_coverage
import collections
kb_entries = []
import yaml, glob
for p in glob.glob("advisory/kb/entries/*.yaml"):
    with open(p) as f:
        kb_entries.append(yaml.safe_load(f))
crops = collections.Counter(e["crop"] for e in kb_entries)
fig, ax = plt.subplots(figsize=(6,4))
ax.bar(list(crops.keys()), list(crops.values()))
ax.set_title("KB coverage (illustrative, synthetic data)")
save(os.path.join(FIGS, "kb_coverage.png"), fig)

# refusal rate by reason
rows = list(csv.DictReader(open(os.path.join(OUT, "advisory_eval", "gold_eval_results.csv"))))
reason_counts = collections.Counter(r["refusal_reason"] for r in rows if r["refusal"]=="True")
fig, ax = plt.subplots(figsize=(6,4))
ax.bar(list(reason_counts.keys()) or ["none"], list(reason_counts.values()) or [0])
ax.set_title("Refusal rate by reason (illustrative, synthetic data)")
save(os.path.join(FIGS, "refusal_rate_by_reason.png"), fig)

# faithfulness by language
bylang = collections.defaultdict(list)
for r in rows:
    bylang[r["language"]].append(r["faithfulness_ok"]=="True")
rates = {k: (sum(v)/len(v) if v else 0) for k,v in bylang.items()}
fig, ax = plt.subplots(figsize=(6,4))
ax.bar(list(rates.keys()), list(rates.values()))
ax.set_ylim(0,1.1)
ax.set_title("Faithfulness by language (illustrative, synthetic data)")
save(os.path.join(FIGS, "faithfulness_by_language.png"), fig)
print("done")
