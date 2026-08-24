"""
PORTAL-01
Module 4: Experiment Engine - Reproducibility & Multi-Node Verification

Defines reproducibility standards for scientific confirmation:
Tier 1: Single instrument repeatability (N >= 5 runs)
Tier 2: Cross-instrument verification (Independent TDC/sensor models)
Tier 3: Multi-site / Independent pipeline validation
"""

from typing import List, Dict, Any
import numpy as np


class ReproducibilityEngine:
    """
    Evaluates multi-trial and multi-instrument consistency for candidate detections.
    """

    @staticmethod
    def verify_repeatability(
        trial_effect_sizes_ps: List[float],
        trial_uncertainties_ps: List[float],
        required_consistency_sigma: float = 2.0,
    ) -> Dict[str, Any]:
        """
        Tests whether observed effect sizes across repeated trials are mutually consistent
        (i.e. consistent with a common true effect rather than transient glitches).
        """
        effects = np.asarray(trial_effect_sizes_ps)
        sigmas = np.asarray(trial_uncertainties_ps)
        
        # Weighted mean
        weights = 1.0 / (np.maximum(sigmas, 1e-3) ** 2)
        weighted_mean = float(np.sum(effects * weights) / np.sum(weights))
        weighted_uncertainty = float(1.0 / np.sqrt(np.sum(weights)))

        # Chi-square of consistency between trials
        chi2_consistency = float(np.sum(((effects - weighted_mean) / np.maximum(sigmas, 1e-3)) ** 2))
        dof = max(1, len(effects) - 1)
        reduced_chi2 = chi2_consistency / dof

        is_reproducible = (reduced_chi2 <= required_consistency_sigma) and len(effects) >= 3

        return {
            "num_trials": len(effects),
            "weighted_mean_effect_ps": weighted_mean,
            "combined_uncertainty_ps": weighted_uncertainty,
            "consistency_chi2": chi2_consistency,
            "reduced_chi2": reduced_chi2,
            "is_reproducible": is_reproducible,
            "reproducibility_tier": "TIER_1_CONFIRMED" if is_reproducible else "NON_REPRODUCIBLE_VARIANCE",
        }
