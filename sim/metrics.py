"""Metric helpers for the simulation harness."""


def min_mean_max(series):
    if not series:
        return {"min": 0.0, "mean": 0.0, "max": 0.0}
    return {
        "min": min(series),
        "mean": sum(series) / len(series),
        "max": max(series),
    }


def escalation_rate(rows):
    if not rows:
        return 0.0
    escalated = sum(1 for r in rows if r.get("escalation_flag"))
    return escalated / len(rows)


def missing_modality_counts(rows):
    counts = {}
    for r in rows:
        for m in r.get("inputs_missing", []):
            counts[m] = counts.get(m, 0) + 1
    return counts
