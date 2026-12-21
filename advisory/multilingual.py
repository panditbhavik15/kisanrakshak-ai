"""Multilingual template scaffolding (KB content stays English)."""

from __future__ import annotations

LABELS = {
    "en": {
        "advisory": "Advisory",
        "recommended_action": "Recommended action",
        "source": "Source",
        "refusal": "Unable to provide a grounded advisory.",
        "illustrative": "illustrative, synthetic",
    },
    "hi": {
        "advisory": "S Salah (S Salah)",
        "recommended_action": "Sifarishta kadam",
        "source": "Srot",
        "refusal": "Anurodhit suchna nahi di ja sakti.",
        "illustrative": "adarsh, kalpanik",
    },
    "mr": {
        "advisory": "Salah",
        "recommended_action": "Sujhit kriya",
        "source": "Srot",
        "refusal": "Anurodhit mahiti deu shakat nahi.",
        "illustrative": "adarsh, kalpanik",
    },
}


def translate_label(key: str, language: str) -> str:
    lang = language if language in LABELS else "en"
    return LABELS.get(lang, LABELS["en"]).get(key, key)
