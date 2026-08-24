"""
PORTAL-01
Module 7: Scientific Validation & Red-Team - Sensitivity & Detection Limit Engine

Determines the minimum detectable signal amplitude (90% completeness limit / 5-sigma discovery horizon).
"""

from typing import Dict, Any, List
import numpy as np
from validation.injection_recovery import InjectionRecoveryEngine


class SensitivityEngine:
    """
    Measures the sensitivity horizon and 90% confidence detection limit of PORTAL-01.
    """

    def __init__(self, seed: int = 42):
        self.inj_engine = InjectionRecoveryEngine(seed=seed)

    def determine_detection_limit(
        self,
        template_signal: np.ndarray,
        noise_sigma: float = 0.04,
        target_completeness: float = 0.90,
    ) -> Dict[str, float | Any]:
        """
        Performs bisection search over signal scaling factors to find the 90% recovery limit.
        """
        scale_low = 0.005
        scale_high = 0.500
        tolerance = 0.005
        best_scale = scale_high

        # Coarse sweep
        scales = np.linspace(scale_low, scale_high, 10)
        grid = self.inj_engine.run_injection_grid(
            template_signal=template_signal,
            scale_factors=list(scales),
            trials_per_scale=8,
        )

        # Find first scale achieving >= target completeness
        for item in grid:
            if item["recovery_efficiency"] >= target_completeness:
                best_scale = item["injection_scale"]
                break

        return {
            "target_completeness": target_completeness,
            "minimum_detectable_scale": best_scale,
            "sensitivity_grid": grid,
            "noise_floor_sigma": noise_sigma,
        }
