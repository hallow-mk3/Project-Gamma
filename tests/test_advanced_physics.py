"""
Unit tests for PORTAL-01 Advanced Physics & Model Discrimination Engine (Layer 10).
"""

import math
import numpy as np
import pytest
from advanced_physics.competing_models import (
    NullStandardModel,
    InstrumentalArtifactModel,
    KnownAstrophysicalLensModel,
    TraversableWormholeModel,
)
from advanced_physics.parameter_inference import ParameterInferenceEngine
from advanced_physics.bayesian_evidence import BayesianEvidenceCalculator
from advanced_physics.model_selection import ModelSelectionEngine


def test_competing_models_evaluation():
    t = np.linspace(-10, 10, 100)
    m0 = NullStandardModel()
    m1 = InstrumentalArtifactModel()
    m2 = KnownAstrophysicalLensModel()
    m3 = TraversableWormholeModel()

    eval0 = m0.evaluate(t, m0.default_parameters())
    eval1 = m1.evaluate(t, m1.default_parameters())
    eval2 = m2.evaluate(t, m2.default_parameters())
    eval3 = m3.evaluate(t, m3.default_parameters())

    assert len(eval0) == 100
    assert len(eval1) == 100
    assert np.max(eval2) > 1.0  # PSPL magnification peak
    assert np.max(eval3) > 1.0


def test_bayesian_evidence_calculator():
    crit = BayesianEvidenceCalculator.calculate_criteria(chi2=100.0, num_params=3, num_data_points=200)
    assert "aic" in crit
    assert "bic" in crit
    assert crit["bic"] > crit["aic"]  # BIC penalizes parameters more heavily for N=200

    weights = BayesianEvidenceCalculator.compute_model_posterior_weights([100.0, 110.0, 150.0])
    assert math.isclose(np.sum(weights), 1.0)
    assert weights[0] > weights[1] > weights[2]


def test_model_selection_on_null_data():
    t = np.linspace(-10, 10, 100)
    null_data = np.ones(100) + np.random.normal(0, 0.02, 100)
    unc = np.full(100, 0.02)

    engine = ModelSelectionEngine()
    results = engine.compare_models(time_stamps=t, observed_data=null_data, uncertainties=unc)

    assert results["num_models_evaluated"] == 4
    # On flat noise, null model should be favored
    assert results["conclusion_type"] == "STANDARD_NULL"
    assert "Consistent with Null Standard Model" in results["verdict"]


def test_model_selection_on_wormhole_profile():
    t = np.linspace(-10, 10, 100)
    wh_model = TraversableWormholeModel()
    clean_signal = wh_model.evaluate(t, wh_model.default_parameters())
    noisy_signal = clean_signal + np.random.normal(0, 0.01, 100)
    unc = np.full(100, 0.01)

    engine = ModelSelectionEngine()
    results = engine.compare_models(time_stamps=t, observed_data=noisy_signal, uncertainties=unc)

    assert results["num_models_evaluated"] == 4
    assert results["best_model_id"] in ["MODEL_3_WORMHOLE", "MODEL_2_SCHWARZSCHILD"]
    assert results["delta_bic_vs_null"] > 10.0  # Strongly favored over flat null
