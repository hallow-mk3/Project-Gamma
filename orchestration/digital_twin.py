"""
PORTAL-01
Module 6: Research Orchestration - Digital Twin Simulation Engine

Constructs an end-to-end forward simulation of the physical experiment before execution.
Predicts expected sensor output, noise variance, matched filter SNR, and baseline distributions.
"""

from typing import Dict, Any
import numpy as np
from spacetime.shape_function import PowerLawShapeFunction
from spacetime.metric import MorrisThorneMetric
from detection.signatures import GravitationalLensingSignature
from detection.signal_model import SignalModelPipeline
from orchestration.config import ExperimentConfig


class DigitalTwin:
    """
    High-fidelity simulation twin modeling theoretical spacetime physics,
    geometry, instrument responses, and environmental couplings.
    """

    def __init__(self, config: ExperimentConfig):
        self.config = config
        self.r0 = config.parameters.get("throat_radius", 5.0)
        self.shape_func = PowerLawShapeFunction(r0=self.r0, gamma=1.0)
        self.metric = MorrisThorneMetric(shape_function=self.shape_func, c=1.0)
        self.signal_pipeline = SignalModelPipeline(self.metric)

    def predict_expected_observables(self, time_axis: np.ndarray) -> Dict[str, Any]:
        """
        Calculates theoretical baseline expectations for the experiment.
        """
        # 1. Theoretical clean signal
        clean_template = self.signal_pipeline.generate_lensing_template(
            time_stamps=time_axis,
            t0=0.0,
            t_einstein=5.0,
            u0=0.15,
            baseline_flux=1.0,
        )

        # 2. Predicted noise variance in standard conditions
        expected_white_noise_sigma = 0.04
        expected_shot_noise_sigma = float(np.sqrt(np.mean(clean_template) / 25000.0))
        predicted_total_uncertainty = float(np.sqrt(expected_white_noise_sigma ** 2 + expected_shot_noise_sigma ** 2))

        # 3. Predicted Peak SNR for matched filter
        template_ac = clean_template - np.mean(clean_template)
        template_power = float(np.sum(template_ac ** 2))
        predicted_peak_snr = float(np.sqrt(template_power) / predicted_total_uncertainty)

        # 4. Predicted Chi-squared delta
        predicted_delta_chi2 = predicted_peak_snr ** 2
        predicted_sigma_significance = predicted_peak_snr

        return {
            "time_axis": time_axis,
            "predicted_clean_template": clean_template,
            "predicted_uncertainty": predicted_total_uncertainty,
            "predicted_peak_snr": predicted_peak_snr,
            "predicted_delta_chi2": predicted_delta_chi2,
            "predicted_significance_sigma": predicted_sigma_significance,
            "throat_radius_r0": self.r0,
        }

    def compare_prediction_vs_measurement(
        self,
        predicted: Dict[str, Any],
        measured_signal: np.ndarray,
        measured_snr: float,
        measured_sigma: float,
    ) -> Dict[str, Any]:
        """
        Compares digital twin predictions against actual acquired data.
        """
        pred_template = predicted["predicted_clean_template"]
        snr_discrepancy = abs(measured_snr - predicted["predicted_peak_snr"])
        sigma_discrepancy = abs(measured_sigma - predicted["predicted_significance_sigma"])
        
        # Mean absolute error between prediction and observed data
        residual_mae = float(np.mean(np.abs(measured_signal - pred_template)))

        twin_agreement_passed = (snr_discrepancy < 5.0) and (residual_mae < 0.2)

        return {
            "predicted_snr": predicted["predicted_peak_snr"],
            "measured_snr": measured_snr,
            "snr_delta": snr_discrepancy,
            "predicted_sigma": predicted["predicted_significance_sigma"],
            "measured_sigma": measured_sigma,
            "residual_mae": residual_mae,
            "twin_model_agreement": twin_agreement_passed,
        }
