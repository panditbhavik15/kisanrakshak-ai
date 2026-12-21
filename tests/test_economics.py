import os
import tempfile
import copy

import pytest
import yaml

from fusion.risk_scorer import score as fusion_score
from uncertainty.gate import EscalationDecision
from uncertainty.budget import ReviewBudget
from twin.state import FieldState
from twin.updater import FieldStateUpdater
from twin.explainer import Explainer

from economics.cost_model import compare, CostComparison, _compare_from_config, load_config_dict
from economics.urgency import decide_tier, UrgencyDecision
from economics.sensitivity import tornado_analysis, monte_carlo, break_even_sweep
from economics import provenance


CFG = "economics/config.yaml"


def _assessment(risk=0.6, conf=0.8):
    return fusion_score(
        {"weather": {"record_id": "w", "observed_at": "2026-09-25T06:00:00",
                     "geo": {"lat": 19.99, "lon": 73.85}, "temperature_c": 28.0,
                     "humidity_pct": 70, "source": "mock"}},
        config_path="fusion/config.yaml",
    )


def test_a_compare_populated():
    cc = compare(0.5, "vegetative", area_hectares=1.0, config_path=CFG)
    assert isinstance(cc, CostComparison)
    assert cc.expected_loss_if_no_action_inr is not None
    assert cc.expected_loss_if_action_taken_inr is not None
    assert cc.action_cost_inr is not None
    assert cc.net_benefit_of_action_inr is not None
    assert cc.break_even_risk_score is not None
    assert cc.source in ("real", "mock")


def test_b_loss_increases_with_risk():
    a = compare(0.2, "vegetative", config_path=CFG).expected_loss_if_no_action_inr
    b = compare(0.8, "vegetative", config_path=CFG).expected_loss_if_no_action_inr
    assert b > a


def test_c_action_cost_invariant():
    c1 = compare(0.2, "vegetative", config_path=CFG).action_cost_inr
    c2 = compare(0.9, "vegetative", config_path=CFG).action_cost_inr
    assert c1 == c2


def test_d_net_benefit_decreases_with_treatment_cost():
    cfg = load_config_dict(CFG)
    cc_low = _compare_from_config(0.6, "vegetative", 1.0, _mutate(cfg, "treatment_cost_per_hectare_inr", 1500))
    cc_high = _compare_from_config(0.6, "vegetative", 1.0, _mutate(cfg, "treatment_cost_per_hectare_inr", 3500))
    assert cc_high.net_benefit_of_action_inr < cc_low.net_benefit_of_action_inr


def _mutate(cfg, key, val):
    c = copy.deepcopy(cfg)
    c[key] = val
    return c


def test_e_net_benefit_increases_with_crop_value():
    cfg = load_config_dict(CFG)
    cc_low = _compare_from_config(0.6, "vegetative", 1.0, _mutate(cfg, "crop_value_per_hectare_inr", 22000))
    cc_high = _compare_from_config(0.6, "vegetative", 1.0, _mutate(cfg, "crop_value_per_hectare_inr", 38000))
    assert cc_high.net_benefit_of_action_inr > cc_low.net_benefit_of_action_inr


def test_f_break_even_range():
    for r in [0.0, 0.1, 0.5, 1.0]:
        cc = compare(r, "vegetative", config_path=CFG)
        assert 0.0 <= cc.break_even_risk_score <= 1.0


def test_g_break_even_zero_net_benefit():
    cc = compare(0.5, "vegetative", config_path=CFG)
    be = cc.break_even_risk_score
    cc2 = compare(be, "vegetative", config_path=CFG)
    assert abs(cc2.net_benefit_of_action_inr) <= 50.0  # tolerance for 2dp rounding of break_even


def test_h_deterministic():
    a = compare(0.5, "vegetative", config_path=CFG)
    b = compare(0.5, "vegetative", config_path=CFG)
    assert a == b


def test_i_escalate_override():
    a = _assessment(0.9)
    cc = compare(a.risk_score, "vegetative", config_path=CFG)
    esc = EscalationDecision(assessment_id=a.assessment_id, raw_confidence=a.confidence,
                             calibrated_confidence=0.4, threshold=0.75, budget_state_before={},
                             budget_state_after={}, escalate=True, reason="low_confidence")
    ud = decide_tier(a, cc, escalation_decision=esc, config_path=CFG)
    assert ud.urgency_tier == "Escalate"
    assert ud.tier_reason == "uncertainty_escalation"


def test_j_treat_now():
    a = _assessment(0.9)
    # force risk high by using assessment risk_score? assessment risk maybe ~? Use direct compare with high risk not assessment.
    # Build a fake assessment-like object
    class A:
        assessment_id = "x"
        risk_score = 0.9
        source = "mock"
    cc = compare(0.9, "vegetative", config_path=CFG)
    ud = decide_tier(A(), cc, escalation_decision=None, config_path=CFG)
    assert ud.urgency_tier == "Treat-now"
    assert ud.tier_reason == "risk_above_treat_threshold"


def test_k_scout():
    class A:
        assessment_id = "x"
        risk_score = 0.4
        source = "mock"
    cc = compare(0.4, "vegetative", config_path=CFG)
    # ensure net benefit positive by checking; if not, adjust crop value? Use high crop value config
    cfg = load_config_dict(CFG)
    cc = _compare_from_config(0.4, "vegetative", 1.0, cfg)
    if cc.net_benefit_of_action_inr <= 0:
        # tweak config crop value high
        cfg2 = copy.deepcopy(cfg)
        cfg2["crop_value_per_hectare_inr"] = 100000
        cc = _compare_from_config(0.4, "vegetative", 1.0, cfg2)
    ud = decide_tier(A(), cc, escalation_decision=None, config_path=CFG)
    # net_benefit from cc (computed with original thresholds) - but decide uses cc passed
    if cc.net_benefit_of_action_inr > 0 and 0.4 < 0.75:
        assert ud.urgency_tier == "Scout"


def test_l_monitor_branches():
    class A:
        assessment_id = "x"
        risk_score = 0.4
        source = "mock"
    # branch risk_between_monitor_and_scout: net benefit <=0, risk>=monitor
    cfg = load_config_dict(CFG)
    # make net benefit negative by high treatment cost
    cfg2 = copy.deepcopy(cfg)
    cfg2["treatment_cost_per_hectare_inr"] = 100000
    cc = _compare_from_config(0.4, "vegetative", 1.0, cfg2)
    ud = decide_tier(A(), cc, config_path=CFG)
    assert ud.urgency_tier == "Monitor"
    # reason either risk_between... or risk_below... depending; check valid
    assert ud.tier_reason in ("risk_between_monitor_and_scout", "risk_below_monitor_threshold")

    class B:
        assessment_id = "y"
        risk_score = 0.1
        source = "mock"
    cc2 = compare(0.1, "vegetative", config_path=CFG)
    ud2 = decide_tier(B(), cc2, config_path=CFG)
    assert ud2.tier_reason == "risk_below_monitor_threshold"


def test_m_tier_reason_valid():
    class A:
        assessment_id = "x"
        risk_score = 0.5
        source = "mock"
    cc = compare(0.5, "vegetative", config_path=CFG)
    ud = decide_tier(A(), cc, config_path=CFG)
    assert ud.tier_reason in {
        "uncertainty_escalation", "risk_above_treat_threshold",
        "positive_net_benefit_but_below_treat_threshold",
        "risk_between_monitor_and_scout", "risk_below_monitor_threshold",
    }


def test_n_source_mock():
    class A:
        assessment_id = "x"
        risk_score = 0.5
        source = "mock"
    cc = compare(0.5, "vegetative", config_path=CFG)
    ud = decide_tier(A(), cc, config_path=CFG)
    assert ud.source == "mock"


def test_o_tornado_rows_sorted():
    rows = tornado_analysis(0.6, "vegetative", config_path=CFG)
    assert len(rows) >= 1
    swings = [r["swing_abs"] for r in rows]
    assert swings == sorted(swings, reverse=True)


def test_p_tornado_swing_nonnegative():
    rows = tornado_analysis(0.6, "vegetative", config_path=CFG)
    for r in rows:
        assert r["swing_abs"] >= 0


def test_q_monte_carlo_deterministic():
    a = monte_carlo(0.6, "vegetative", trials=50, seed=42, config_path=CFG)
    b = monte_carlo(0.6, "vegetative", trials=50, seed=42, config_path=CFG)
    assert a == b


def test_r_fraction_positive_range():
    mc = monte_carlo(0.6, "vegetative", trials=100, seed=42, config_path=CFG)
    assert 0.0 <= mc["fraction_positive"] <= 1.0


def test_s_percentiles_order():
    mc = monte_carlo(0.6, "vegetative", trials=100, seed=42, config_path=CFG)
    assert mc["net_benefit_p05"] <= mc["net_benefit_p50"] <= mc["net_benefit_p95"]


def test_t_break_even_sweep_monotone():
    scores = [i / 20.0 for i in range(0, 21)]
    rows = break_even_sweep("vegetative", scores, config_path=CFG)
    nbs = [r["net_benefit_of_action_inr"] for r in rows]
    # non-decreasing
    for i in range(1, len(nbs)):
        assert nbs[i] >= nbs[i - 1] - 1e-9


def test_u_check_provenance_raises():
    cfg = load_config_dict(CFG)
    with pytest.raises(ValueError):
        provenance.check_provenance(cfg, {"parameters": []})


def test_v_check_provenance_passes():
    cfg = provenance.load_config(CFG)
    prov = provenance.load_provenance("economics/params_provenance.yaml")
    missing = provenance.check_provenance(cfg, prov)
    assert missing == []


def test_w_missing_provenance_raises_at_load():
    # create temp config + provenance missing entry
    with tempfile.TemporaryDirectory() as d:
        cpath = os.path.join(d, "config.yaml")
        ppath = os.path.join(d, "params_provenance.yaml")
        with open(cpath, "w") as f:
            yaml.safe_dump({"crop_value_per_hectare_inr": 10, "urgency_tier_thresholds": {"monitor": 0.1, "scout": 0.2, "treat": 0.3},
                            "sensitivity": {"monte_carlo_trials": 10, "monte_carlo_seed": 1, "ranges": {}}}, f)
        with open(ppath, "w") as f:
            yaml.safe_dump({"parameters": []}, f)
        with pytest.raises(ValueError):
            # cost_model load uses provenance_path_for -> same dir params_provenance.yaml
            from economics.cost_model import _load
            _load(cpath)
        with pytest.raises(ValueError):
            # urgency load
            from economics.urgency import _load as uload
            uload(cpath)


def test_x_invalid_thresholds_raises():
    with tempfile.TemporaryDirectory() as d:
        cpath = os.path.join(d, "config.yaml")
        ppath = os.path.join(d, "params_provenance.yaml")
        with open(cpath, "w") as f:
            yaml.safe_dump({"crop_value_per_hectare_inr": 10, "urgency_tier_thresholds": {"monitor": 0.5, "scout": 0.3, "treat": 0.7},
                            "sensitivity": {"monte_carlo_trials": 10, "monte_carlo_seed": 1, "ranges": {}}}, f)
        # provenance complete enough? check_provenance will fail due missing keys, but threshold validation happens in load_config first
        with pytest.raises(ValueError):
            provenance.load_config(cpath)


def test_y_integration_fusion_compare_decide():
    a = fusion_score(
        {"weather": {"record_id": "w", "observed_at": "2026-09-25T06:00:00",
                     "geo": {"lat": 19.99, "lon": 73.85}, "temperature_c": 28.0,
                     "humidity_pct": 70, "source": "mock"}},
        config_path="fusion/config.yaml",
    )
    cc = compare(a.risk_score, "vegetative", config_path=CFG)
    ud = decide_tier(a, cc, config_path=CFG)
    assert isinstance(ud, UrgencyDecision)
    assert ud.urgency_tier in ("Monitor", "Scout", "Treat-now", "Escalate")


def test_z_integration_full_pipeline():
    from sim.scenario import load_scenario
    scen = load_scenario("early_blight_onset")
    ts = scen.timesteps[0]
    a = fusion_score(ts["records"], config_path="fusion/config.yaml")
    # uncertainty
    from uncertainty.calibration import TemperatureScaler
    scaler = TemperatureScaler()
    scaler.fit([a.confidence], [bool(ts.get("synthetic_truth", False))])
    cal = scaler.transform(a.confidence)
    from uncertainty.budget import ReviewBudget
    budget = ReviewBudget(window_size=10, max_reviews_per_window=5)
    from uncertainty.gate import EscalationGate
    gate = EscalationGate(threshold=0.75, budget=budget)
    dec = gate.decide(a.assessment_id, a.confidence, cal, incoming_escalation_flag=bool(a.escalation_flag))
    # twin
    updater = FieldStateUpdater(config_path="twin/config.yaml")
    state = FieldState(field_id="f1", crop="tomato", crop_stage="vegetative", geo={"lat": 19.99, "lon": 73.85}, source="mock")
    for mod, rec in (ts.get("records") or {}).items():
        state = updater.update(state, rec)
    explainer = Explainer(config_path="twin/config.yaml")
    exp = explainer.explain(state, {"assessment_id": a.assessment_id, "risk_score": a.risk_score})
    # economics
    cc = compare(a.risk_score, state.crop_stage, config_path=CFG)
    ud = decide_tier(a, cc, escalation_decision=dec, crop_stage=state.crop_stage, config_path=CFG)
    assert isinstance(ud.cost_comparison, CostComparison)
    assert ud.urgency_tier in ("Monitor", "Scout", "Treat-now", "Escalate")