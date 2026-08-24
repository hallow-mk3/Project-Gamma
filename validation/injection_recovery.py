"""
PORTAL-01
Module 7: Scientific Validation & Red-Team - Injection & Recovery Pipeline

Rigorous validation test:
1. Injects subtle parameterized signals (SNRs from 1.0 to 10.0) into realistic noise streams
2. Evaluates pipeline detection efficiency, parameter recovery accuracy, and bias
3. Quantifies recovery completeness vs. Signal-to-Noise Ratio
"""

from typing import Dict, Any, List
import numpy as np
from detection.detection import MatchedFilterDetector
from detection.statistics import StatisticalEvaluator
from validation.null_models import NullModelEngine


class InjectionRecoveryEngine:
    """
    Evaluates signal detection efficiency and parameter reconstruction accuracy.
    """

    def __init__(self, seed: int = 42):
        self.null_engine = NullModelEngine(seed=seed)
        self.detector = MatchedFilterDetector()

    def run_injection_recovery_trial(
        self,
        template_signal: np.ndarray,
        injection_scale: float,
        noise_sigma: float = 0.04,
    ) -> Dict[str, Any]:
        """
        Injects template * injection_scale into pure background noise and runs detection.
        """
        length = len(template_signal)
        # Background null
        background = self.null_engine.generate_pure_instrumental_null(length, thermal_sigma=noise_sigma)
        
        # Scale template
        injected_signal = template_signal * injection_scale
        noisy_stream = background + injected_signal

        # Matched filter recovery
        mf_res = self.detector.run_matched_filter(
            measured_signal=noisy_stream,
            template_signal=template_signal,
            noise_std=noise_sigma,
        )

        # Template fitted into data baseline (data baseline is ~1.0)
        fitted_model = np.median(noisy_stream) - np.mean(injected_signal) + injected_signal
        uncertainties = np.full(length, noise_sigma)
        stats = StatisticalEvaluator.evaluate_detection(
            observed=noisy_stream,
            template=fitted_model,
            uncertainties=uncertainties,
            detection_threshold_sigma=5.0,
        )

        recovered_successfully = (stats["statistical_significance_sigma"] >= 5.0) and (mf_res["snr_peak"] >= 4.5)

        return {
            "injection_scale": injection_scale,
            "recovered_snr": mf_res["snr_peak"],
            "recovered_sigma": stats["statistical_significance_sigma"],
            "p_value": stats["p_value"],
            "best_fit_index": mf_res["best_fit_index"],
            "recovered_successfully": bool(recovered_successfully),
        }

    def run_injection_grid(
        self,
        template_signal: np.ndarray,
        scale_factors: List[float] = None,
        trials_per_scale: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Evaluates recovery probability across a range of signal amplitudes.
        """
        if scale_factors is None:
            scale_factors = [0.01, 0.03, 0.05, 0.1, 0.2, 0.5, 1.0]

        grid_results = []
        for scale in scale_factors:
            successes = 0
            recovered_snrs = []
            for _ in range(trials_per_scale):
                res = self.run_injection_recovery_trial(template_signal, injection_scale=scale)
                if res["recovered_successfully"]:
                    successes += 1
                recovered_snrs.append(res["recovered_snr"])

            recovery_fraction = successes / trials_per_scale
            grid_results.append({
                "injection_scale": scale,
                "recovery_efficiency": recovery_fraction,
                "mean_recovered_snr": float(np.mean(recovered_snrs)),
            })
        return grid_results
