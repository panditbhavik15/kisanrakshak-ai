"""Template-based grounded advisory generator."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional
import uuid

from .kb_loader import KnowledgeBase
from .retriever import BM25Retriever
from .refusal import RefusalPolicy
from .multilingual import translate_label


@dataclass
class AdvisoryResponse:
    response_id: str
    language: str
    urgency_tier: str
    text: str
    citations: List[str] = field(default_factory=list)
    kb_entry_ids_used: List[str] = field(default_factory=list)
    refusal: bool = False
    refusal_reason: Optional[str] = None
    source: str = "mock"


class TemplateGenerator:
    def __init__(self, kb: KnowledgeBase, retriever: BM25Retriever,
                 refusal_policy: Optional[RefusalPolicy] = None,
                 min_retrieval_score: float = 0.1, top_k: int = 3) -> None:
        self.kb = kb
        self.retriever = retriever
        self.top_k = top_k
        if refusal_policy is None:
            refusal_policy = RefusalPolicy(min_retrieval_score, ["Monitor", "Scout", "Treat-now", "Escalate"])
        self.refusal_policy = refusal_policy

    def _field(self, obj: Any, name: str, default=None):
        if obj is None:
            return default
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)

    def _build_query(self, urgency_decision: Any, explanation: Any, risk_assessment: Any) -> str:
        parts = []
        for obj in (urgency_decision, risk_assessment):
            for key in ("query", "disease_or_pest", "disease", "crop"):
                v = self._field(obj, key)
                if v:
                    parts.append(str(v))
        if explanation is not None:
            top = self._field(explanation, "top_factors", [])
            if isinstance(top, list):
                for f in top:
                    if isinstance(f, dict):
                        parts.append(str(f.get("effect", "")))
                        parts.append(str(f.get("condition", "")))
        if not parts:
            parts.append("crop disease")
        return " ".join(parts)

    def generate(self, urgency_decision: Any, explanation: Any = None,
                 risk_assessment: Any = None, language: str = "en") -> AdvisoryResponse:
        lang = language if language in ("en", "hi", "mr") else "en"
        tier = self._field(urgency_decision, "urgency_tier", "Monitor")
        query = self._build_query(urgency_decision, explanation, risk_assessment)
        results = self.retriever.search(query, top_k=self.top_k)
        refuse, reason = self.refusal_policy.should_refuse(query, results, urgency_decision)
        rid = str(uuid.uuid4())
        if refuse:
            text = translate_label("refusal", lang)
            return AdvisoryResponse(
                response_id=rid, language=lang, urgency_tier=tier, text=text,
                citations=[], kb_entry_ids_used=[], refusal=True,
                refusal_reason=reason, source="mock",
            )
        top = results[0]
        entry = top["entry"]
        eid = entry.get("entry_id")
        summary = entry.get("summary", "")
        action = entry.get("recommended_action", "")
        citation = entry.get("citation", "")
        label_adv = translate_label("advisory", lang)
        label_action = translate_label("recommended_action", lang)
        label_source = translate_label("source", lang)
        text = (f"{label_adv}: {summary} {label_action}: {action} "
                f"{label_source}: {citation}")
        citations = [eid]
        for r in results[1:]:
            e = r.get("entry", {})
            if e.get("urgency_tier") == tier:
                citations.append(e.get("entry_id"))
        citations = list(dict.fromkeys(citations))
        return AdvisoryResponse(
            response_id=rid, language=lang, urgency_tier=tier, text=text,
            citations=citations, kb_entry_ids_used=citations, refusal=False,
            refusal_reason=None, source="mock",
        )
