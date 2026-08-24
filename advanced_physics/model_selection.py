"""
PORTAL-01
Module 10: Advanced Physics - Model Registry & Model Selection Engine

Orchestrates multi-model comparison across:
1. Null Standard Model
2. Instrumental Artifact
3. Known Schwarzschild Gravitational Lens
4. Hypothetical Traversable Wormhole

Computes Bayes factors, posterior weights, and issues a formal scientific model verdict.
"""

from typing import Dict, Any, List
import numpy as np
from advanced_physics.competing_models import (
    BaseCandidateModel,
    NullStandardModel,
    InstrumentalArtifactModel,
    KnownAstrophysicalLensModel,
    TraversableWormholeModel,
)
from advanced_physics.parameter_inference import ParameterInferenceEngine
from advanced_physics.bayesian_evidence import BayesianEvidenceCalculator


class ModelSelectionEngine:
    """
    Evaluates observed data against the complete registry of candidate physical models.
    """

    def __init__(self):
        self.models: List[BaseCandidateModel] = [
            NullStandardModel(),
            InstrumentalArtifactModel(),
            KnownAstrophysicalLensModel(),
            TraversableWormholeModel(),
        ]

    def compare_models(
        self,
        time_stamps: np.ndarray,
        observed_data: np.ndarray,
        uncertainties: np.ndarray,
    ) -> Dict[str, Any]:
        """
        Fits all registered candidate models, computes information criteria,
        and determines the most scientifically supported model.
        """
        n = len(observed_data)
        evaluations: List[Dict[str, Any]] = []

        for model in self.models:
            best_params, min_chi2 = ParameterInferenceEngine.fit_model(
                model=model,
                time_stamps=time_stamps,
                observed_data=observed_data,
                uncertainties=uncertainties,
            )

            criteria = BayesianEvidenceCalculator.calculate_criteria(
                chi2=min_chi2,
                num_params=model.num_parameters,
                num_data_points=n,
            )

            evaluations.append({
                "model_id": model.model_id,
                "name": model.name,
                "category": model.category,
                "best_parameters": best_params,
                "chi2": min_chi2,
                "reduced_chi2": criteria["reduced_chi2"],
                "aic": criteria["aic"],
                "aicc": criteria["aicc"],
                "bic": criteria["bic"],
            })

        # Calculate posterior weights across models
        aicc_vals = [e["aicc"] for e in evaluations]
        weights = BayesianEvidenceCalculator.compute_model_posterior_weights(aicc_vals)
        for i, w in enumerate(weights):
            evaluations[i]["posterior_probability_weight"] = float(w)

        # Sort by BIC (lowest BIC is best)
        sorted_models = sorted(evaluations, key=lambda x: x["bic"])
        best_model = sorted_models[0]
        null_model = next(m for m in evaluations if m["category"] == "NULL")

        # Bayes Factor: ln(B_best_null) ~ -0.5 * (BIC_best - BIC_null)
        delta_bic_vs_null = null_model["bic"] - best_model["bic"]

        # Scientific Verdict Formulation
        if best_model["category"] == "NULL" or delta_bic_vs_null < 6.0:
            verdict = "NO EXTRAORDINARY MODEL FAVORED (Consistent with Null Standard Model)"
            conclusion_type = "STANDARD_NULL"
        elif best_model["category"] == "INSTRUMENTAL":
            verdict = f"INSTRUMENTAL ARTIFACT FAVORED (Strong evidence for {best_model['name']}; Delta BIC = {delta_bic_vs_null:.1f})"
            conclusion_type = "INSTRUMENTAL_EXPLANATION"
        elif best_model["category"] == "KNOWN_PHYSICS":
            verdict = f"CONVENTIONAL ASTROPHYSICS FAVORED (Strong evidence for {best_model['name']}; Delta BIC = {delta_bic_vs_null:.1f})"
            conclusion_type = "KNOWN_ASTROPHYSICS"
        else:
            # Hypothetical wormhole model favored over all conventional models
            verdict = (
                f"CONVENTIONAL MODELS INSUFFICIENT. HYPOTHETICAL GEOMETRY FAVORED (Delta BIC = {delta_bic_vs_null:.1f}). "
                "FURTHER INDEPENDENT INVESTIGATION & MULTI-LAB CONFIRMATION REQUIRED."
            )
            conclusion_type = "UNRESOLVED_HYPOTHETICAL_GEOMETRY"

        return {
            "num_models_evaluated": len(evaluations),
            "best_supported_model": best_model["name"],
            "best_model_id": best_model["model_id"],
            "best_model_category": best_model["category"],
            "delta_bic_vs_null": float(delta_bic_vs_null),
            "verdict": verdict,
            "conclusion_type": conclusion_type,
            "all_model_evaluations": sorted_models,
        }
