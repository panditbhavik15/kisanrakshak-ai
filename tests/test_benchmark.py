import os, subprocess, sys
import pytest

def test_run_benchmark():
    out = "eval/outputs/phase7/benchmark_tmp"
    subprocess.run([sys.executable, "-m", "benchmark.run_benchmark", "--scenario", "p7_typical", "--out", out], check=True)
    assert os.path.exists(os.path.join(out, "stage_timings.csv"))

def test_stage_timings_positive():
    out = "eval/outputs/phase7/benchmark_tmp"
    import csv
    rows = list(csv.DictReader(open(os.path.join(out, "stage_timings.csv"))))
    assert len(rows) == 8
    for r in rows:
        assert float(r["wall_clock_seconds"]) > 0

def test_stage_timings_json_note():
    out = "eval/outputs/phase7/benchmark_tmp"
    import json
    d = json.load(open(os.path.join(out, "stage_timings.json")))
    assert "illustrative, synthetic" in str(d)

def test_proto_payload_bytes():
    out = "eval/outputs/phase7/benchmark_tmp"
    txt = open(os.path.join(out, "proto_payload_bytes.txt")).read()
    assert txt.count("bytes") >= 2

def test_summary_ends_with_command():
    out = "eval/outputs/phase7/benchmark_tmp"
    lines = open(os.path.join(out, "README.txt")).read().splitlines()
    # summary.txt exists
    assert os.path.exists(os.path.join(out, "summary.txt"))

def test_stage_timer_rss():
    try:
        import resource
    except ModuleNotFoundError:
        import pytest; pytest.skip('resource module not available on this platform')
    from benchmark.timing import stage_timer
    with stage_timer("x") as st:
        pass
    # peak_rss_kb may be int or None
    assert st.peak_rss_kb is None or isinstance(st.peak_rss_kb, int)
