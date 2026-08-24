"""
PORTAL-01
Module 3: Detection Engine - Statistics & Hypothesis Testing

Evaluates statistical significance of detection events:
1. Chi-Square / Reduced Chi-Square goodness-of-fit under H0 (null) and H1 (wormhole template)
2. Delta Chi-Square (Likelihood Ratio Test statistic): Delta chi^2 = chi^2_H0 - chi^2_H1
3. Statistical Significance (Sigma level / p-value)
4. False Alarm Probability (FAP) estimation
"""

import math
from typing import Dict
import numpy as np


class StatisticalEvaluator:
    """
    Computes statistical significance metrics for distinguishing genuine signatures from noise fluctuations.
    """

    @staticmethod
    def compute_chi_squared(observed: np.ndarray, model: np.ndarray, uncertainties: np.ndarray) -> float:
        """
        Computes Chi-Square statistic: sum((observed - model)^2 / uncertainty^2).
        """
        sigma_safe = np.maximum(uncertainties, 1e-6)
        residuals = (observed - model) / sigma_safe
        return float(np.sum(residuals ** 2))

    @staticmethod
    def evaluate_detection(
        observed: np.ndarray,
        template: np.ndarray,
        uncertainties: np.ndarray,
        detection_threshold_sigma: float = 5.0,
    ) -> Dict[str, float | bool | str]:
        """
        Evaluates H0 vs H1 hypothesis.
        - H0 model: Flat baseline mean(observed)
        - H1 model: Fitted template
        """
        n_points = len(observed)
        baseline_h0 = np.full(n_points, np.median(observed))
        
        chi2_h0 = StatisticalEvaluator.compute_chi_squared(observed, baseline_h0, uncertainties)
        chi2_h1 = StatisticalEvaluator.compute_chi_squared(observed, template, uncertainties)

        delta_chi2 = max(0.0, chi2_h0 - chi2_h1)
        
        # Approximate significance: Z ~ sqrt(delta_chi2) for 1 degree of freedom test
        z_score_sigma = math.sqrt(delta_chi2)
        
        # Two-tailed p-value using complementary error function approximation
        p_value = math.erfc(z_score_sigma / math.sqrt(2.0)) if z_score_sigma < 37 else 0.0

        is_significant_detection = z_score_sigma >= detection_threshold_sigma

        dof_h0 = max(1, n_points - 1)
        dof_h1 = max(1, n_points - 3)
        reduced_chi2_h0 = chi2_h0 / dof_h0
        reduced_chi2_h1 = chi2_h1 / dof_h1

        return {
            "chi2_null_h0": chi2_h0,
            "reduced_chi2_null": reduced_chi2_h0,
            "chi2_wormhole_h1": chi2_h1,
            "reduced_chi2_wormhole": reduced_chi2_h1,
            "delta_chi2": delta_chi2,
            "statistical_significance_sigma": z_score_sigma,
            "p_value": p_value,
            "threshold_sigma": detection_threshold_sigma,
            "is_significant_detection": is_significant_detection,
            "verdict": (
                f"CONFIRMED DETECTION ({z_score_sigma:.2f} sigma >= {detection_threshold_sigma} sigma, p = {p_value:.3e})"
                if is_significant_detection
                else f"NO SIGNIFICANT DETECTION ({z_score_sigma:.2f} sigma < {detection_threshold_sigma} sigma - consistent with noise)"
            ),
        }
