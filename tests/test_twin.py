"""Tests for the KisanRakshak digital-twin and causal layer."""

import os
import tempfile
import unittest

from twin.state import FieldState
from twin.updater import FieldStateUpdater
from twin.causal_graph import CausalGraph
from twin.explainer import Explainer
from twin import load_config


def _weather(t, hum=60, temp=25):
    return {"record_id": f"w-{t}", "observed_at": f"2026-09-25T06:00:00",
            "geo": {"lat": 19.99, "lon": 73.85}, "temperature_c": temp,
            "humidity_pct": hum, "source": "mock"}


def _stage(t, stage="flowering"):
    return {"record_id": f"cs-{t}", "crop": "tomato", "stage": stage,
            "sowing_date": "2026-07-14", "geo": {"lat": 19.99, "lon": 73.85}, "source": "mock"}


class TestFieldState(unittest.TestCase):
    def test_construct(self):
        st = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                        geo={"lat": 1.0, "lon": 2.0}, source="mock")
        self.assertEqual(st.field_id, "f1")


class TestUpdater(unittest.TestCase):
    def test_deterministic(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        s1 = u.update(s, _weather(1, 80))
        s2 = u.update(s, _weather(1, 80))
        self.assertEqual(s1.disease_pressure, s2.disease_pressure)
        self.assertEqual(s1.weather_window, s2.weather_window)

    def test_weather_window_bounded(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        for i in range(15):
            s = u.update(s, _weather(i, 60))
        self.assertLessEqual(len(s.weather_window), 10)

    def test_missing_skipped(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, disease_pressure=0.5, source="mock")
        before = s.disease_pressure
        out = u.update(s, None)
        self.assertEqual(out.disease_pressure, before)
        out2 = u.update(s, {})
        self.assertEqual(out2.disease_pressure, before)

    def test_pressure_decay(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, disease_pressure=1.0, source="mock")
        out = u.update(s, _weather(1, 50, 20))  # no activation
        self.assertLess(out.disease_pressure, 1.0)

    def test_pressure_range(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        for i in range(5):
            s = u.update(s, _weather(i, 95))
        self.assertGreaterEqual(s.disease_pressure, 0.0)
        self.assertLessEqual(s.disease_pressure, 1.0)

    def test_crop_stage_update(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, _stage(1, "flowering"))
        self.assertEqual(out.crop_stage, "flowering")

    def test_weather_noop_stage(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, _weather(1, 60))
        self.assertEqual(out.crop_stage, "flowering")

    def test_construct_from_records(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        s = u.update(s, _weather(1, 70))
        s = u.update(s, _stage(1, "flowering"))
        self.assertEqual(s.crop_stage, "flowering")
        self.assertEqual(len(s.weather_window), 1)


class TestCausalGraph(unittest.TestCase):
    def test_load(self):
        g = CausalGraph("twin/rules.yaml")
        self.assertGreater(len(g.rules()), 0)

    def test_source_nonempty(self):
        g = CausalGraph("twin/rules.yaml")
        for r in g.rules():
            self.assertTrue(r.source)

    def test_source_valid(self):
        g = CausalGraph("twin/rules.yaml")
        for r in g.rules():
            self.assertTrue(r.source == "illustrative_placeholder_pending_citation" or len(r.source) > 5)

    def test_effect_sorted(self):
        g = CausalGraph("twin/rules.yaml")
        res = g.effect_for({"high_humidity", "leaf_wetness", "susceptible_stage"})
        weights = [w for _, w, _ in res]
        self.assertEqual(weights, sorted(weights, reverse=True))

    def test_effect_empty(self):
        g = CausalGraph("twin/rules.yaml")
        res = g.effect_for(set())
        self.assertEqual(res, [])

    def test_rule_by_id(self):
        g = CausalGraph("twin/rules.yaml")
        r = g.rule_by_id("R1")
        self.assertEqual(r.id, "R1")

    def test_invalid_rules_missing_source(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "bad.yaml")
        with open(p, "w") as f:
            f.write("rules:\n  - id: X\n    conditions: [a]\n    effect: b\n    weight: 0.5\n    confidence: 0.5\n")
        with self.assertRaises(ValueError):
            CausalGraph(p)


class TestExplainer(unittest.TestCase):
    def test_top_factors_keys(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        s = u.update(s, _weather(1, 90))
        s = u.update(s, _stage(1, "flowering"))
        ex = Explainer(config_path="twin/config.yaml")
        assessment = {"assessment_id": "a1", "risk_score": 0.7}
        e = ex.explain(s, assessment)
        for f in e.top_factors:
            for k in ("condition", "effect", "weight", "source"):
                self.assertIn(k, f)

    def test_narrative_contains_condition(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        s = u.update(s, _weather(1, 90))
        s = u.update(s, _stage(1, "flowering"))
        ex = Explainer(config_path="twin/config.yaml")
        e = ex.explain(s, {"assessment_id": "a1", "risk_score": 0.7})
        self.assertTrue(any(f["condition"].split(", ")[0] in e.narrative for f in e.top_factors))

    def test_narrative_no_forbidden(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        ex = Explainer(config_path="twin/config.yaml")
        e = ex.explain(s, {"assessment_id": "a1", "risk_score": 0.5})
        self.assertNotIn("ground truth", e.narrative.lower())
        self.assertNotIn("validated", e.narrative.lower())

    def test_source_note(self):
        ex = Explainer(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        e = ex.explain(s, {"assessment_id": "a1", "risk_score": 0.5})
        self.assertEqual(e.source_note, "illustrative, synthetic")

    def test_deterministic(self):
        u = FieldStateUpdater(config_path="twin/config.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        s = u.update(s, _weather(1, 90))
        ex = Explainer(config_path="twin/config.yaml")
        e1 = ex.explain(s, {"assessment_id": "a1", "risk_score": 0.7})
        e2 = ex.explain(s, {"assessment_id": "a1", "risk_score": 0.7})
        self.assertEqual(e1.narrative, e2.narrative)
        self.assertEqual(e1.top_factors, e2.top_factors)

    def test_config_invalid(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "bad.yaml")
        with open(p, "w") as f:
            f.write("weather_window_size: 0\nrules_path: twin/rules.yaml\n")
        with self.assertRaises(ValueError):
            load_config(p)


if __name__ == "__main__":
    unittest.main()
