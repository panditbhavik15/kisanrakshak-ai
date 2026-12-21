"""Tests for Phase 4 sim runner."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

PY = sys.executable


def run(scenario, out):
    return subprocess.run(
        [PY, "-m", "sim.p4_runner", "--scenario", scenario, "--out", out],
        capture_output=True, text=True, cwd=os.getcwd(),
    )


class TestSimP4(unittest.TestCase):
    def test_blight_exits(self):
        out = "eval/outputs/phase4/_t_blight"
        r = run("blight_onset_twin", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        import csv
        with open(os.path.join(out, "explanations.csv")) as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows) - 1, 12)

    def test_ambiguous_exits(self):
        out = "eval/outputs/phase4/_t_ambig"
        r = run("ambiguous_explanation", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        import csv
        with open(os.path.join(out, "explanations.csv")) as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows) - 1, 10)

    def test_blight_has_fired(self):
        out = "eval/outputs/phase4/_t_blight"
        import csv
        with open(os.path.join(out, "explanations.csv")) as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(any(r["rule_ids_fired"].strip() for r in rows))

    def test_ambiguous_no_match_or_partial(self):
        out = "eval/outputs/phase4/_t_ambig"
        import csv
        with open(os.path.join(out, "explanations.csv")) as f:
            rows = list(csv.DictReader(f))
        narratives = " ".join(r["narrative_excerpt"] for r in rows).lower()
        has_no_match = "no causal rule matched" in narratives
        has_empty = any(not r["rule_ids_fired"].strip() for r in rows)
        self.assertTrue(has_no_match or has_empty)

    def test_json_note(self):
        out = "eval/outputs/phase4/_t_blight"
        with open(os.path.join(out, "explanations.json")) as f:
            d = json.load(f)
        self.assertEqual(d["NOTE"], "illustrative, synthetic")

    def test_snapshots_count(self):
        out = "eval/outputs/phase4/_t_blight"
        with open(os.path.join(out, "state_snapshots.json")) as f:
            d = json.load(f)
        self.assertEqual(len(d["snapshots"]), 12)

    def test_narratives_nonempty(self):
        out = "eval/outputs/phase4/_t_blight"
        import csv
        with open(os.path.join(out, "explanations.csv")) as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            self.assertTrue(r["narrative_excerpt"].strip())

    def test_no_accuracy_precision(self):
        for scen, n in [("blight_onset_twin", 12), ("ambiguous_explanation", 10)]:
            out = "eval/outputs/phase4/_t_" + ("blight" if "blight" in scen else "ambig")
            import csv
            with open(os.path.join(out, "explanations.csv")) as f:
                rows = list(csv.DictReader(f))
            for r in rows:
                low = r["narrative_excerpt"].lower()
                self.assertNotIn("accuracy", low)
                self.assertNotIn("precision", low)


if __name__ == "__main__":
    unittest.main()
