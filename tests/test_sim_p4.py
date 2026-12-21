"""Tests for Phase 4 twin scenarios and runner."""

import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

PY = sys.executable


def run(scenario, out_dir):
    cmd = [PY, "-m", "sim.p4_runner", "--scenario", scenario, "--out", out_dir]
    return subprocess.run(cmd, capture_output=True, text=True)


class TestSimP4(unittest.TestCase):
    def test_onset_exits_0(self):
        d = tempfile.mkdtemp()
        r = run("twin_onset_extended", os.path.join(d, "onset"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_stable_exits_0(self):
        d = tempfile.mkdtemp()
        r = run("twin_stable", os.path.join(d, "stable"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_onset_row_count(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "onset")
        run("twin_onset_extended", out)
        with open(os.path.join(out, "twin_state.csv")) as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 20)

    def test_stable_row_count(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "stable")
        run("twin_stable", out)
        with open(os.path.join(out, "twin_state.csv")) as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 20)

    def test_onset_pressure_rises(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "onset")
        run("twin_onset_extended", out)
        with open(os.path.join(out, "twin_state.csv")) as f:
            rows = list(csv.DictReader(f))
        self.assertLess(float(rows[0]["pressure"]), float(rows[-1]["pressure"]))

    def test_stable_variance(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "stable")
        run("twin_stable", out)
        with open(os.path.join(out, "twin_state.csv")) as f:
            rows = list(csv.DictReader(f))
        ps = [float(r["pressure"]) for r in rows]
        self.assertLess(max(ps) - min(ps), 0.05)

    def test_explanations_note(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "onset")
        run("twin_onset_extended", out)
        with open(os.path.join(out, "explanations.json")) as f:
            data = json.load(f)
        self.assertEqual(data["NOTE"], "illustrative, synthetic")

    def test_explanations_count(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "onset")
        run("twin_onset_extended", out)
        with open(os.path.join(out, "explanations.json")) as f:
            data = json.load(f)
        self.assertEqual(len(data["explanations"]), 20)

    def test_top_factors_or_no_matching(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "stable")
        run("twin_stable", out)
        with open(os.path.join(out, "explanations.json")) as f:
            data = json.load(f)
        for e in data["explanations"]:
            tf = e["top_factors"]
            if not tf:
                self.fail("empty top_factors without no_matching_rules")
            if tf[0]["effect"] == "no_matching_rules":
                continue
            self.assertTrue(len(tf) > 0)


if __name__ == "__main__":
    unittest.main()
