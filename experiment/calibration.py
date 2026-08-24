"""
PORTAL-01
Module 4: Experiment Engine - Calibration & Baseline

Handles system calibration:
1. Loopback zero-point delay calibration (internal propagation latency in cables & electronics)
2. Thermal sensitivity curve calibration
3. Baseline wander compensation
"""

from typing import Dict
import numpy as np
from experiment.instrument_model import BaseTimingInstrument


class CalibrationEngine:
    """
    Measures and tracks instrument calibration baselines and systematic delays.
    """

    def __init__(self, instrument: BaseTimingInstrument):
        self.instrument = instrument
        self.zero_point_delay_s: float = 0.0
        self.delay_uncertainty_s: float = 1e-12
        self.calibrated: bool = False

    def run_zero_loopback_calibration(self, num_calibration_pulses: int = 5000) -> Dict[str, float]:
        """
        Executes a zero-path loopback run (direct cable / reference channel) to establish
        baseline instrumental latency and variance.
        """
        raw_times = self.instrument.acquire_pulse_timestamps(
            num_pulses=num_calibration_pulses,
            expected_interval_s=1e-6,
            temperature_delta_k=0.0,
            injected_anomaly_s=0.0,
        )
        
        # Differences from expected ideal grid
        ideal_grid = np.arange(num_calibration_pulses) * 1e-6
        residuals = raw_times - ideal_grid
        
        self.zero_point_delay_s = float(np.mean(residuals))
        self.delay_uncertainty_s = float(np.std(residuals) / np.sqrt(num_calibration_pulses))
        self.calibrated = True

        return {
            "mean_zero_delay_ps": self.zero_point_delay_s * 1e12,
            "delay_uncertainty_ps": self.delay_uncertainty_s * 1e12,
            "calibrated": self.calibrated,
        }

    def correct_timestamps(self, raw_timestamps: np.ndarray) -> np.ndarray:
        """Subtracts zero-point calibration delay from raw timestamps."""
        if not self.calibrated:
            raise RuntimeError("Instrument must be calibrated before correcting timestamps.")
        return raw_timestamps - self.zero_point_delay_s
