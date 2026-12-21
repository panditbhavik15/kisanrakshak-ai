"""Tests for Phase 3 simulation scenarios and runner."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

PY = sys.executable


def run(scenario, out_dir, extra=None):
    cmd = [PY, "-m", "sim.p3_runner", "--scenario", scenario, "--out", out_dir]
    if extra:
        cmd += extra
    return subprocess.run(cmd, capture_output=True, text=True)


class TestSimP3(unittest.TestCase):
    def test_high_exits_0(self):
        d = tempfile.mkdtemp()
        r = run("high_uncertainty_stream", os.path.join(d, "high"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_budget_exits_0(self):
        d = tempfile.mkdtemp()
        r = run("budget_constrained", os.path.join(d, "bud"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_high_row_count(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "high")
        run("high_uncertainty_stream", out)
        import csv
        with open(os.path.join(out, "decisions.csv")) as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 20)

    def test_budget_row_count(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "bud")
        run("budget_constrained", out)
        import csv
        with open(os.path.join(out, "decisions.csv")) as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 30)

    def test_budget_has_exhausted(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "bud")
        run("budget_constrained", out)
        import csv
        with open(os.path.join(out, "decisions.csv")) as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(any(r["reason"] == "budget_exhausted" for r in rows))

    def test_high_has_low_and_ok(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "high")
        run("high_uncertainty_stream", out)
        import csv
        with open(os.path.join(out, "decisions.csv")) as f:
            rows = list(csv.DictReader(f))
        reasons = {r["reason"] for r in rows}
        self.assertIn("low_confidence", reasons)
        self.assertIn("ok", reasons)

    def test_granted_not_exceed(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "bud")
        run("budget_constrained", out, ["--max-reviews", "5"])
        import csv
        with open(os.path.join(out, "decisions.csv")) as f:
            rows = list(csv.DictReader(f))
        # count granted low_confidence
        granted = sum(1 for r in rows if r["reason"] == "low_confidence")
        self.assertLessEqual(granted, 5)

    def test_decisions_json_note(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "high")
        run("high_uncertainty_stream", out)
        with open(os.path.join(out, "decisions.json")) as f:
            data = json.load(f)
        self.assertEqual(data["NOTE"], "illustrative, synthetic")

    def test_audit_line_count(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "high")
        run("high_uncertainty_stream", out)
        import csv
        with open(os.path.join(out, "decisions.csv")) as f:
            n = sum(1 for _ in f) - 1
        with open(os.path.join(out, "audit.jsonl")) as f:
            m = sum(1 for _ in f)
        self.assertEqual(n, m)


if __name__ == "__main__":
    unittest.main()
PY
