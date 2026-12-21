"""Generate publication manifest."""

from __future__ import annotations
import os, json, glob

def main():
    out_dir = "docs/publication_manifest"
    os.makedirs(out_dir, exist_ok=True)
    # P4 feature captures
    p4 = os.path.join(out_dir, "P4_feature_captures.md")
    with open(p4, "w", encoding="utf-8") as f:
        f.write("# P4 feature captures\n\n")
        f.write("| Figure | Path | Reproduction |\n|---|---|---|\n")
        f.write("| federated round metrics | eval/outputs/phase7/p7_typical/rounds.csv | python -m sim.p7_runner --scenario p7_typical --out eval/outputs/phase7/p7_typical |\n")
    # Paper P4
    paper = os.path.join(out_dir, "paper_P4.md")
    with open(paper, "w", encoding="utf-8") as f:
        f.write("# Paper P4\n\nFederated edge decision aggregation (illustrative, synthetic).\n")
    print("done")

if __name__ == "__main__":
    main()
