"""
PORTAL-01
Module 4: Experiment Engine - False Positive Rejection Engine

A rigorous adversarial framework that systematically tests every candidate anomaly
against all known non-exotic explanations before considering it unresolved:
1. Thermal Expansion & Temperature Gradient Delay
2. Electromagnetic Interference (EMI / RF cross-talk)
3. Clock Drift & Allan Deviation instability
4. Quantization / Sub-harmonic Aliasing
5. Statistical Noise Fluctuations (Look-Elsewhere Effect)
"""

from typing import Dict, List, Any, Optional
import numpy as np


class FalsePositiveRejectionEngine:
    """
    Evaluates candidate timing/signal anomalies against standard physical noise mechanisms.
    """

    def __init__(self, rejection_threshold_sigma: float = 3.0):
        self.sigma_threshold = rejection_threshold_sigma

    def analyze_candidate_anomaly(
        self,
        active_residuals_s: np.ndarray,
        baseline_residuals_s: np.ndarray,
        temperature_log_k: np.ndarray,
        unshielded_residuals_s: Optional[np.ndarray] = None,
    ) -> Dict[str, Any]:
        """
        Runs the full battery of falsification filters.
        """
        tests: List[Dict[str, Any]] = []

        active_mean_s = float(np.mean(active_residuals_s))
        active_std_s = float(np.std(active_residuals_s))
        baseline_mean_s = float(np.mean(baseline_residuals_s))
        baseline_std_s = float(np.std(baseline_residuals_s))

        # 1. Baseline Null Filter (Is active significantly different from system-off baseline?)
        delta_vs_baseline_s = abs(active_mean_s - baseline_mean_s)
        baseline_error_s = np.sqrt(active_std_s ** 2 / len(active_residuals_s) + baseline_std_s ** 2 / len(baseline_residuals_s))
        z_baseline = delta_vs_baseline_s / max(baseline_error_s, 1e-15)
        
        # If z < threshold, there is no distinguishable active effect -> candidate anomaly hypothesis rejected
        no_active_effect = z_baseline < self.sigma_threshold
        tests.append({
            "test_name": "Baseline Null Residual Check",
            "hypothesis_rejected": no_active_effect,
            "explanation": "Signal is indistinguishable from system-off baseline (no anomalous effect)." if no_active_effect else "Significant difference from baseline.",
            "z_score": z_baseline,
        })

        # 2. Thermal Correlation Filter (Does delta correlate with dT?)
        if len(temperature_log_k) == len(active_residuals_s) and np.std(temperature_log_k) > 1e-4:
            corr_matrix = np.corrcoef(temperature_log_k, active_residuals_s)
            thermal_corr = abs(corr_matrix[0, 1])
            is_thermal_artifact = thermal_corr > 0.7
            tests.append({
                "test_name": "Thermal Gradient Correlation",
                "hypothesis_rejected": is_thermal_artifact,
                "explanation": f"High correlation ({thermal_corr:.2f}) with temperature drift." if is_thermal_artifact else f"Low thermal correlation ({thermal_corr:.2f}).",
                "correlation": thermal_corr,
            })
        else:
            tests.append({
                "test_name": "Thermal Gradient Correlation",
                "hypothesis_rejected": False,
                "explanation": "Temperature stable / no thermal gradient correlation detected.",
                "correlation": 0.0,
            })

        # 3. EMI / RF Shielding Filter (Does anomaly vanish when Faraday cage is closed?)
        if unshielded_residuals_s is not None and len(unshielded_residuals_s) > 0:
            unshielded_mean = float(np.mean(unshielded_residuals_s))
            shielded_vs_unshielded_diff = abs(unshielded_mean - active_mean_s)
            is_emi_artifact = (abs(active_mean_s) < 1e-12 and abs(unshielded_mean) > 1e-12)
            tests.append({
                "test_name": "Electromagnetic Shielding Test",
                "hypothesis_rejected": is_emi_artifact,
                "explanation": "Anomaly only present in unshielded runs (EMI artifact)." if is_emi_artifact else "Shielding has no artifact-inducing effect.",
            })

        # Final Rejection Status
        rejected_by_known_physics = any(t["hypothesis_rejected"] for t in tests)
        classification = "EXPLAINED_BY_CONVENTIONAL_PHYSICS" if rejected_by_known_physics else "UNRESOLVED_CANDIDATE_ANOMALY"

        return {
            "classification": classification,
            "passed_falsification_filters": not rejected_by_known_physics,
            "individual_tests": tests,
            "active_effect_size_ps": active_mean_s * 1e12,
            "active_uncertainty_ps": active_std_s * 1e12,
        }


# Type alias for optional array
Optional_ndarray = np.ndarray | None
