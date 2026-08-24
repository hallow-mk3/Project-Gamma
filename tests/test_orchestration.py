"""
Unit tests for PORTAL-01 Research Orchestration Engine (Layer 6).
"""

import os
import shutil
import numpy as np
import pytest
from orchestration.config import ExperimentConfig
from orchestration.digital_twin import DigitalTwin
from orchestration.provenance import ProvenanceEngine
from orchestration.anomaly_tracker import AnomalyTracker
from orchestration.report import ResearchReportGenerator
from orchestration.experiment_runner import OrchestrationRunner


def test_experiment_config_roundtrip(tmp_path):
    cfg = ExperimentConfig(experiment_id="TEST-001", num_trials=8)
    json_path = tmp_path / "test_cfg.json"
    cfg.save_json(json_path)
    
    loaded = ExperimentConfig.load_json(json_path)
    assert loaded.experiment_id == "TEST-001"
    assert loaded.num_trials == 8


def test_digital_twin_predictions():
    cfg = ExperimentConfig(experiment_id="TWIN-TEST")
    twin = DigitalTwin(cfg)
    time_axis = np.linspace(-10, 10, 100)
    pred = twin.predict_expected_observables(time_axis)
    
    assert "predicted_clean_template" in pred
    assert pred["predicted_peak_snr"] > 0
    assert len(pred["predicted_clean_template"]) == 100


def test_provenance_engine():
    prov = ProvenanceEngine.generate_provenance_record(
        experiment_config={"test": 1},
        raw_data_hashes=["hash1", "hash2"],
        analysis_parameters={"method": "matched_filter"},
        results_summary={"sigma": 5.2},
    )
    assert "master_provenance_hash" in prov
    assert len(prov["master_provenance_hash"]) == 64
    assert prov["verified"] is True


def test_anomaly_tracker(tmp_path):
    ledger_file = tmp_path / "test_ledger.json"
    tracker = AnomalyTracker(ledger_file=str(ledger_file))
    
    # Register an artifact
    anom = tracker.register_candidate_anomaly(
        experiment_id="EXP-TEST",
        detection_sigma=2.5,
        p_value=0.01,
        effect_size=0.1,
        effect_units="ratio",
        raw_data_hash="abc123hash",
        falsification_passed=False,
        reproducible=False,
    )
    assert anom.anomaly_id == "ANOM-0001"
    assert anom.status == "EXPLAINED_CONVENTIONAL"
    assert anom.classification == "SYSTEMATIC_ARTIFACT"


def test_orchestration_runner_execution(tmp_path):
    cfg = ExperimentConfig(
        experiment_id="EXP-ORCH-TEST",
        num_trials=4,
        samples_per_trial=100,
        inject_synthetic_anomaly=False,
    )
    runner = OrchestrationRunner(config=cfg)
    report_data = runner.execute_campaign()
    
    assert report_data["experiment_config"]["experiment_id"] == "EXP-ORCH-TEST"
    assert "provenance" in report_data
    assert "detection_statistics" in report_data
    assert "digital_twin_comparison" in report_data
