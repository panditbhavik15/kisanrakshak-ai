import os
import re
import yaml
import pytest

from advisory.kb_loader import KnowledgeBase
from advisory.retriever import BM25Retriever
from advisory.generator_template import TemplateGenerator, AdvisoryResponse
from advisory.refusal import RefusalPolicy
from advisory.multilingual import translate_label
from advisory.generator_llm_interface import LLMGeneratorInterface, LLMGeneratorStub
from advisory.audit import AdvisoryAuditLog


KB_DIR = "advisory/kb"


def _kb():
    kb = KnowledgeBase()
    kb.load(KB_DIR)
    return kb


def _retriever(kb):
    r = BM25Retriever()
    r.fit(kb.entries())
    return r


def test_kb_rejects_empty_citation(tmp_path):
    import yaml as y
    d = tmp_path / "kb" / "entries"
    d.mkdir(parents=True)
    bad = {
        "entry_id": "bad", "crop": "x", "disease_or_pest": "y",
        "summary": "s", "recommended_action": "a", "urgency_tier": "Monitor",
        "citation": "", "source_type": "extension_manual",
    }
    with open(d / "bad.yaml", "w") as f:
        y.safe_dump(bad, f)
    kb = KnowledgeBase()
    with pytest.raises(ValueError):
        kb.load(str(tmp_path / "kb"))


def test_kb_accepts_valid():
    kb = _kb()
    assert len(kb.entries()) >= 12


def test_bm25_ranks_relevant():
    kb = _kb()
    r = _retriever(kb)
    res = r.search("early blight tomato", top_k=3)
    assert res
    assert res[0]["entry_id"] == "kb_early_blight"


def test_bm25_tiebreak_alphabetical():
    # construct two identical-score docs
    entries = [
        {"entry_id": "b_entry", "summary": "foo bar", "citation": "c", "source_type": "extension_manual", "crop": "x", "disease_or_pest": "y", "recommended_action": "a", "urgency_tier": "Monitor"},
        {"entry_id": "a_entry", "summary": "foo bar", "citation": "c", "source_type": "extension_manual", "crop": "x", "disease_or_pest": "y", "recommended_action": "a", "urgency_tier": "Monitor"},
    ]
    r = BM25Retriever()
    r.fit(entries)
    res = r.search("foo", top_k=2)
    assert res[0]["entry_id"] == "a_entry"


def test_bm25_empty_query():
    kb = _kb()
    r = _retriever(kb)
    assert r.search("", top_k=3) == []


def test_bm25_no_match():
    kb = _kb()
    r = _retriever(kb)
    assert r.search("zzzzqqqq", top_k=3) == []


def test_template_response_fields():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U: 
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    assert isinstance(resp, AdvisoryResponse)
    assert resp.response_id and resp.language == "en" and resp.urgency_tier == "Scout"
    assert resp.text and isinstance(resp.citations, list)


def test_template_text_contains_summary():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    entry = kb.get(resp.citations[0])
    assert entry["summary"] in resp.text


def test_template_text_contains_action():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    entry = kb.get(resp.citations[0])
    assert entry["recommended_action"] in resp.text


def test_faithfulness():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    # every non-trivial sentence shares token with cited entry
    import re
    entry = kb.get(resp.citations[0])
    kb_tokens = set()
    for v in entry.values():
        if isinstance(v, str):
            kb_tokens.update(re.findall(r"[a-z0-9]+", v.lower()))
    for s in re.split(r"[.!?]", resp.text):
        toks = set(re.findall(r"[a-z0-9]+", s.lower()))
        if len(toks) >= 4:
            assert toks & kb_tokens


def test_no_numeric_accuracy():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    assert "%" not in resp.text
    assert "accuracy" not in resp.text.lower()


def test_refusal_low_score():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(100.0, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    assert resp.refusal is True
    assert resp.refusal_reason == "low_retrieval_score"


def test_refusal_tier_not_covered():
    kb = _kb()
    r = _retriever(kb)
    # query matches an entry with Monitor only; urgency tier Escalate not covered
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Escalate"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="aphid cotton"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="aphid cotton"
    resp = gen.generate(U(), None, Risk(), language="en")
    # aphid entry is Monitor, so Escalate not covered -> tier_not_covered or escalation_required
    assert resp.refusal is True


def test_refusal_escalation_required():
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    # results cover only Monitor
    results = [{"entry": {"urgency_tier": "Monitor"}, "score": 0.5, "entry_id": "x"}]
    class U:
        urgency_tier="Escalate"; escalated_from_uncertainty=True; assessment_id="a"; source="mock"
    refuse, reason = policy.should_refuse("q", results, U())
    assert refuse is True
    assert reason == "escalation_required"


def test_refusal_no_refusal_strong_match():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    assert resp.refusal is False


def test_multilingual_scaffolding_differs():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    en = gen.generate(U(), None, Risk(), language="en")
    hi = gen.generate(U(), None, Risk(), language="hi")
    assert en.text != hi.text


def test_multilingual_kb_content_not_translated():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    hi = gen.generate(U(), None, Risk(), language="hi")
    entry = kb.get(hi.kb_entry_ids_used[0])
    assert entry["summary"] in hi.text


def test_multilingual_mr_hi_valid():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    for lang in ("mr", "hi"):
        resp = gen.generate(U(), None, Risk(), language=lang)
        assert resp.language == lang
        assert resp.text


def test_audit_log():
    log = AdvisoryAuditLog()
    class R:
        response_id="r1"; language="en"; urgency_tier="Scout"; kb_entry_ids_used=["e1"]; citations=["e1"]; refusal=False; refusal_reason=None
    log.append(R(), "q", [{"entry_id": "e1", "score": 0.5}])
    assert log.write_jsonl("/tmp/audit_test.jsonl") == 1
    import json
    rec = json.loads(open("/tmp/audit_test.jsonl").read().strip())
    for key in ["response_id","timestamp","language","urgency_tier","kb_entry_ids_used","citations","refusal","refusal_reason","query","top_retriever_entry_id","top_retriever_score"]:
        assert key in rec
    assert "synthetic" in str(rec).lower() or "illustrative" in str(rec).lower()


def test_llm_interface_raises():
    stub = LLMGeneratorStub()
    with pytest.raises(NotImplementedError):
        stub.generate("p", [])


def test_llm_no_forbidden_imports():
    src = open("advisory/generator_llm_interface.py").read()
    for forbidden in ["openai", "anthropic", "langchain", "transformers"]:
        assert forbidden not in src.lower()


def test_determinism():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    r1 = gen.generate(U(), None, Risk(), language="en")
    r2 = gen.generate(U(), None, Risk(), language="en")
    assert r1.text == r2.text


def test_gold_eval_runs(tmp_path):
    import subprocess, sys
    out = tmp_path / "evalout"
    subprocess.run([sys.executable, "-m", "advisory.eval.run_eval", "--gold", "advisory/eval/gold_set.yaml", "--out", str(out)], check=True)
    assert (out / "gold_eval_results.csv").exists()
    assert (out / "gold_eval_summary.txt").exists()


def test_gold_faithfulness_rate():
    import subprocess, sys, tempfile, os
    out = tempfile.mkdtemp()
    subprocess.run([sys.executable, "-m", "advisory.eval.run_eval", "--gold", "advisory/eval/gold_set.yaml", "--out", out], check=True)
    text = open(os.path.join(out, "gold_eval_summary.txt")).read()
    for line in text.splitlines():
        if line.startswith("faithfulness_rate:"):
            val = float(line.split(":")[1])
            assert val >= 0.9


def test_gold_refusal_rate_range():
    import subprocess, sys, tempfile, os
    out = tempfile.mkdtemp()
    subprocess.run([sys.executable, "-m", "advisory.eval.run_eval", "--gold", "advisory/eval/gold_set.yaml", "--out", out], check=True)
    text = open(os.path.join(out, "gold_eval_summary.txt")).read()
    for line in text.splitlines():
        if line.startswith("refusal_rate:"):
            val = float(line.split(":")[1])
            assert 0.0 <= val <= 1.0


def test_integration_chain():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor","Scout","Treat-now","Escalate"])
    gen = TemplateGenerator(kb, r, refusal_policy=policy)
    class U:
        urgency_tier="Scout"; escalated_from_uncertainty=False; assessment_id="a"; source="mock"; query="early blight tomato"
    class Risk:
        assessment_id="a"; risk_score=0.5; confidence=0.5; escalation_flag=False; source="mock"; query="early blight tomato"
    resp = gen.generate(U(), None, Risk(), language="en")
    log = AdvisoryAuditLog()
    res = r.search("early blight tomato", top_k=3)
    log.append(resp, "early blight tomato", res)
    assert log.write_jsonl("/tmp/chain.jsonl") == 1


def test_bm25_score_monotonicity():
    kb = _kb()
    r = _retriever(kb)
    res = r.search("early blight", top_k=5)
    scores = [x["score"] for x in res]
    assert scores == sorted(scores, reverse=True)


def test_refusal_reasons_valid():
    kb = _kb()
    r = _retriever(kb)
    policy = RefusalPolicy(0.1, ["Monitor", "Scout", "Treat-now", "Escalate"])
    # no results
    refuse, reason = policy.should_refuse("q", [], None)
    assert refuse is True
    assert reason in {"no_kb_match", "low_retrieval_score", "tier_not_covered", "escalation_required"}
