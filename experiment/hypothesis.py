"""
PORTAL-01
Module 4: Experiment Engine - Hypothesis Framework

Formalizes scientific hypotheses with explicit null/alternative definitions,
measurable observables, falsification conditions, and minimum effect sizes.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional


@dataclass
class FormalHypothesis:
    """
    Encapsulates a rigorous scientific hypothesis specification.
    """
    experiment_id: str
    title: str
    h0_null_statement: str
    h1_alternative_statement: str
    observable_name: str
    expected_units: str
    predicted_effect_size: float
    measurement_uncertainty_target: float
    falsification_condition: str
    discovery_threshold_sigma: float = 5.0
    control_criteria: list[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "title": self.title,
            "H0_null": self.h0_null_statement,
            "H1_alternative": self.h1_alternative_statement,
            "observable": f"{self.observable_name} ({self.expected_units})",
            "predicted_effect_size": self.predicted_effect_size,
            "uncertainty_target": self.measurement_uncertainty_target,
            "falsification_condition": self.falsification_condition,
            "discovery_threshold": f"{self.discovery_threshold_sigma} sigma",
            "controls": self.control_criteria,
        }


def create_timing_correlation_hypothesis() -> FormalHypothesis:
    """
    Defines Experiment 001: High-Precision Dual-Clock Timing Correlation Experiment.
    Tests whether correlated pulses across two nodes exhibit non-classical timing advances or delays.
    """
    return FormalHypothesis(
        experiment_id="EXP-001-TIMING",
        title="High-Precision Dual-Clock Timing Correlation Experiment",
        h0_null_statement="Pulse arrival times are fully described by classical flight time, cable delays, thermal drift, and Gaussian clock jitter.",
        h1_alternative_statement="Pulse arrival times exhibit anomalous non-classical timing residuals consistent with an effective metric shortcut.",
        observable_name="Time-of-Flight Residual Delta_t",
        expected_units="nanoseconds (ns)",
        predicted_effect_size=12.5,  # e.g., 12.5 ns anomaly
        measurement_uncertainty_target=0.5,  # 0.5 ns
        falsification_condition="If timing delta is within +/- 3 sigma of classical calibration delay or persists in shielded blind control runs, H1 is falsified.",
        discovery_threshold_sigma=5.0,
        control_criteria=[
            "Zero-path electrical loopback calibration",
            "Thermal chamber isolation (dT < 0.01 K)",
            "Faraday cage RF shielding against EM interference",
            "Optical fiber loopback control line",
            "Randomized interleaved baseline vs active trials",
        ],
    )
