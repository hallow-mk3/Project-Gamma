"""
Unit tests for PORTAL-01 Experiment Design Engine (Layer 4).
"""

import math
import numpy as np
import pytest
from experiment.hypothesis import create_timing_correlation_hypothesis
from experiment.instrument_model import SyntheticTDCInstrument
from experiment.calibration import CalibrationEngine
from experiment.controls import ControlOrchestrator, TrialType
from experiment.validation import FalsePositiveRejectionEngine
from experiment.reproducibility import ReproducibilityEngine
from experiment.protocol import Experiment001Runner


def test_formal_hypothesis_creation():
    hypo = create_timing_correlation_hypothesis()
    assert hypo.experiment_id == "EXP-001-TIMING"
    assert hypo.discovery_threshold_sigma == 5.0
    assert len(hypo.control_criteria) > 0


def test_synthetic_tdc_acquisition():
    tdc = SyntheticTDCInstrument(device_id="TEST-TDC", lsb_resolution_ps=10.0, jitter_rms_ps=20.0, seed=42)
    timestamps = tdc.acquire_pulse_timestamps(num_pulses=500, expected_interval_s=1e-6)
    assert len(timestamps) == 500
    assert np.all(np.diff(timestamps) > 0)


def test_calibration_engine():
    tdc = SyntheticTDCInstrument(device_id="TEST-TDC", seed=42)
    calibrator = CalibrationEngine(tdc)
    assert calibrator.calibrated is False

    res = calibrator.run_zero_loopback_calibration(num_calibration_pulses=1000)
    assert calibrator.calibrated is True
    assert "mean_zero_delay_ps" in res


def test_control_orchestrator_balance():
    orchestrator = ControlOrchestrator(seed=42)
    plans = orchestrator.generate_balanced_trial_sequence(num_trials=20)
    assert len(plans) == 20
    
    baseline_count = sum(1 for p in plans if p.trial_type == TrialType.BASELINE_CONTROL)
    assert baseline_count == 10  # 50% baseline controls


def test_false_positive_rejection():
    falsifier = FalsePositiveRejectionEngine(rejection_threshold_sigma=3.0)
    
    # Test case 1: Active signal identical to baseline -> should be rejected
    active_null = np.random.normal(0, 1e-11, 500)
    baseline_null = np.random.normal(0, 1e-11, 500)
    temp = np.full(500, 293.15)

    report_null = falsifier.analyze_candidate_anomaly(active_null, baseline_null, temp)
    assert report_null["passed_falsification_filters"] is False
    assert report_null["classification"] == "EXPLAINED_BY_CONVENTIONAL_PHYSICS"


def test_experiment_001_runner():
    runner = Experiment001Runner(seed=123)
    results = runner.run_experiment(
        num_trials=10,
        pulses_per_trial=200,
        inject_synthetic_anomaly=False,
    )
    assert results["num_trials_executed"] == 10
    assert results["calibration"]["node_a"]["calibrated"] is True
    assert "falsification_report" in results
