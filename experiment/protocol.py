"""
PORTAL-01
Module 4: Experiment Engine - Acquisition Protocol & Runner

Implements the top-level Experiment Runner for EXP-001 (Timing Correlation Experiment):
1. Runs calibration
2. Executes balanced randomized control trials
3. Performs false positive rejection analysis
4. Compiles final scientific reproducibility report
"""

from typing import Dict, Any, List
import numpy as np
from experiment.hypothesis import create_timing_correlation_hypothesis, FormalHypothesis
from experiment.instrument_model import SyntheticTDCInstrument
from experiment.calibration import CalibrationEngine
from experiment.controls import ControlOrchestrator, TrialType
from experiment.validation import FalsePositiveRejectionEngine
from experiment.reproducibility import ReproducibilityEngine


class Experiment001Runner:
    """
    Executes Experiment 001: High-Precision Dual-Clock Timing Correlation.
    """

    def __init__(self, seed: int = 42):
        self.hypothesis = create_timing_correlation_hypothesis()
        self.instrument_a = SyntheticTDCInstrument(device_id="TDC-NODE-A", seed=seed)
        self.instrument_b = SyntheticTDCInstrument(device_id="TDC-NODE-B", seed=seed + 1)
        self.calibrator_a = CalibrationEngine(self.instrument_a)
        self.calibrator_b = CalibrationEngine(self.instrument_b)
        self.orchestrator = ControlOrchestrator(seed=seed)
        self.falsifier = FalsePositiveRejectionEngine(rejection_threshold_sigma=3.0)

    def run_experiment(
        self,
        num_trials: int = 12,
        pulses_per_trial: int = 1000,
        inject_synthetic_anomaly: bool = False,
        anomaly_delay_ps: float = 12500.0,
    ) -> Dict[str, Any]:
        """
        Executes the full automated experimental protocol.
        """
        # Step 1: Pre-run zero-point calibration
        calib_a = self.calibrator_a.run_zero_loopback_calibration()
        calib_b = self.calibrator_b.run_zero_loopback_calibration()

        # Step 2: Generate balanced trial sequence
        trial_plans = self.orchestrator.generate_balanced_trial_sequence(num_trials=num_trials)

        trial_results = []
        active_effect_sizes = []
        active_uncertainties = []

        baseline_residuals_all = []
        active_residuals_all = []
        unshielded_residuals_all = []
        temp_log = []

        for plan in trial_plans:
            # Temperature variation simulation (+/- 0.05 K)
            dT = np.random.normal(0, 0.02)
            temp_k = plan.temperature_k + dT

            # Injected anomaly only in active trials if requested
            anomaly_s = (anomaly_delay_ps * 1e-12) if (plan.is_active and inject_synthetic_anomaly) else 0.0

            # Acquire timestamps from both nodes
            raw_a = self.instrument_a.acquire_pulse_timestamps(
                num_pulses=pulses_per_trial,
                temperature_delta_k=dT,
                injected_anomaly_s=0.0,
            )
            raw_b = self.instrument_b.acquire_pulse_timestamps(
                num_pulses=pulses_per_trial,
                temperature_delta_k=dT,
                injected_anomaly_s=anomaly_s,
            )

            # Calibrate
            corr_a = self.calibrator_a.correct_timestamps(raw_a)
            corr_b = self.calibrator_b.correct_timestamps(raw_b)

            # Time-of-flight residuals (delta t between node A and node B)
            delta_t_s = corr_b - corr_a
            mean_delta_ps = float(np.mean(delta_t_s) * 1e12)
            std_delta_ps = float(np.std(delta_t_s) * 1e12)

            trial_record = {
                "trial_id": plan.trial_id,
                "trial_type": plan.trial_type.value,
                "mean_delta_ps": mean_delta_ps,
                "std_delta_ps": std_delta_ps,
                "temperature_k": temp_k,
            }
            trial_results.append(trial_record)

            if plan.trial_type == TrialType.BASELINE_CONTROL:
                baseline_residuals_all.extend(delta_t_s)
            elif plan.trial_type == TrialType.SHIELDED_ACTIVE:
                active_residuals_all.extend(delta_t_s)
                active_effect_sizes.append(mean_delta_ps)
                active_uncertainties.append(std_delta_ps / np.sqrt(pulses_per_trial))
                temp_log.extend([temp_k] * len(delta_t_s))
            elif plan.trial_type == TrialType.UNSHIELDED_ACTIVE:
                unshielded_residuals_all.extend(delta_t_s)

        # Step 3: False Positive Analysis
        falsification_report = self.falsifier.analyze_candidate_anomaly(
            active_residuals_s=np.array(active_residuals_all) if active_residuals_all else np.zeros(10),
            baseline_residuals_s=np.array(baseline_residuals_all) if baseline_residuals_all else np.zeros(10),
            temperature_log_k=np.array(temp_log) if temp_log else np.zeros(10),
            unshielded_residuals_s=np.array(unshielded_residuals_all) if unshielded_residuals_all else None,
        )

        # Step 4: Reproducibility Analysis
        reproducibility_report = ReproducibilityEngine.verify_repeatability(
            trial_effect_sizes_ps=active_effect_sizes if active_effect_sizes else [0.0],
            trial_uncertainties_ps=active_uncertainties if active_uncertainties else [1.0],
        )

        return {
            "hypothesis": self.hypothesis.to_dict(),
            "calibration": {"node_a": calib_a, "node_b": calib_b},
            "num_trials_executed": len(trial_results),
            "trial_summary": trial_results,
            "falsification_report": falsification_report,
            "reproducibility_report": reproducibility_report,
        }
