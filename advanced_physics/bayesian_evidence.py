"""
PORTAL-01
Module 10: Advanced Physics - Bayesian Evidence & Information Criteria

Calculates formal model selection metrics:
1. Akaike Information Criterion (AIC): AIC = chi^2 + 2*k
2. Bayesian Information Criterion (BIC): BIC = chi^2 + k*ln(N)
3. Corrected AIC (AICc): AICc = AIC + (2k^2 + 2k) / (N - k - 1)
4. Bayes Factor / Odds Ratio approximation: ln(B_10) ~ -0.5 * Delta_BIC
5. Akaike Model Probabilities / Posterior Model Weights w_i
"""

import math
from typing import Dict, Any, List
import numpy as np


class BayesianEvidenceCalculator:
    """
    Computes statistical information criteria and Bayesian evidence ratios for model selection.
    """

    @staticmethod
    def calculate_criteria(chi2: float, num_params: int, num_data_points: int) -> Dict[str, float]:
        """
        Calculates AIC, AICc, and BIC for a single fitted model.
        """
        k = num_params
        n = num_data_points

        # AIC = chi^2 + 2*k
        aic = chi2 + 2.0 * k

        # AICc (for finite samples)
        denom = max(1, n - k - 1)
        aicc = aic + (2.0 * (k ** 2) + 2.0 * k) / denom

        # BIC = chi^2 + k * ln(N)
        bic = chi2 + k * math.log(max(n, 2))

        # Reduced chi-square
        dof = max(1, n - k)
        reduced_chi2 = chi2 / dof

        return {
            "chi2": chi2,
            "reduced_chi2": reduced_chi2,
            "aic": aic,
            "aicc": aicc,
            "bic": bic,
            "num_parameters": k,
            "num_points": n,
        }

    @staticmethod
    def compute_model_posterior_weights(aicc_values: List[float]) -> np.ndarray:
        """
        Calculates normalized Akaike weights w_i = exp(-0.5 * Delta_AICc) / sum(exp(-0.5 * Delta_AICc)).
        """
        aicc_arr = np.asarray(aicc_values)
        delta_aicc = aicc_arr - np.min(aicc_arr)
        raw_weights = np.exp(-0.5 * np.minimum(delta_aicc, 50.0))
        return raw_weights / np.sum(raw_weights)
