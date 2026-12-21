"""Tests for the KisanRakshak digital-twin and causal layer."""

from __future__ import annotations

import os
import tempfile
import unittest

from twin.state import FieldState
from twin.updater import FieldStateUpdater
from twin.causal_graph import CausalGraph, CausalTrace
from twin.explainer import CausalExplainer, ExplanationRecord


def _weather(t, hum=60, temp=25, lw=None):
    return {"record_id": f"w-{t}", "observed_at": f"2026-09-25T06:00:00",
            "geo": {"lat": 19.99, "lon": 73.85}, "temperature_c": temp,
            "humidity_pct": hum, "leaf_wetness_min": lw, "source": "mock"}


def _crop_stage(t, stage="flowering"):
    return {"record_id": f"cs-{t}", "crop": "tomato", "stage": stage,
            "sowing_date": "2026-07-14", "geo": {"lat": 19.99, "lon": 73.85}, "source": "mock"}


def _assessment(aid="a1", risk=0.7, source="mock"):
    return {"assessment_id": aid, "risk_score": risk, "source": source}


class TestUpdater(unittest.TestCase):
    def test_new_object(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, {"weather": _weather(1)})
        self.assertIsNot(out, s)

    def test_weather_window_size(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        for i in range(5):
            s = u.update(s, {"weather": _weather(i)})
        self.assertEqual(len(s.weather_window), 3)

    def test_weather_window_ordered(self):
        u = FieldStateUpdater(weather_window_size=5)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        # insert out of order
        s = u.update(s, {"weather": _weather(2)})
        s = u.update(s, {"weather": _weather(1)})
        obs = [r["observed_at"] for r in s.weather_window]
        self.assertEqual(obs, sorted(obs))

    def test_crop_stage_updates(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, {"crop_stage": _crop_stage(1, "flowering")})
        self.assertEqual(out.crop_stage, "flowering")

    def test_crop_stage_no_update_without_record(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, {"weather": _weather(1)})
        self.assertEqual(out.crop_stage, "flowering")

    def test_disease_pressure_ema(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, {"risk_assessment": _assessment("a1", 0.8)})
        self.assertIn("default", out.disease_pressure)
        self.assertAlmostEqual(out.disease_pressure["default"], 0.3 * 0.8, places=5)

    def test_missing_modality_skipped(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, disease_pressure={"default": 0.5},
                       source="mock")
        out = u.update(s, {})
        self.assertEqual(out.disease_pressure, {"default": 0.5})
        self.assertIn("weather", u.last_skipped)

    def test_deterministic(self):
        u1 = FieldStateUpdater(weather_window_size=3)
        u2 = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        r = {"weather": _weather(1, 80), "crop_stage": _crop_stage(1, "flowering")}
        a = u1.update(s, r)
        b = u2.update(s, r)
        self.assertEqual(a.weather_window, b.weather_window)
        self.assertEqual(a.disease_pressure, b.disease_pressure)

    def test_all_null_fields_valid(self):
        s = FieldState(field_id="f1", geo=None, crop="", crop_stage="",
                       weather_window=None, disease_pressure=None, source="mock")
        self.assertIsNotNone(s)

    def test_soil_proxy(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, {"weather": _weather(1, 80)})
        self.assertAlmostEqual(out.soil_moisture_proxy, 0.8, places=5)

    def test_last_risk_assessment_id(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, {"risk_assessment": _assessment("abc", 0.5)})
        self.assertEqual(out.last_risk_assessment_id, "abc")

    def test_disease_from_outbreak(self):
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        out = u.update(s, {"risk_assessment": _assessment("a1", 0.6),
                          "outbreak": {"disease_or_pest": "Blight"}})
        self.assertIn("Blight", out.disease_pressure)


class TestCausalGraph(unittest.TestCase):
    def test_load(self):
        g = CausalGraph("twin/rules.yaml")
        self.assertGreater(len(g.rules_list), 0)

    def test_empty_citation_raises(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "bad.yaml")
        with open(p, "w") as f:
            f.write("rules:\n  - rule_id: x\n    antecedents: [a]\n    consequent: b\n    citation: \"\"\n    severity: low\n")
        with self.assertRaises(ValueError):
            CausalGraph(p)

    def test_missing_citation_raises(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "bad.yaml")
        with open(p, "w") as f:
            f.write("rules:\n  - rule_id: x\n    antecedents: [a]\n    consequent: b\n    severity: low\n")
        with self.assertRaises(ValueError):
            CausalGraph(p)

    def test_cycle_raises(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "cyc.yaml")
        with open(p, "w") as f:
            f.write("rules:\n"
                    "  - rule_id: r1\n    antecedents: [b]\n    consequent: a\n    citation: c\n    severity: low\n"
                    "  - rule_id: r2\n    antecedents: [a]\n    consequent: b\n    citation: c\n    severity: low\n")
        with self.assertRaises(ValueError):
            CausalGraph(p)

    def test_evaluate_count(self):
        g = CausalGraph("twin/rules.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        traces = g.evaluate(s)
        self.assertEqual(len(traces), len(g.rules_list))

    def test_contribution_range(self):
        g = CausalGraph("twin/rules.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        for t in g.evaluate(s):
            self.assertGreaterEqual(t.contribution, 0.0)
            self.assertLessEqual(t.contribution, 1.0)

    def test_matched_correct(self):
        g = CausalGraph("twin/rules.yaml")
        # high humidity + leaf wetness + susceptible stage -> blight_all_three matches
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        traces = {t.rule_id: t for t in g.evaluate(s)}
        self.assertTrue(traces["blight_all_three"].matched)

    def test_citation_matches(self):
        g = CausalGraph("twin/rules.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        for t in g.evaluate(s):
            rule = g.rules_list[[r.rule_id for r in g.rules_list].index(t.rule_id)]
            self.assertEqual(t.citation, rule.citation)

    def test_invalid_yaml_raises(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "bad.yaml")
        with open(p, "w") as f:
            f.write("not: [valid\n")
        with self.assertRaises(ValueError):
            CausalGraph(p)

    def test_trace_type(self):
        g = CausalGraph("twin/rules.yaml")
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        traces = g.evaluate(s)
        self.assertIsInstance(traces[0], CausalTrace)


class TestExplainer(unittest.TestCase):
    def test_ranked_factors_keys(self):
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        e = ex.explain(_assessment("a1", 0.7), s)
        for f in e.ranked_factors:
            for k in ("factor", "contribution", "citation", "severity", "rule_id"):
                self.assertIn(k, f)

    def test_ranking_desc(self):
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        e = ex.explain(_assessment("a1", 0.7), s)
        contribs = [f["contribution"] for f in e.ranked_factors]
        self.assertEqual(contribs, sorted(contribs, reverse=True))

    def test_ties_alphabetical(self):
        # construct scenario where two rules have same contribution (both 1.0)
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        e = ex.explain(_assessment("a1", 0.7), s)
        # verify tie-break: for equal contributions, rule_id ascending
        groups = {}
        for f in e.ranked_factors:
            groups.setdefault(f["contribution"], []).append(f["rule_id"])
        for c, ids in groups.items():
            self.assertEqual(ids, sorted(ids))

    def test_empty_match_narrative(self):
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 40, 18, 0)],
                       disease_pressure={}, source="mock")
        e = ex.explain(_assessment("a1", 0.3), s)
        self.assertEqual(e.ranked_factors, [])
        self.assertEqual(e.narrative, "no causal rule matched the current state; explanation unavailable")

    def test_source_mock(self):
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 1.0, "lon": 2.0}, source="mock")
        e = ex.explain(_assessment("a1", 0.5, "mock"), s)
        self.assertEqual(e.source, "mock")

    def test_determinism(self):
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        e1 = ex.explain(_assessment("a1", 0.7), s)
        e2 = ex.explain(_assessment("a1", 0.7), s)
        self.assertEqual(e1.narrative, e2.narrative)
        self.assertEqual(e1.ranked_factors, e2.ranked_factors)

    def test_narrative_no_forbidden(self):
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="flowering",
                       geo={"lat": 1.0, "lon": 2.0}, weather_window=[_weather(1, 80, 27, 10)],
                       disease_pressure={"default": 0.6}, source="mock")
        e = ex.explain(_assessment("a1", 0.7), s)
        low = e.narrative.lower()
        for tok in ("accuracy", "precision", "predicts", "the model predicts"):
            self.assertNotIn(tok, low)

    def test_integration(self):
        from fusion.risk_scorer import score
        records = {
            "leaf_image": {"record_id": "li-1", "image_ref": "x", "crop": "tomato",
                "captured_at": "2026-09-25T10:00:00", "geo": {"lat": 19.99, "lon": 73.85},
                "device_id": "d", "source": "mock"},
            "weather": {"record_id": "w-1", "observed_at": "2026-09-25T06:00:00",
                "geo": {"lat": 19.99, "lon": 73.85}, "temperature_c": 28.0,
                "humidity_pct": 80.0, "source": "mock"},
            "crop_stage": {"record_id": "cs-1", "crop": "tomato", "stage": "flowering",
                "sowing_date": "2026-07-14", "geo": {"lat": 19.99, "lon": 73.85}, "source": "mock"},
        }
        a = score(records, config_path="fusion/config.yaml")
        u = FieldStateUpdater(weather_window_size=3)
        s = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative",
                       geo={"lat": 19.99, "lon": 73.85}, source="mock")
        s = u.update(s, {"weather": records["weather"], "crop_stage": records["crop_stage"],
                        "risk_assessment": a})
        g = CausalGraph("twin/rules.yaml")
        ex = CausalExplainer(g)
        e = ex.explain(a, s)
        self.assertIsInstance(e, ExplanationRecord)
        self.assertTrue(e.assessment_id)


if __name__ == "__main__":
    unittest.main()
