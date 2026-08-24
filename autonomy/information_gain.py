"""
PORTAL-01
Module 11: Autonomous Research - Information Gain & Optimal Experiment Design

Maximizes expected information gain (Kullback-Leibler divergence / Jensen-Shannon distance)
between competing physical models to determine the optimal next experimental configuration.
"""

from typing import Dict, Any, List
import numpy as np
from advanced_physics.competing_models import BaseCandidateModel


class InformationGainOptimizer:
    """
    Optimizes experimental configurations to maximize model discrimination efficiency.
    """

    @staticmethod
    def calculate_model_divergence(
        model_a: BaseCandidateModel,
        model_b: BaseCandidateModel,
        time_stamps: np.ndarray,
        params_a: Dict[str, float],
        params_b: Dict[str, float],
        noise_sigma: float = 0.04,
    ) -> float:
        """
        Calculates expected squared L2 distance normalized by variance:
        D(A, B) = sum((pred_A - pred_B)^2 / sigma^2).
        Higher divergence indicates higher experimental power to differentiate between Model A and Model B.
        """
        sig_a = model_a.evaluate(time_stamps, params_a)
        sig_b = model_b.evaluate(time_stamps, params_b)
        residuals = (sig_a - sig_b) / max(noise_sigma, 1e-6)
        return float(np.sum(residuals ** 2))

    @classmethod
    def select_optimal_sampling_window(
        cls,
        model_a: BaseCandidateModel,
        model_b: BaseCandidateModel,
        candidate_windows: List[tuple[float, float, int]],
        params_a: Dict[str, float],
        params_b: Dict[str, float],
    ) -> tuple[float, float, int, float]:
        """
        Evaluates candidate measurement windows (t_min, t_max, N_samples) to find the one maximizing divergence.
        """
        best_divergence = -1.0
        best_window = candidate_windows[0]

        for w in candidate_windows:
            t_axis = np.linspace(w[0], w[1], w[2])
            div = cls.calculate_model_divergence(model_a, model_b, t_axis, params_a, params_b)
            if div > best_divergence:
                best_divergence = div
                best_window = w

        return best_window[0], best_window[1], best_window[2], best_divergence
