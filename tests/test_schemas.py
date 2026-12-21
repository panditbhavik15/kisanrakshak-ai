"""Tests for KisanRakshak data-contract schemas."""

import unittest
from datetime import date, datetime

from pydantic import ValidationError

from schemas import (
    CropStageRecord,
    GeoPoint,
    HistoricalOutbreakRecord,
    LeafImageRecord,
    PestTrapRecord,
    RiskAssessment,
    WeatherRecord,
)
from utils.schema_validator import validate_record


class TestGeoPoint(unittest.TestCase):
    def test_valid(self):
        g = GeoPoint(lat=19.99, lon=73.85)
        self.assertEqual(g.lat, 19.99)

    def test_rejects_lat_out_of_range(self):
        with self.assertRaises(ValidationError):
            GeoPoint(lat=91.0, lon=0.0)


class TestLeafImageRecord(unittest.TestCase):
    def test_positive(self):
        r = LeafImageRecord(
            record_id="li-1",
            image_ref="mock://leaf/1.jpg",
            crop="tomato",
            captured_at=datetime(2026, 9, 25, 10, 0),
            geo=GeoPoint(lat=19.99, lon=73.85),
            device_id="dev-1",
            source="mock",
        )
        self.assertEqual(r.record_id, "li-1")

    def test_negative_missing_required(self):
        with self.assertRaises(ValidationError):
            LeafImageRecord(record_id="li-2", crop="tomato", source="mock")  # type: ignore


class TestPestTrapRecord(unittest.TestCase):
    def test_positive(self):
        r = PestTrapRecord(
            record_id="pt-1",
            trap_id="trap-1",
            counts_by_species={"whitefly": 34},
            captured_at=datetime(2026, 9, 24, 9, 0),
            geo=GeoPoint(lat=19.99, lon=73.85),
            source="mock",
        )
        self.assertEqual(r.counts_by_species["whitefly"], 34)

    def test_negative_empty_missing_geo(self):
        with self.assertRaises(ValidationError):
            PestTrapRecord(
                record_id="pt-2",
                trap_id="trap-2",
                counts_by_species={},
                captured_at=datetime(2026, 9, 24, 9, 0),
                source="mock",
            )  # type: ignore


class TestWeatherRecord(unittest.TestCase):
    def test_positive(self):
        r = WeatherRecord(
            record_id="w-1",
            observed_at=datetime(2026, 9, 25, 6, 0),
            geo=GeoPoint(lat=19.99, lon=73.85),
            temperature_c=28.0,
            humidity_pct=72.0,
            source="mock",
        )
        self.assertEqual(r.humidity_pct, 72.0)

    def test_negative_humidity_out_of_range(self):
        with self.assertRaises(ValidationError):
            WeatherRecord(
                record_id="w-2",
                observed_at=datetime(2026, 9, 25, 6, 0),
                geo=GeoPoint(lat=19.99, lon=73.85),
                temperature_c=28.0,
                humidity_pct=150.0,
                source="mock",
            )


class TestCropStageRecord(unittest.TestCase):
    def test_positive(self):
        r = CropStageRecord(
            record_id="cs-1",
            crop="tomato",
            stage="flowering",
            sowing_date=date(2026, 7, 14),
            geo=GeoPoint(lat=19.99, lon=73.85),
            source="mock",
        )
        self.assertEqual(r.stage, "flowering")

    def test_negative_missing_sowing_date(self):
        with self.assertRaises(ValidationError):
            CropStageRecord(
                record_id="cs-2",
                crop="tomato",
                stage="flowering",
                geo=GeoPoint(lat=19.99, lon=73.85),
                source="mock",
            )  # type: ignore


class TestHistoricalOutbreakRecord(unittest.TestCase):
    def test_positive(self):
        r = HistoricalOutbreakRecord(
            record_id="ob-1",
            region="Nashik",
            disease_or_pest="Early Blight",
            date_range=(date(2026, 9, 1), date(2026, 9, 30)),
            severity="high",
            source="mock",
        )
        self.assertEqual(r.severity, "high")

    def test_negative_bad_severity(self):
        with self.assertRaises(ValidationError):
            HistoricalOutbreakRecord(
                record_id="ob-2",
                region="Nashik",
                disease_or_pest="Early Blight",
                date_range=(date(2026, 9, 1), date(2026, 9, 30)),
                severity="critical",
                source="mock",
            )


class TestRiskAssessment(unittest.TestCase):
    def test_positive(self):
        r = RiskAssessment(
            assessment_id="ra-1",
            created_at=datetime(2026, 9, 25, 12, 0),
            inputs_used=["leaf_image", "weather"],
            inputs_missing=["pest_trap"],
            risk_score=0.68,
            confidence=0.78,
            escalation_flag=False,
            source="mock",
        )
        self.assertFalse(r.escalation_flag)

    def test_negative_risk_score_out_of_range(self):
        with self.assertRaises(ValidationError):
            RiskAssessment(
                assessment_id="ra-2",
                created_at=datetime(2026, 9, 25, 12, 0),
                inputs_used=[],
                inputs_missing=[],
                risk_score=1.5,
                confidence=0.5,
                escalation_flag=False,
                source="mock",
            )


class TestValidator(unittest.TestCase):
    def test_unknown_schema(self):
        res = validate_record({}, "nope")
        self.assertFalse(res.ok)
        self.assertTrue(any("Unknown schema_name" in e for e in res.errors))

    def test_validator_positive_all(self):
        examples = {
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
            "risk_assessment": {
                "assessment_id": "ra-1",
                "created_at": "2026-09-25T12:00:00",
                "inputs_used": ["leaf_image", "weather"],
                "inputs_missing": ["pest_trap"],
                "risk_score": 0.68,
                "confidence": 0.78,
                "escalation_flag": False,
                "source": "mock",
            },
        }
        for name, rec in examples.items():
            with self.subTest(schema=name):
                res = validate_record(rec, name)
                self.assertTrue(res.ok, res.errors)
                self.assertEqual(res.schema_version, "1.0.0")


if __name__ == "__main__":
    unittest.main()
