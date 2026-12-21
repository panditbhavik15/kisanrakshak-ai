"""Pure-Python BM25 retriever."""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", str(text).lower())


class BM25Retriever:
    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._docs: List[List[str]] = []
        self._entries: List[Dict[str, Any]] = []
        self._idf: Dict[str, float] = {}
        self._avgdl: float = 0.0

    def fit(self, entries: List[Dict[str, Any]]) -> None:
        self._entries = list(entries)
        self._docs = []
        for e in self._entries:
            blob = " ".join(str(v) for v in e.values() if not isinstance(v, (list, dict)))
            self._docs.append(_tokenize(blob))
        n = len(self._docs)
        if n == 0:
            self._avgdl = 0.0
            self._idf = {}
            return
        self._avgdl = sum(len(d) for d in self._docs) / n
        df: Dict[str, int] = {}
        for d in self._docs:
            for t in set(d):
                df[t] = df.get(t, 0) + 1
        self._idf = {}
        for t, f in df.items():
            self._idf[t] = math.log((n - f + 0.5) / (f + 0.5) + 1.0)

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        q_tokens = _tokenize(query)
        if not self._entries:
            return []
        scores = []
        for idx, doc in enumerate(self._docs):
            dl = len(doc)
            tf_map: Dict[str, int] = {}
            for t in doc:
                tf_map[t] = tf_map.get(t, 0) + 1
            score = 0.0
            for qt in q_tokens:
                if qt not in self._idf:
                    continue
                tf = tf_map.get(qt, 0)
                if tf == 0:
                    continue
                denom = tf + self.k1 * (1 - self.b + self.b * dl / (self._avgdl or 1.0))
                score += self._idf[qt] * (tf * (self.k1 + 1)) / denom
            scores.append((score, self._entries[idx].get("entry_id", ""), idx))
        # sort: score desc, then entry_id asc
        scores.sort(key=lambda x: (-x[0], x[1]))
        results = []
        for score, eid, idx in scores[:top_k]:
            results.append({"entry_id": eid, "score": float(score), "entry": self._entries[idx]})
        # filter zero-score? keep but tests expect empty for no match; if all zero, return [] when query tokens none? 
        if not q_tokens:
            return []
        # If top score <=0, return [] to indicate no match
        if results and results[0]["score"] <= 0:
            return []
        return results
