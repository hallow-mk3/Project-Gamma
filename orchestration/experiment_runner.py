"""
PORTAL-01
Module 6: Research Orchestration - Master Experiment Runner

Top-level scientific orchestrator executing:
1. Config Loading
2. Digital Twin Prediction
3. Calibration & Pre-flight
4. Balanced Trial Acquisition via DAQ
5. Data Integrity & Immutable Hashing
6. Matched Filter Detection & Statistics
7. Adversarial False-Positive Falsification
8. Multi-trial Reproducibility Verification
9. Anomaly Ledger Tracking
10. Provenance Sealing & Report Generation
"""

from typing import Dict, Any, Optional
import numpy as np
from pathlib import Path
from orchestration.config import ExperimentConfig
from orchestration.digital_twin import DigitalTwin
from orchestration.provenance import ProvenanceEngine
from orchestration.anomaly_tracker import AnomalyTracker
from orchestration.report import ResearchReportGenerator
from experiment.hypothesis import create_timing_correlation_hypothesis
from experiment.protocol import Experiment001Runner
from instrumentation.emulator import EmulatedPhotometerDevice
from instrumentation.acquisition import AcquisitionPipeline
from instrumentation.storage import StorageEngine
from detection.detection import MatchedFilterDetector
from detection.statistics import StatisticalEvaluator


class OrchestrationRunner:
    """
    Unified experiment execution engine running the complete PORTAL-01 pipeline.
    """

    def __init__(self, config: Optional[ExperimentConfig] = None):
        self.config = config if config is not None else ExperimentConfig()
        self.storage = StorageEngine(base_data_dir="data")
        self.daq_pipeline = AcquisitionPipeline(storage_engine=self.storage)
        self.digital_twin = DigitalTwin(self.config)
        self.anomaly_tracker = AnomalyTracker(ledger_file="data/processed/anomaly_ledger.json")

    def execute_campaign(self) -> Dict[str, Any]:
        """
        Executes the autonomous scientific campaign.
        """
        cfg = self.config
        time_axis = np.linspace(-15.0, 15.0, cfg.samples_per_trial)

        # -----------------------------------------------------
        # Step 1: Digital Twin Forward Prediction
        # -----------------------------------------------------
        predicted_observables = self.digital_twin.predict_expected_observables(time_axis)

        # -----------------------------------------------------
        # Step 2: Protocol Execution & Acquisition
        # -----------------------------------------------------
        exp_runner = Experiment001Runner(seed=cfg.random_seed)
        exp_results = exp_runner.run_experiment(
            num_trials=cfg.num_trials,
            pulses_per_trial=cfg.samples_per_trial,
            inject_synthetic_anomaly=cfg.inject_synthetic_anomaly,
            anomaly_delay_ps=cfg.synthetic_anomaly_amplitude,
        )

        # Also acquire live photometer batch into immutable storage
        photometer = EmulatedPhotometerDevice(device_id="PHOTOMETER-NODE-1", seed=cfg.random_seed)
        clean_input = predicted_observables["predicted_clean_template"] if cfg.inject_synthetic_anomaly else np.ones(len(time_axis))
        
        daq_session = self.daq_pipeline.run_acquisition_session(
            device=photometer,
            num_samples=len(time_axis),
            sample_rate_hz=cfg.sample_rate_hz,
            shielded=True,
            experiment_id=cfg.experiment_id,
            synthetic_signal=clean_input,
        )

        raw_hash = daq_session["storage_record"]["sha256"]
        measured_signal = daq_session["batch"].raw_values

        # -----------------------------------------------------
        # Step 3: Detection Algorithm (Matched Filtering)
        # -----------------------------------------------------
        detector = MatchedFilterDetector()
        mf_results = detector.run_matched_filter(
            measured_signal=measured_signal,
            template_signal=predicted_observables["predicted_clean_template"],
            noise_std=0.04,
        )

        # -----------------------------------------------------
        # Step 4: Statistical Hypothesis Evaluation
        # -----------------------------------------------------
        uncertainties = np.full_like(measured_signal, 0.04)
        stats = StatisticalEvaluator.evaluate_detection(
            observed=measured_signal,
            template=predicted_observables["predicted_clean_template"],
            uncertainties=uncertainties,
            detection_threshold_sigma=cfg.discovery_threshold_sigma,
        )

        # -----------------------------------------------------
        # Step 5: Digital Twin Comparison
        # -----------------------------------------------------
        twin_comparison = self.digital_twin.compare_prediction_vs_measurement(
            predicted=predicted_observables,
            measured_signal=measured_signal,
            measured_snr=mf_results["snr_peak"],
            measured_sigma=stats["statistical_significance_sigma"],
        )

        # -----------------------------------------------------
        # Step 6: False Positive Validation & Falsification
        # -----------------------------------------------------
        falsification_report = exp_results["falsification_report"]
        reproducibility_report = exp_results["reproducibility_report"]

        # -----------------------------------------------------
        # Step 7: Candidate Anomaly Tracking
        # -----------------------------------------------------
        anomaly_record = None
        if stats["statistical_significance_sigma"] >= 3.0 or cfg.inject_synthetic_anomaly:
            anomaly_record = self.anomaly_tracker.register_candidate_anomaly(
                experiment_id=cfg.experiment_id,
                detection_sigma=stats["statistical_significance_sigma"],
                p_value=stats["p_value"],
                effect_size=float(np.max(measured_signal) - np.median(measured_signal)),
                effect_units="flux_ratio",
                raw_data_hash=raw_hash,
                falsification_passed=falsification_report["passed_falsification_filters"],
                reproducible=reproducibility_report["is_reproducible"],
            ).to_dict()

        # -----------------------------------------------------
        # Step 8: Cryptographic Provenance Sealing
        # -----------------------------------------------------
        provenance = ProvenanceEngine.generate_provenance_record(
            experiment_config=cfg.to_dict(),
            raw_data_hashes=[raw_hash],
            analysis_parameters={"matched_filter_template": "power_law_lensing", "threshold_sigma": cfg.discovery_threshold_sigma},
            results_summary={
                "sigma": stats["statistical_significance_sigma"],
                "falsification_passed": falsification_report["passed_falsification_filters"],
                "reproducible": reproducibility_report["is_reproducible"],
            },
        )

        # -----------------------------------------------------
        # Step 9: Assemble Final Research Artifacts
        # -----------------------------------------------------
        full_report_data = {
            "experiment_config": cfg.to_dict(),
            "hypothesis": exp_results["hypothesis"],
            "calibration": exp_results["calibration"],
            "digital_twin_comparison": twin_comparison,
            "detection_statistics": stats,
            "matched_filter_results": {
                "snr_peak": mf_results["snr_peak"],
                "best_fit_index": mf_results["best_fit_index"],
            },
            "falsification_report": falsification_report,
            "reproducibility_report": reproducibility_report,
            "anomaly_record": anomaly_record,
            "provenance": provenance,
        }

        # Save processed JSON and markdown report
        self.storage.store_processed_results(
            analysis_id=f"{cfg.experiment_id}_{provenance['master_provenance_hash'][:8]}",
            results_dict=full_report_data,
        )

        report_path = f"data/processed/report_{cfg.experiment_id}.md"
        ResearchReportGenerator.generate_markdown_report(full_report_data, output_path=report_path)

        return full_report_data
