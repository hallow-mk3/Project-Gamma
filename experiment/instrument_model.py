"""
PORTAL-01
Module 4: Experiment Engine - Instrument Models

Defines the hardware/instrument abstraction layer supporting both:
1. Real hardware interfaces (e.g. Time-to-Digital Converters - TDCs, Oscilloscopes, Photodiodes)
2. High-fidelity synthetic instruments with physical hardware characteristics:
   - Jitter, dead-time, quantisation resolution, thermal coefficient
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import numpy as np


class BaseTimingInstrument(ABC):
    """Abstract interface for high-precision timing instruments."""

    @abstractmethod
    def acquire_pulse_timestamps(self, num_pulses: int, expected_interval_s: float) -> np.ndarray:
        """Returns array of measured arrival timestamps in seconds."""
        pass

    @abstractmethod
    def get_instrument_metadata(self) -> Dict[str, Any]:
        pass


class SyntheticTDCInstrument(BaseTimingInstrument):
    """
    Simulates a high-precision Time-to-Digital Converter (TDC) with:
    - Quantization resolution (e.g., 10 picoseconds LSB)
    - RMS timing jitter (e.g., 25 ps)
    - Thermal drift coefficient (ps / Kelvin)
    - Dead time between events
    """

    def __init__(
        self,
        device_id: str = "TDC-X1000",
        lsb_resolution_ps: float = 10.0,
        jitter_rms_ps: float = 25.0,
        thermal_drift_ps_per_k: float = 2.0,
        seed: int = 42,
    ):
        self.device_id = device_id
        self.lsb_resolution_s = lsb_resolution_ps * 1e-12
        self.jitter_rms_s = jitter_rms_ps * 1e-12
        self.thermal_drift_s_per_k = thermal_drift_ps_per_k * 1e-12
        self.rng = np.random.default_rng(seed=seed)

    def acquire_pulse_timestamps(
        self,
        num_pulses: int,
        expected_interval_s: float = 1e-6,
        temperature_delta_k: float = 0.0,
        injected_anomaly_s: float = 0.0,
    ) -> np.ndarray:
        """
        Generates simulated physical pulse timestamps including true propagation,
        thermal drift, electronic jitter, quantization, and potential anomalies.
        """
        ideal_times = np.arange(num_pulses) * expected_interval_s
        
        # Physical noise contributions
        jitter = self.rng.normal(loc=0.0, scale=self.jitter_rms_s, size=num_pulses)
        thermal_delay = temperature_delta_k * self.thermal_drift_s_per_k
        
        continuous_times = ideal_times + jitter + thermal_delay + injected_anomaly_s
        
        # Digital quantization to LSB resolution
        quantized_times = np.round(continuous_times / self.lsb_resolution_s) * self.lsb_resolution_s
        return quantized_times

    def get_instrument_metadata(self) -> Dict[str, Any]:
        return {
            "device_id": self.device_id,
            "type": "Synthetic Time-to-Digital Converter",
            "resolution_ps": self.lsb_resolution_s * 1e12,
            "jitter_rms_ps": self.jitter_rms_s * 1e12,
            "thermal_coeff_ps_per_k": self.thermal_drift_s_per_k * 1e12,
        }
