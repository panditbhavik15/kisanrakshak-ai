import csv
import json
import os
import subprocess
import sys

import pytest

PY = sys.executable
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run(scenario, out):
    fullout = os.path.join(ROOT, out)
    # clean
    import shutil
    if os.path.exists(fullout):
        shutil.rmtree(fullout)
    cmd = [PY, "-m", "sim.p5_runner", "--scenario", scenario, "--out", out]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r, fullout


def test_a_typical_exits_zero_and_12_rows():
    r, out = _run("p5_full_pipeline_typical", "eval/outputs/phase5/_tmp_typical")
    assert r.returncode == 0, r.stderr
    with open(os.path.join(out, "decisions_phase5.csv")) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 12


def test_b_escalation_exits_zero_and_15_rows():
    r, out = _run("p5_full_pipeline_escalation_heavy", "eval/outputs/phase5/_tmp_esc")
    assert r.returncode == 0, r.stderr
    with open(os.path.join(out, "decisions_phase5.csv")) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 15


def test_c_all_four_tiers_across_scenarios():
    # run both
    r1, o1 = _run("p5_full_pipeline_typical", "eval/outputs/phase5/_tmp_t")
    r2, o2 = _run("p5_full_pipeline_escalation_heavy", "eval/outputs/phase5/_tmp_e")
    tiers = set()
    for o in (o1, o2):
        with open(os.path.join(o, "decisions_phase5.csv")) as f:
            for row in csv.DictReader(f):
                tiers.add(row["urgency_tier"])
    assert tiers == {"Monitor", "Scout", "Treat-now", "Escalate"}


def test_d_escalation_heavy_3_escalated():
    r, out = _run("p5_full_pipeline_escalation_heavy", "eval/outputs/phase5/_tmp_esc2")
    with open(os.path.join(out, "decisions_phase5.json")) as f:
        data = json.load(f)
    cnt = sum(1 for row in data["rows"] if row.get("escalated_from_uncertainty"))
    assert cnt >= 3


def test_e_escalation_heavy_has_escalate_tier():
    r, out = _run("p5_full_pipeline_escalation_heavy", "eval/outputs/phase5/_tmp_esc3")
    with open(os.path.join(out, "decisions_phase5.csv")) as f:
        tiers = {row["urgency_tier"] for row in csv.DictReader(f)}
    assert "Escalate" in tiers


def test_f_risk_scores_in_range():
    r, out = _run("p5_full_pipeline_typical", "eval/outputs/phase5/_tmp_t2")
    with open(os.path.join(out, "decisions_phase5.csv")) as f:
        for row in csv.DictReader(f):
            v = float(row["risk_score"])
            assert 0.0 <= v <= 1.0


def test_g_net_benefit_finite():
    import math
    r, out = _run("p5_full_pipeline_typical", "eval/outputs/phase5/_tmp_t3")
    with open(os.path.join(out, "decisions_phase5.csv")) as f:
        for row in csv.DictReader(f):
            v = float(row["net_benefit"])
            assert math.isfinite(v)


def test_h_json_note():
    r, out = _run("p5_full_pipeline_typical", "eval/outputs/phase5/_tmp_t4")
    with open(os.path.join(out, "decisions_phase5.json")) as f:
        data = json.load(f)
    assert data.get("NOTE") == "illustrative, synthetic"


def test_i_audit_line_count():
    r, out = _run("p5_full_pipeline_typical", "eval/outputs/phase5/_tmp_t5")
    with open(os.path.join(out, "decisions_phase5.csv")) as f:
        nrows = sum(1 for _ in f) - 1
    with open(os.path.join(out, "audit_phase5.jsonl")) as f:
        alines = sum(1 for _ in f)
    assert alines == nrows


def test_j_tier_values_valid():
    r, out = _run("p5_full_pipeline_escalation_heavy", "eval/outputs/phase5/_tmp_e2")
    valid = {"Monitor", "Scout", "Treat-now", "Escalate"}
    with open(os.path.join(out, "decisions_phase5.csv")) as f:
        for row in csv.DictReader(f):
            assert row["urgency_tier"] in valid