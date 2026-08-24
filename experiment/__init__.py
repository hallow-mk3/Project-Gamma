"""
PORTAL-01
Module 4: Experiment Engine
"""

from experiment.hypothesis import FormalHypothesis, create_timing_correlation_hypothesis
from experiment.instrument_model import BaseTimingInstrument, SyntheticTDCInstrument
from experiment.calibration import CalibrationEngine
from experiment.controls import ControlOrchestrator, TrialType, ExperimentalTrialPlan
from experiment.validation import FalsePositiveRejectionEngine
from experiment.reproducibility import ReproducibilityEngine
from experiment.protocol import Experiment001Runner

__all__ = [
    "FormalHypothesis",
    "create_timing_correlation_hypothesis",
    "BaseTimingInstrument",
    "SyntheticTDCInstrument",
    "CalibrationEngine",
    "ControlOrchestrator",
    "TrialType",
    "ExperimentalTrialPlan",
    "FalsePositiveRejectionEngine",
    "ReproducibilityEngine",
    "Experiment001Runner",
]
