"""
Unit tests for PORTAL-01 Replication & Multi-Lab Validation (Layer 9).
"""

import numpy as np
import pytest
from replication.preregistration import PreregistrationEngine, ReplicationProtocolPackage
from replication.site_profile import create_standard_dual_lab_profiles, LaboratorySiteProfile
from replication.compatibility import CrossLabNormalizer
from replication.meta_analysis import MetaAnalysisEngine
from replication.cross_lab import CrossLabReplicationRunner
from lab.calibration.procedures import CalibrationCertificate
from orchestration.config import ExperimentConfig


def test_preregistration_sealing():
    prereg = PreregistrationEngine.seal_preregistration(
        study_title="Multi-Lab Test Study",
        target_experiment_id="EXP-TEST-9",
        hypothesis_h1="Test H1",
        null_h0="Test H0",
        threshold_sigma=5.0,
    )
    assert prereg.preregistration_id.startswith("PREREG-EXP-TEST-9-")
    assert len(prereg.seal_hash_sha256) == 64


def test_site_profiles():
    lab_a, lab_b = create_standard_dual_lab_profiles()
    assert lab_a.site_id == "SITE-ALPHA-01"
    assert lab_b.site_id == "SITE-BETA-02"
    assert lab_a.hardware_rms_jitter_ps != lab_b.hardware_rms_jitter_ps


def test_cross_lab_normalizer():
    lab_a, _ = create_standard_dual_lab_profiles()
    cert = CalibrationCertificate(
        certificate_id="CERT-TEST",
        instrument_id="DEV-A",
        calibrated_by="Supervisor",
        timestamp_utc=1000.0,
        zero_offset_ps=15.0,
        scale_factor_gain=1.0,
        linearity_r_squared=0.999,
        valid_until_utc=2000.0,
    )
    raw = np.array([5.015, 5.015, 5.015])
    norm, uncs = CrossLabNormalizer.normalize_measurement_stream(raw, lab_a, cert)
    assert abs(norm[0] - 5.0) < 1e-6


def test_meta_analysis_consistent_null():
    effects = [2.1, 2.4]  # Picoseconds offset from 0
    sigmas = [1.5, 1.2]
    res = MetaAnalysisEngine.run_meta_analysis(effects, sigmas, ["LabA", "LabB"])
    assert res["num_sites"] == 2
    assert res["replication_status"] == "CONSISTENT_NULL_BASELINE"
    assert res["i_squared_heterogeneity_pct"] < 40.0


def test_cross_lab_replication_runner():
    cfg = ExperimentConfig(
        experiment_id="TEST-REPLICATION",
        num_trials=4,
        samples_per_trial=100,
    )
    runner = CrossLabReplicationRunner(config=cfg)
    report = runner.execute_replication_campaign()
    
    assert "preregistration" in report
    assert "lab_a_results" in report
    assert "lab_b_results" in report
    assert "meta_analysis" in report
    assert report["meta_analysis"]["replication_status"] == "CONSISTENT_NULL_BASELINE"
