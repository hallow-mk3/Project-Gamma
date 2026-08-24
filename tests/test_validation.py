"""
Unit tests for PORTAL-01 Scientific Validation & Red-Team Engine (Layer 7).
"""

import numpy as np
import pytest
from validation.null_models import NullModelEngine
from validation.blind_analysis import BlindAnalysisEngine
from validation.injection_recovery import InjectionRecoveryEngine
from validation.systematics import SystematicsEngine
from validation.monte_carlo import MonteCarloNullEngine
from validation.sensitivity import SensitivityEngine
from validation.red_team import RedTeamEngine


def test_null_models_generation():
    engine = NullModelEngine(seed=42)
    null = engine.generate_pure_instrumental_null(length=200)
    assert len(null) == 200
    assert abs(np.mean(null) - 1.0) < 0.05

    emi = engine.generate_emi_burst_artifact(length=200)
    assert np.max(emi) > 1.1


def test_blind_analysis_masking():
    engine = BlindAnalysisEngine()
    stream = np.random.normal(0, 1, 100)
    container = engine.blind_trial(trial_id=1, stream=stream, is_active=True, injected_snr=4.5)
    
    assert container.is_unblinded is False
    assert container.true_label == "MASKED"
    
    unblinded = engine.unblind_all([container])
    assert len(unblinded) == 1
    assert unblinded[0]["true_label"] == "ACTIVE"
    assert container.is_unblinded is True


def test_injection_recovery_efficiency():
    t = np.linspace(-5, 5, 200)
    template = np.exp(-t ** 2)
    inj_engine = InjectionRecoveryEngine(seed=42)

    # Large injection should recover cleanly
    res_high = inj_engine.run_injection_recovery_trial(template, injection_scale=0.5)
    assert res_high["recovered_successfully"] is True
    assert res_high["recovered_snr"] > 5.0


def test_systematics_saturation():
    stream = np.array([0.5, 1.0, 1.5, 2.0, 2.5])
    saturated = SystematicsEngine.apply_sensor_saturation(stream, saturation_threshold=1.8)
    assert saturated[4] < stream[4]  # Saturated / compressed


def test_monte_carlo_false_alarm_rate():
    t = np.linspace(-5, 5, 100)
    template = np.exp(-t ** 2)
    mc = MonteCarloNullEngine(seed=123)
    results = mc.run_monte_carlo_campaign(template, num_null_iterations=50, threshold_sigma=5.0)
    assert results["num_iterations"] == 50
    assert results["false_positives_count"] == 0  # 5-sigma in 50 trials should have 0 false positives


def test_red_team_battery():
    t = np.linspace(-5, 5, 100)
    template = np.exp(-t ** 2)
    red_team = RedTeamEngine(seed=42)
    res = red_team.run_red_team_battery(template_signal=template)
    assert res["num_attacks_tested"] == 4
    assert "attack_breakdown" in res
