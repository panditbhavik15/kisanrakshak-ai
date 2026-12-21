"""Gold-set evaluation for the advisory layer."""

from __future__ import annotations

import argparse
import csv
import os
import sys
from typing import Any

import yaml

from advisory.kb_loader import KnowledgeBase
from advisory.retriever import BM25Retriever
from advisory.generator_template import TemplateGenerator
from advisory.refusal import RefusalPolicy


def _load_config(path: str) -> dict:
    import yaml as _y
    with open(path, "r", encoding="utf-8") as f:
        return _y.safe_load(f) or {}


def _make_risk(q: dict) -> Any:
    class R:
        pass
    r = R()
    r.assessment_id = q["question_id"]
    r.risk_score = 0.5
    r.confidence = 0.5
    r.escalation_flag = False
    r.explanation_ref = None
    r.source = "mock"
    r.query = q["question"]
    return r


def _make_urgency(q: dict) -> Any:
    class U:
        pass
    u = U()
    u.assessment_id = q["question_id"]
    u.urgency_tier = "Scout"
    u.tier_reason = "mock"
    u.escalated_from_uncertainty = False
    u.source = "mock"
    u.query = q["question"]
    return u


def _faithfulness_ok(text: str, cited_entries: list) -> bool:
    # Simple token check: each sentence must share a token with cited entries.
    import re
    sentences = [s.strip() for s in re.split(r"[.!?]", text) if s.strip()]
    if not sentences:
        return True
    kb_tokens = set()
    for e in cited_entries:
        for v in e.values():
            if isinstance(v, str):
                kb_tokens.update(re.findall(r"[a-z0-9]+", v.lower()))
    ok = True
    for s in sentences:
        toks = set(re.findall(r"[a-z0-9]+", s.lower()))
        # scaffolding-only sentences are allowed
        if toks & kb_tokens:
            continue
        if len(toks) < 4:
            continue
        ok = False
        break
    return ok


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gold", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    with open(args.gold, "r", encoding="utf-8") as f:
        gold = yaml.safe_load(f)
    questions = gold.get("questions", [])

    cfg = _load_config("advisory/config.yaml")
    kb = KnowledgeBase()
    kb.load("advisory/kb")
    retriever = BM25Retriever()
    retriever.fit(kb.entries())
    policy = RefusalPolicy(cfg.get("min_retrieval_score", 0.1), cfg.get("allowed_urgency_tiers", []))
    gen = TemplateGenerator(kb, retriever, refusal_policy=policy, top_k=cfg.get("top_k", 3))

    os.makedirs(args.out, exist_ok=True)
    rows = []
    for q in questions:
        u = _make_urgency(q)
        r = _make_risk(q)
        resp = gen.generate(u, None, r, language=q.get("language", "en"))
        cited_entries = [kb.get(eid) for eid in resp.kb_entry_ids_used if kb.get(eid)]
        faith = True
        if not resp.refusal:
            faith = _faithfulness_ok(resp.text, cited_entries)
        top_id = None
        top_score = 0.0
        res = retriever.search(q["question"], top_k=cfg.get("top_k", 3))
        if res:
            top_id = res[0]["entry_id"]
            top_score = res[0]["score"]
        matched = False
        if resp.kb_entry_ids_used and q.get("expected_entry_ids"):
            matched = any(e in q["expected_entry_ids"] for e in resp.kb_entry_ids_used)
        # for refusal expected, matched not applicable; set True if refusal matches expected
        if q.get("expected_refusal"):
            matched = bool(resp.refusal) == bool(q.get("expected_refusal"))
        rows.append({
            "question_id": q["question_id"],
            "language": q.get("language", "en"),
            "top_entry_id": top_id if top_id else "",
            "top_score": round(top_score, 6),
            "refusal": resp.refusal,
            "refusal_reason": resp.refusal_reason or "",
            "citations": ";".join(resp.citations),
            "faithfulness_ok": faith,
            "matched_expected_entry": matched,
        })

    out_csv = os.path.join(args.out, "gold_eval_results.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    total = len(rows)
    refusals = sum(1 for r in rows if r["refusal"])
    faith_rate = sum(1 for r in rows if r["faithfulness_ok"]) / total if total else 0.0
    # faithfulness among non-refusal
    nonref = [r for r in rows if not r["refusal"]]
    if nonref:
        faith_rate = sum(1 for r in nonref if r["faithfulness_ok"]) / len(nonref)
    match_rate = sum(1 for r in rows if r["matched_expected_entry"]) / total if total else 0.0
    summary_path = os.path.join(args.out, "gold_eval_summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"total: {total}\n")
        f.write(f"refusal_rate: {refusals/total if total else 0:.4f}\n")
        f.write(f"faithfulness_rate: {faith_rate:.4f}\n")
        f.write(f"expected_entry_match_rate: {match_rate:.4f}\n")
        f.write("illustrative, synthetic\n")
    with open(os.path.join(args.out, "README.txt"), "w", encoding="utf-8") as f:
        f.write("Reproduction: python -m advisory.eval.run_eval --gold advisory/eval/gold_set.yaml --out eval/outputs/phase6/advisory_eval/\n")
    print(f"Wrote {out_csv} and {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
PY