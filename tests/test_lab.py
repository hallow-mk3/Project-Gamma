"""
Unit tests for PORTAL-01 Physical Laboratory Integration (Layer 8).
"""

import pytest
import numpy as np
from lab.safety.limits import LaboratorySafetyInterlock, SafetyThresholds, SafetyViolationError
from lab.drivers.serial import SerialHardwareDriver
from lab.calibration.procedures import LaboratoryCalibrationEngine
from lab.hardware.timing import PhysicalTimingSource
from lab.experiment.real_exp001 import RealExperiment001Runner
from orchestration.config import ExperimentConfig


def test_safety_interlock_normal_and_breach():
    interlock = LaboratorySafetyInterlock()
    # Normal operation
    assert interlock.check_telemetry({"voltage_v": 3.3, "current_ma": 50.0, "temperature_c": 22.0}) is True

    # Overvoltage breach
    with pytest.raises(SafetyViolationError):
        interlock.check_telemetry({"voltage_v": 12.0})

    # Overcurrent breach
    with pytest.raises(SafetyViolationError):
        interlock.check_telemetry({"current_ma": 1500.0})


def test_serial_driver():
    driver = SerialHardwareDriver()
    assert driver.open() is True
    resp = driver.send_command("*IDN?")
    assert "PORTAL01-LAB" in resp
    driver.close()
    assert driver.is_open is False


def test_calibration_certificate():
    offsets = np.random.normal(0, 10, 50)
    cert = LaboratoryCalibrationEngine.calibrate_timing_source("TEST-TIMING-01", offsets)
    assert cert.certificate_id.startswith("CERT-CAL-")
    assert cert.linearity_r_squared > 0.99
    assert len(cert.cert_hash_sha256) == 64


def test_physical_timing_source():
    source = PhysicalTimingSource()
    assert source.connect() is True
    batch = source.acquire_batch(num_samples=50)
    assert len(batch.raw_values) == 50
    assert batch.units == "nanoseconds"
    # Delay values should be near 5.0 ns baseline
    assert abs(np.mean(batch.raw_values) - 5.0) < 0.1
    source.disconnect()


def test_real_experiment_001_runner():
    cfg = ExperimentConfig(
        experiment_id="REAL-TEST-EXP",
        num_trials=4,
        samples_per_trial=100,
        inject_synthetic_anomaly=False,
    )
    runner = RealExperiment001Runner(config=cfg)
    results = runner.run_physical_experiment()
    
    assert results["experiment_id"] == "REAL-TEST-EXP"
    assert "calibration_certificate" in results
    assert "physical_measurements" in results
    # Quantified accuracy should be > 95%
    assert results["physical_measurements"]["calibrated_accuracy_pct"] > 95.0
    assert results["red_team_defense"]["pipeline_defense_passed"] is True
