"""
Unit tests for PORTAL-01 Detection Engine.
"""

import math
import numpy as np
import pytest
from spacetime.shape_function import PowerLawShapeFunction
from spacetime.metric import MorrisThorneMetric
from detection.signatures import GravitationalLensingSignature, SpectralRedshiftSignature
from detection.noise import NoiseGenerator
from detection.sensors import SyntheticPhotometer, SyntheticTimingDetector
from detection.signal_model import SignalModelPipeline
from detection.detection import MatchedFilterDetector
from detection.statistics import StatisticalEvaluator


def test_gravitational_lensing_signature():
    r0 = 2.0
    shape = PowerLawShapeFunction(r0=r0, gamma=1.0)
    metric = MorrisThorneMetric(shape_function=shape)
    lens = GravitationalLensingSignature(metric)

    # Deflection angle is negative (divergent)
    alpha = lens.deflection_angle(impact_parameter_b=5.0)
    assert alpha < 0.0

    # Magnification profile is positive and > 1 near center
    mag = lens.magnification_profile(np.array([0.1, 1.0, 5.0]), einstein_radius_scale=1.0)
    assert len(mag) == 3
    assert mag[0] > mag[1] > mag[2]


def test_noise_generator():
    gen = NoiseGenerator(random_seed=123)
    white = gen.gaussian_white_noise(1000, sigma=0.1)
    assert len(white) == 1000
    assert abs(np.mean(white)) < 0.05
    assert abs(np.std(white) - 0.1) < 0.02

    pink = gen.flicker_pink_noise(1000, amplitude=0.05)
    assert len(pink) == 1000


def test_synthetic_photometer():
    photometer = SyntheticPhotometer(baseline_flux=1.0, thermal_noise_sigma=0.01, seed=42)
    clean_signal = np.ones(100) * 1.5
    obs = photometer.observe(clean_signal)
    assert "clean_signal" in obs
    assert "measured_signal" in obs
    assert len(obs["measured_signal"]) == 100


def test_matched_filter_detector():
    detector = MatchedFilterDetector()
    t = np.linspace(-5, 5, 200)
    template = np.exp(-t ** 2)  # Gaussian peak template
    
    # Inject signal into noise
    noise = np.random.normal(0, 0.1, size=len(t))
    data = template + noise

    res = detector.run_matched_filter(measured_signal=data, template_signal=template, noise_std=0.1)
    assert res["snr_peak"] > 5.0
    assert abs(res["best_fit_index"] - 100) < 5


def test_statistical_evaluator():
    t = np.linspace(-5, 5, 200)
    template = 2.0 * np.exp(-t ** 2)
    noise = np.random.normal(0, 0.05, size=len(t))
    data = template + noise
    uncertainties = np.full(len(t), 0.05)

    stats = StatisticalEvaluator.evaluate_detection(
        observed=data,
        template=template,
        uncertainties=uncertainties,
        detection_threshold_sigma=5.0,
    )
    assert stats["is_significant_detection"] is True
    assert stats["statistical_significance_sigma"] > 5.0
    assert stats["p_value"] < 1e-5
