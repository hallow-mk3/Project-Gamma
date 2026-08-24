"""
PORTAL-01
Module 10: Advanced Physics & Model Discrimination Engine
"""

from advanced_physics.competing_models import (
    BaseCandidateModel,
    NullStandardModel,
    InstrumentalArtifactModel,
    KnownAstrophysicalLensModel,
    TraversableWormholeModel,
)
from advanced_physics.parameter_inference import ParameterInferenceEngine
from advanced_physics.bayesian_evidence import BayesianEvidenceCalculator
from advanced_physics.model_selection import ModelSelectionEngine

__all__ = [
    "BaseCandidateModel",
    "NullStandardModel",
    "InstrumentalArtifactModel",
    "KnownAstrophysicalLensModel",
    "TraversableWormholeModel",
    "ParameterInferenceEngine",
    "BayesianEvidenceCalculator",
    "ModelSelectionEngine",
]
