"""
PORTAL-01
Module 7: Scientific Validation & Red-Team - Monte Carlo False-Alarm Rate Engine

Runs high-throughput Monte Carlo simulations of thousands of pure null/background trials
to empirically measure the False Positive Rate (FPR), False Alarm Probability (FAP),
and verify the empirical background distribution against the theoretical 5-sigma Gaussian tail.
"""

from typing import Dict, Any, List
import numpy as np
from detection.detection import MatchedFilterDetector
from validation.null_models import NullModelEngine


class MonteCarloNullEngine:
    """
    Executes large-scale Monte Carlo null runs to calibrate empirical background tails.
    """

    def __init__(self, seed: int = 42):
        self.null_engine = NullModelEngine(seed=seed)
        self.detector = MatchedFilterDetector()

    def run_monte_carlo_campaign(
        self,
        template_signal: np.ndarray,
        num_null_iterations: int = 1000,
        noise_sigma: float = 0.04,
        threshold_sigma: float = 5.0,
    ) -> Dict[str, Any]:
        """
        Executes N pure null trials and records peak SNR distribution.
        """
        length = len(template_signal)
        peak_snrs = np.zeros(num_null_iterations)
        false_positives = 0

        for i in range(num_null_iterations):
            # Generate pure instrumental background
            null_stream = self.null_engine.generate_pure_instrumental_null(
                length=length, thermal_sigma=noise_sigma
            )
            
            res = self.detector.run_matched_filter(
                measured_signal=null_stream,
                template_signal=template_signal,
                noise_std=noise_sigma,
            )
            
            snr = res["snr_peak"]
            peak_snrs[i] = snr
            if abs(snr) >= threshold_sigma:
                false_positives += 1

        empirical_fap = false_positives / num_null_iterations
        mean_snr = float(np.mean(peak_snrs))
        max_snr = float(np.max(peak_snrs))
        std_snr = float(np.std(peak_snrs))

        return {
            "num_iterations": num_null_iterations,
            "false_positives_count": false_positives,
            "empirical_false_alarm_rate": empirical_fap,
            "mean_background_snr": mean_snr,
            "max_background_snr": max_snr,
            "std_background_snr": std_snr,
            "is_background_gaussian": bool(abs(mean_snr) < 0.5 and abs(std_snr - 1.0) < 0.3),
        }
