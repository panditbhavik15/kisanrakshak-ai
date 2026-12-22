import os, subprocess, sys, json
import pytest

PY = sys.executable

def run(scenario, out):
    subprocess.run([PY, "-m", "sim.p7_runner", "--scenario", scenario, "--out", out], check=True)

def test_p7_typical():
    out = "eval/outputs/phase7/_tmp_typical"
    run("p7_typical", out)
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, "rounds.csv"))))
    assert len(rows) == 10

def test_p7_failure_heavy():
    out = "eval/outputs/phase7/_tmp_failure"
    run("p7_failure_heavy", out)
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, "rounds.csv"))))
    assert len(rows) == 12

def test_typical_no_drop_some():
    out = "eval/outputs/phase7/_tmp_typical"
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, "rounds.csv"))))
    assert any(int(r["clients_skipped"]) == 0 for r in rows)

def test_failure_heavy_some_drop():
    out = "eval/outputs/phase7/_tmp_failure"
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, "rounds.csv"))))
    assert any(int(r["clients_skipped"]) > 0 for r in rows)

def test_rounds_json_note():
    out = "eval/outputs/phase7/_tmp_typical"
    d = json.load(open(os.path.join(out, "rounds.json")))
    assert "illustrative, synthetic" in str(d)

def test_audit_line_count():
    for out, n in [("eval/outputs/phase7/_tmp_typical", 10), ("eval/outputs/phase7/_tmp_failure", 12)]:
        import csv
        rows = list(csv.DictReader(open(os.path.join(out, "rounds.csv"))))
        lines = open(os.path.join(out, "aggregation_audit.jsonl")).read().strip().splitlines()
        assert len(lines) == len(rows)

def test_urgency_ints():
    out = "eval/outputs/phase7/_tmp_typical"
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, "rounds.csv"))))
    for r in rows:
        for k in ["urgency_Monitor", "urgency_Scout", "urgency_Treat-now", "urgency_Escalate"]:
            assert int(r[k]) >= 0

def test_wall_clock():
    out = "eval/outputs/phase7/_tmp_typical"
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, "rounds.csv"))))
    for r in rows:
        assert float(r["wall_clock_seconds"]) > 0

def test_partition_report():
    out = "eval/outputs/phase7/_tmp_typical"
    d = json.load(open(os.path.join(out, "partition_report.json")))
    total = sum(v["total"] for v in d.values())
    # scenario timestep count 12
    assert total == 12

def test_determinism():
    out1 = "eval/outputs/phase7/_tmp_det1"
    out2 = "eval/outputs/phase7/_tmp_det2"
    run("p7_typical", out1)
    run("p7_typical", out2)
    import csv
    r1 = list(csv.DictReader(open(os.path.join(out1, "rounds.csv"))))
    r2 = list(csv.DictReader(open(os.path.join(out2, "rounds.csv"))))
    # compare aggregated counts
    for a, b in zip(r1, r2):
        assert a["aggregated_total_decisions"] == b["aggregated_total_decisions"]
PY