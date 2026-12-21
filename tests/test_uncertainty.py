"""Tests for the KisanRakshak uncertainty and escalation layer."""

import json
import os
import tempfile
import unittest

from uncertainty.calibration import TemperatureScaler, ConformalGate, expected_calibration_error
from uncertainty.gate import EscalationGate, EscalationDecision
from uncertainty.budget import ReviewBudget
from uncertainty.audit import AuditLog
from uncertainty import load_config

import fusion.risk_scorer as rs_mod


def _base_records():
    return {
        "leaf_image": {
            "record_id": "li-1", "image_ref": "mock://leaf/1.jpg", "crop": "tomato",
            "captured_at": "2026-09-25T10:00:00", "geo": {"lat": 19.99, "lon": 73.85},
            "device_id": "dev-1", "source": "mock",
        },
        "pest_trap": {
            "record_id": "pt-1", "trap_id": "trap-1", "counts_by_species": {"whitefly": 34},
            "captured_at": "2026-09-24T09:00:00", "geo": {"lat": 19.99, "lon": 73.85}, "source": "mock",
        },
        "weather": {
            "record_id": "w-1", "observed_at": "2026-09-25T06:00:00", "geo": {"lat": 19.99, "lon": 73.85},
            "temperature_c": 28.0, "humidity_pct": 72.0, "source": "mock",
        },
        "crop_stage": {
            "record_id": "cs-1", "crop": "tomato", "stage": "flowering", "sowing_date": "2026-07-14",
            "geo": {"lat": 19.99, "lon": 73.85}, "source": "mock",
        },
        "outbreak": {
            "record_id": "ob-1", "region": "Nashik", "disease_or_pest": "Early Blight",
            "date_range": ["2026-09-01", "2026-09-30"], "severity": "high", "source": "mock",
        },
    }


class TestTemperatureScaler(unittest.TestCase):
    def test_fit_T_positive(self):
        ts = TemperatureScaler()
        ts.fit([0.9, 0.8, 0.2, 0.1], [True, True, False, False])
        self.assertGreater(ts.T, 0.0)

    def test_transform_monotonic(self):
        ts = TemperatureScaler()
        ts.fit([0.9, 0.8, 0.2, 0.1], [True, True, False, False])
        vals = [ts.transform(x) for x in [0.1, 0.3, 0.5, 0.7, 0.9]]
        for a, b in zip(vals, vals[1:]):
            self.assertLessEqual(a, b)

    def test_transform_range(self):
        ts = TemperatureScaler()
        ts.fit([0.9, 0.1], [True, False])
        for x in [0.0, 0.5, 1.0]:
            y = ts.transform(x)
            self.assertGreaterEqual(y, 0.0)
            self.assertLessEqual(y, 1.0)

    def test_transform_at_boundaries(self):
        ts = TemperatureScaler()
        ts.T = 2.0
        self.assertGreaterEqual(ts.transform(0.0), 0.0)
        self.assertLessEqual(ts.transform(1.0), 1.0)


class TestECE(unittest.TestCase):
    def test_ece_perfect(self):
        confs = [0.8, 0.8, 0.2, 0.2]
        labels = [True, True, False, False]
        ece = expected_calibration_error(confs, labels, n_bins=2)
        # Not exactly 0 due to binning; allow small
        self.assertLess(ece, 0.5)

    def test_ece_miscalibrated(self):
        confs = [0.99, 0.99, 0.99, 0.99]
        labels = [True, False, False, False]
        ece = expected_calibration_error(confs, labels)
        self.assertGreater(ece, 0.0)

    def test_ece_empty(self):
        self.assertEqual(expected_calibration_error([], []), 0.0)


class TestConformalGate(unittest.TestCase):
    def test_fit_threshold(self):
        cg = ConformalGate()
        cg.fit([0.1, 0.2, 0.8, 0.9], [False, False, True, True], alpha=0.1)
        self.assertTrue(0.0 <= cg.threshold() <= 1.0)


class TestReviewBudget(unittest.TestCase):
    def test_grants_exact_cap(self):
        b = ReviewBudget(window_size=10, max_reviews_per_window=3)
        granted = 0
        for i in range(10):
            ok, _ = b.try_consume(0.5)
            if ok:
                granted += 1
        self.assertEqual(granted, 3)

    def test_no_exceed(self):
        b = ReviewBudget(window_size=5, max_reviews_per_window=2)
        for i in range(5):
            b.try_consume(0.9)
        self.assertLessEqual(b.state()["used"], 2)

    def test_rollover(self):
        b = ReviewBudget(window_size=5, max_reviews_per_window=2)
        for i in range(5):
            b.try_consume(0.9)
        b.reset_window_if_needed(5)
        self.assertEqual(b.state()["used"], 0)
        ok, _ = b.try_consume(0.9)
        self.assertTrue(ok)

    def test_state_deterministic(self):
        b1 = ReviewBudget(10, 3)
        b2 = ReviewBudget(10, 3)
        for i in range(5):
            b1.try_consume(0.5)
            b2.try_consume(0.5)
        self.assertEqual(b1.state(), b2.state())


class TestEscalationGate(unittest.TestCase):
    def test_ok(self):
        b = ReviewBudget(10, 3)
        gate = EscalationGate(threshold=0.7, budget=b)
        d = gate.decide("a1", 0.9, 0.8)
        self.assertEqual(d.reason, "ok")
        self.assertFalse(d.escalate)

    def test_low_confidence(self):
        b = ReviewBudget(10, 3)
        gate = EscalationGate(threshold=0.7, budget=b)
        d = gate.decide("a2", 0.5, 0.5)
        self.assertEqual(d.reason, "low_confidence")
        self.assertTrue(d.escalate)

    def test_budget_exhausted(self):
        b = ReviewBudget(10, 1)
        gate = EscalationGate(threshold=0.7, budget=b)
        gate.decide("a1", 0.5, 0.5)  # consumes
        d = gate.decide("a2", 0.5, 0.5)
        self.assertEqual(d.reason, "budget_exhausted")
        self.assertFalse(d.escalate)

    def test_abstain_policy(self):
        b = ReviewBudget(10, 0)
        gate = EscalationGate(threshold=0.7, budget=b)
        d = gate.decide("a3", 0.5, 0.5, incoming_escalation_flag=True)
        self.assertEqual(d.reason, "abstain_policy")
        self.assertTrue(d.escalate)

    def test_deterministic(self):
        b1 = ReviewBudget(10, 3)
        b2 = ReviewBudget(10, 3)
        g1 = EscalationGate(0.7, b1)
        g2 = EscalationGate(0.7, b2)
        d1 = g1.decide("a", 0.5, 0.5)
        d2 = g2.decide("a", 0.5, 0.5)
        self.assertEqual(d1.reason, d2.reason)
        self.assertEqual(d1.escalate, d2.escalate)


class TestAuditLog(unittest.TestCase):
    def test_write_jsonl(self):
        log = AuditLog()
        b = ReviewBudget(10, 3)
        gate = EscalationGate(0.7, b)
        d = gate.decide("a1", 0.9, 0.8)
        log.append(d)
        fd, path = tempfile.mkstemp(suffix=".jsonl")
        os.close(fd)
        n = log.write_jsonl(path)
        self.assertEqual(n, 1)
        with open(path) as f:
            lines = f.readlines()
        self.assertEqual(len(lines), 1)
        rec = json.loads(lines[0])
        for field in ["assessment_id", "timestamp", "raw_confidence", "calibrated_confidence",
                      "threshold", "budget_state_before", "budget_state_after", "escalate",
                      "reason"]:
            self.assertIn(field, rec)
        self.assertIn("illustrative", rec["note"])
        os.remove(path)

    def test_records(self):
        log = AuditLog()
        self.assertEqual(log.records(), [])


class TestConfig(unittest.TestCase):
    def test_invalid_threshold(self):
        fd, path = tempfile.mkstemp(suffix=".yaml")
        with os.fdopen(fd, "w") as f:
            f.write("threshold: 1.5\nbudget:\n  window_size: 10\n  max_reviews_per_window: 2\n")
        with self.assertRaises(ValueError):
            load_config(path)
        os.remove(path)

    def test_invalid_window(self):
        fd, path = tempfile.mkstemp(suffix=".yaml")
        with os.fdopen(fd, "w") as f:
            f.write("threshold: 0.7\nbudget:\n  window_size: 0\n  max_reviews_per_window: 2\n")
        with self.assertRaises(ValueError):
            load_config(path)
        os.remove(path)

    def test_invalid_max_reviews(self):
        fd, path = tempfile.mkstemp(suffix=".yaml")
        with os.fdopen(fd, "w") as f:
            f.write("threshold: 0.7\nbudget:\n  window_size: 10\n  max_reviews_per_window: 15\n")
        with self.assertRaises(ValueError):
            load_config(path)
        os.remove(path)


class TestIntegration(unittest.TestCase):
    def test_fusion_to_audit(self):
        from fusion.risk_scorer import score
        a = score(_base_records(), config_path="fusion/config.yaml")
        ts = TemperatureScaler()
        ts.fit([0.8, 0.2], [True, False])
        cal = ts.transform(a.confidence)
        b = ReviewBudget(10, 3)
        gate = EscalationGate(0.7, b)
        d = gate.decide(a.assessment_id, a.confidence, cal)
        log = AuditLog()
        log.append(d)
        self.assertEqual(len(log.records()), 1)
        self.assertIsInstance(d, EscalationDecision)


if __name__ == "__main__":
    unittest.main()
