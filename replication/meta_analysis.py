"""
PORTAL-01
Module 9: Replication & Multi-Lab - Meta-Analysis Engine

Performs inverse-variance weighted cross-site meta-analysis:
1. Derives combined weighted mean effect size and combined uncertainty
2. Evaluates Cochran's Q test and I^2 heterogeneity metric across sites
3. Determines cross-lab replication consistency (CONSISTENT / INCONSISTENT / INCONCLUSIVE)
"""

import math
from typing import Dict, Any, List
import numpy as np


class MetaAnalysisEngine:
    """
    Combines independent measurements from multiple laboratories into a joint consensus model.
    """

    @staticmethod
    def run_meta_analysis(
        site_effect_sizes: List[float],
        site_uncertainties: List[float],
        site_labels: List[str] = None,
        significance_threshold_sigma: float = 5.0,
    ) -> Dict[str, Any]:
        """
        Executes fixed and random-effects meta-analysis over multi-lab results.
        """
        k = len(site_effect_sizes)
        if k < 2:
            raise ValueError("Meta-analysis requires at least 2 independent laboratory sites.")

        effects = np.asarray(site_effect_sizes, dtype=float)
        sigmas = np.asarray(site_uncertainties, dtype=float)
        weights = 1.0 / (np.maximum(sigmas, 1e-6) ** 2)

        # 1. Inverse-variance weighted pooled effect
        sum_weights = np.sum(weights)
        pooled_effect = float(np.sum(effects * weights) / sum_weights)
        pooled_uncertainty = float(1.0 / np.sqrt(sum_weights))

        # 2. Pooled Z-score and p-value
        z_pooled = abs(pooled_effect) / max(pooled_uncertainty, 1e-12)
        p_pooled = math.erfc(z_pooled / math.sqrt(2.0)) if z_pooled < 37 else 0.0

        # 3. Cochran's Q test for between-site heterogeneity
        cochran_q = float(np.sum(weights * ((effects - pooled_effect) ** 2)))
        dof = k - 1
        i_squared = max(0.0, float(100.0 * (cochran_q - dof) / max(cochran_q, 1e-6)))

        # 4. Replication status determination
        # Consistent if I^2 < 50% (low heterogeneity between labs)
        if i_squared < 40.0:
            if z_pooled >= significance_threshold_sigma:
                status = "CONSISTENT_REPLICATION_DISCOVERY"
                verdict = f"CONSISTENT REPLICATION (Pooled Z = {z_pooled:.2f} sigma >= {significance_threshold_sigma} sigma, I^2 = {i_squared:.1f}%)"
            else:
                status = "CONSISTENT_NULL_BASELINE"
                verdict = f"CONSISTENT NULL RESULT (Both sites observe no anomalous deviation; Pooled Z = {z_pooled:.2f} sigma, I^2 = {i_squared:.1f}%)"
        elif i_squared >= 75.0:
            status = "INCONSISTENT_DISCREPANCY"
            verdict = f"INCONSISTENT RESULTS (High inter-site discrepancy; I^2 = {i_squared:.1f}% > 75%, Cochran Q = {cochran_q:.2f})"
        else:
            status = "INCONCLUSIVE_VARIANCE"
            verdict = f"INCONCLUSIVE (Moderate inter-site variance; I^2 = {i_squared:.1f}%)"

        return {
            "num_sites": k,
            "site_labels": site_labels if site_labels else [f"Site_{i+1}" for i in range(k)],
            "individual_effects": list(effects),
            "individual_uncertainties": list(sigmas),
            "pooled_effect": pooled_effect,
            "pooled_uncertainty": pooled_uncertainty,
            "pooled_z_score_sigma": z_pooled,
            "pooled_p_value": p_pooled,
            "cochran_q": cochran_q,
            "i_squared_heterogeneity_pct": i_squared,
            "replication_status": status,
            "verdict": verdict,
        }
