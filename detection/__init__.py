"""
PORTAL-01
Module 3: Detection Engine
"""

from detection.signatures import (
    GravitationalLensingSignature,
    SpectralRedshiftSignature,
    TransitTimingSignature,
)
from detection.noise import NoiseGenerator
from detection.sensors import SyntheticPhotometer, SyntheticTimingDetector
from detection.signal_model import SignalModelPipeline, ObservationTimeSeries
from detection.detection import MatchedFilterDetector
from detection.statistics import StatisticalEvaluator

__all__ = [
    "GravitationalLensingSignature",
    "SpectralRedshiftSignature",
    "TransitTimingSignature",
    "NoiseGenerator",
    "SyntheticPhotometer",
    "SyntheticTimingDetector",
    "SignalModelPipeline",
    "ObservationTimeSeries",
    "MatchedFilterDetector",
    "StatisticalEvaluator",
]
