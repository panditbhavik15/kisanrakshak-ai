"""Tests for the KisanRakshak fusion layer."""

import os
import tempfile
import unittest
from unittest.mock import patch

from fusion.availability import MissingModalityPolicy, ALL_MODALITIES
from fusion.late_fusion import WeightedLateFusion
from fusion.risk_scorer import score
from fusion import risk_scorer as risk_scorer_mod


def _base_records():
    return {
        "leaf_image": {
            "record_id": "li-1",
            "image_ref": "mock://leaf/1.jpg",
            "crop": "tomato",
            "captured_at": "2026-09-25T10:00:00",
            "geo": {"lat": 19.99, "lon": 73.85},
            "device_id": "dev-1",
            "source": "mock",
        },
        "pest_trap": {
            "record_id": "pt-1",
            "trap_id": "trap-1",
            "counts_by_species": {"whitefly": 34},
            "captured_at": "2026-09-24T09:00:00",
            "geo": {"lat": 19.99, "lon": 73.85},
            "source": "mock",
        },
        "weather": {
            "record_id": "w-1",
            "observed_at": "2026-09-25T06:00:00",
            "geo": {"lat": 19.99, "lon": 73.85},
            "temperature_c": 28.0,
            "humidity_pct": 72.0,
            "source": "mock",
        },
        "crop_stage": {
            "record_id": "cs-1",
            "crop": "tomato",
            "stage": "flowering",
            "sowing_date": "2026-07-14",
            "geo": {"lat": 19.99, "lon": 73.85},
            "source": "mock",
        },
        "outbreak": {
            "record_id": "ob-1",
            "region": "Nashik",
            "disease_or_pest": "Early Blight",
            "date_range": ["2026-09-01", "2026-09-30"],
            "severity": "high",
            "source": "mock",
        },
    }


def _write_config(content):
    fd, path = tempfile.mkstemp(suffix=".yaml")
    with os.fdopen(fd, "w") as f:
        f.write(content)
    return path


class TestAvailability(unittest.TestCase):
    def test_degrade_missing(self):
        records = _base_records()
        del records["weather"]
        policy = MissingModalityPolicy("degrade")
        usable, used, missing = policy.handle(records)
        self.assertNotIn("weather", usable)
        self.assertEqual(missing, ["weather"])
        self.assertEqual(used, sorted(used))

    def test_abstain_handle(self):
        records = _base_records()
        del records["weather"]
        policy = MissingModalityPolicy("abstain")
        usable, used, missing = policy.handle(records)
        self.assertEqual(missing, ["weather"])

    def test_reject_raises(self):
        records = _base_records()
        del records["weather"]
        policy = MissingModalityPolicy("reject")
        with self.assertRaises(ValueError):
            policy.handle(records)

    def test_ordering_alphabetical(self):
        records = _base_records()
        del records["weather"]
        del records["leaf_image"]
        policy = MissingModalityPolicy("degrade")
        usable, used, missing = policy.handle(records)
        self.assertEqual(used, sorted(used))
        self.assertEqual(missing, sorted(missing))
        self.assertEqual(missing, ["leaf_image", "weather"])

    def test_unknown_policy_raises(self):
        with self.assertRaises(ValueError):
            MissingModalityPolicy("nope")


class TestLateFusion(unittest.TestCase):
    def test_all_present_score_range(self):
        fusion = WeightedLateFusion(config_path="fusion/config.yaml")
        res = fusion.fuse(_base_records())
        self.assertIn("risk_score", res)
        self.assertGreaterEqual(res["risk_score"], 0.0)
        self.assertLessEqual(res["risk_score"], 1.0)
        self.assertGreaterEqual(res["confidence"], 0.0)
        self.assertLessEqual(res["confidence"], 1.0)

    def test_renormalize(self):
        fusion = WeightedLateFusion(config_path="fusion/config.yaml")
        full = fusion.fuse(_base_records())
        recs = _base_records()
        del recs["weather"]
        partial = fusion.fuse(recs)
        # weights renormalized: present weights sum to 1
        self.assertGreaterEqual(partial["risk_score"], 0.0)
        self.assertLessEqual(partial["risk_score"], 1.0)

    def test_invalid_weights_raises(self):
        path = _write_config("weights:\n  leaf_image: -1.0\n  pest_trap: 0.5\nmissing_modality_policy: degrade\n")
        with self.assertRaises(ValueError):
            WeightedLateFusion(config_path=path)
        os.remove(path)

    def test_invalid_weights_sum_zero(self):
        path = _write_config("weights:\n  leaf_image: 0.0\n  pest_trap: 0.0\nmissing_modality_policy: degrade\n")
        with self.assertRaises(ValueError):
            WeightedLateFusion(config_path=path)
        os.remove(path)

    def test_empty_records_raises(self):
        fusion = WeightedLateFusion(config_path="fusion/config.yaml")
        with self.assertRaises(ValueError):
            fusion.fuse({})

    def test_per_modality_scores(self):
        fusion = WeightedLateFusion(config_path="fusion/config.yaml")
        res = fusion.fuse(_base_records())
        self.assertIn("per_modality_scores", res)
        self.assertEqual(set(res["per_modality_scores"].keys()), set(_base_records().keys()))


class TestRiskScorer(unittest.TestCase):
    def test_all_present_valid(self):
        a = score(_base_records(), config_path="fusion/config.yaml")
        self.assertGreaterEqual(a.risk_score, 0.0)
        self.assertLessEqual(a.risk_score, 1.0)
        self.assertFalse(a.escalation_flag)
        self.assertEqual(a.source, "mock")

    def test_missing_degrade(self):
        recs = _base_records()
        del recs["weather"]
        a = score(recs, config_path="fusion/config.yaml")
        self.assertIn("weather", a.inputs_missing)
        self.assertGreaterEqual(a.risk_score, 0.0)
        self.assertLessEqual(a.risk_score, 1.0)

    def test_missing_abstain(self):
        cfg = "weights:\n  leaf_image: 0.3\n  pest_trap: 0.2\n  weather: 0.25\n  crop_stage: 0.15\n  outbreak: 0.10\nmissing_modality_policy: abstain\n"
        path = _write_config(cfg)
        recs = _base_records()
        del recs["weather"]
        a = score(recs, config_path=path)
        self.assertTrue(a.escalation_flag)
        os.remove(path)

    def test_missing_reject(self):
        cfg = "weights:\n  leaf_image: 0.3\n  pest_trap: 0.2\n  weather: 0.25\n  crop_stage: 0.15\n  outbreak: 0.10\nmissing_modality_policy: reject\n"
        path = _write_config(cfg)
        recs = _base_records()
        del recs["weather"]
        with self.assertRaises(ValueError):
            score(recs, config_path=path)
        os.remove(path)

    def test_source_mock(self):
        a = score(_base_records(), config_path="fusion/config.yaml")
        self.assertEqual(a.source, "mock")

    def test_deterministic(self):
        a1 = score(_base_records(), config_path="fusion/config.yaml")
        a2 = score(_base_records(), config_path="fusion/config.yaml")
        self.assertEqual(a1.risk_score, a2.risk_score)
        self.assertEqual(a1.confidence, a2.confidence)

    def test_inputs_alphabetical(self):
        recs = _base_records()
        del recs["weather"]
        a = score(recs, config_path="fusion/config.yaml")
        self.assertEqual(a.inputs_used, sorted(a.inputs_used))
        self.assertEqual(a.inputs_missing, sorted(a.inputs_missing))

    def test_schema_validation_respected(self):
        with patch.object(risk_scorer_mod, "validate_record") as mock_validate:
            from utils.schema_validator import ValidationResult
            mock_validate.return_value = ValidationResult(ok=False, errors=["forced"], schema_version="1.0.0")
            with self.assertRaises(ValueError):
                score(_base_records(), config_path="fusion/config.yaml")


class TestModalityPolicyAbstainAllPresent(unittest.TestCase):
    def test_abstain_all_present_no_escalation(self):
        cfg = "weights:\n  leaf_image: 0.3\n  pest_trap: 0.2\n  weather: 0.25\n  crop_stage: 0.15\n  outbreak: 0.10\nmissing_modality_policy: abstain\n"
        path = _write_config(cfg)
        a = score(_base_records(), config_path=path)
        self.assertFalse(a.escalation_flag)
        os.remove(path)


if __name__ == "__main__":
    unittest.main()
