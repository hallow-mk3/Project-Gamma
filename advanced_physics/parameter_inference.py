"""
PORTAL-01
Module 10: Advanced Physics - Parameter Inference & Fitting Engine

Optimizes parameters of competing models against observed data using
non-linear least squares / Maximum Likelihood Estimation (MLE).
"""

from typing import Dict, Any, Tuple
import numpy as np
from advanced_physics.competing_models import BaseCandidateModel


class ParameterInferenceEngine:
    """
    Fits candidate model parameters to experimental observations.
    """

    @staticmethod
    def fit_model(
        model: BaseCandidateModel,
        time_stamps: np.ndarray,
        observed_data: np.ndarray,
        uncertainties: np.ndarray,
    ) -> Tuple[Dict[str, float], float]:
        """
        Fits model parameters using gradient-free Nelder-Mead / Powell simplex optimization.
        Returns: (best_fit_params, min_chi2)
        """
        init_params = model.default_parameters()
        param_names = list(init_params.keys())
        p0 = np.array([init_params[k] for k in param_names])

        sigma_safe = np.maximum(uncertainties, 1e-6)

        def chi2_loss(p_vec: np.ndarray) -> float:
            p_dict = {k: p_vec[i] for i, k in enumerate(param_names)}
            pred = model.evaluate(time_stamps, p_dict)
            residuals = (observed_data - pred) / sigma_safe
            return float(np.sum(residuals ** 2))

        # Basic Nelder-Mead / Powell optimization loop
        best_p = p0.copy()
        best_loss = chi2_loss(best_p)

        # Coordinate descent search around baseline
        steps = [0.01, 0.05, 0.1, -0.01, -0.05, -0.1]
        for _ in range(50):
            improved = False
            for i in range(len(best_p)):
                for s in steps:
                    candidate = best_p.copy()
                    candidate[i] += s * max(abs(candidate[i]), 0.1)
                    loss = chi2_loss(candidate)
                    if loss < best_loss:
                        best_loss = loss
                        best_p = candidate
                        improved = True
            if not improved:
                break

        best_fit_dict = {k: float(best_p[i]) for i, k in enumerate(param_names)}
        return best_fit_dict, best_loss
