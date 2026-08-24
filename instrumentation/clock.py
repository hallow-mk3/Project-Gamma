"""
PORTAL-01
Module 5: Instrumentation & DAQ - Precision Clock & Time Synchronization

Monitors and models:
1. Timestamp resolution & quantization
2. Allan deviation / clock drift (e.g. rubidium / quartz / GNSS-disciplined oscillators)
3. Inter-node synchronization offsets (PTP IEEE 1588 / White Rabbit)
4. Uncertainty propagation across timestamps
"""

import time
from typing import Dict, Any, Tuple
import numpy as np


class PrecisionClock:
    """
    High-precision laboratory reference clock model with drift tracking and synchronization offsets.
    """

    def __init__(
        self,
        clock_id: str = "REF-CLOCK-RUBIDIUM",
        resolution_ns: float = 0.01,  # 10 picoseconds
        drift_rate_ppm: float = 0.001,  # 1 ppb stability
        seed: int = 42,
    ):
        self.clock_id = clock_id
        self.resolution_s = resolution_ns * 1e-9
        self.drift_rate_ppm = drift_rate_ppm
        self.drift_fraction = drift_rate_ppm * 1e-6
        self.sync_offset_s: float = 0.0
        self.sync_uncertainty_s: float = 1e-11  # 10 ps sync jitter
        self.rng = np.random.default_rng(seed=seed)
        self.epoch_start_s = time.time()

    def synchronize_to_master(self, master_time_s: float, current_local_s: float) -> Dict[str, float]:
        """
        Calculates and applies PTP / White Rabbit synchronization offset.
        """
        measured_offset = master_time_s - current_local_s
        sync_noise = self.rng.normal(0.0, self.sync_uncertainty_s)
        self.sync_offset_s = measured_offset + sync_noise
        return {
            "sync_offset_ns": self.sync_offset_s * 1e9,
            "sync_uncertainty_ps": self.sync_uncertainty_s * 1e12,
            "status": "LOCKED",
        }

    def generate_timestamps(
        self, num_samples: int, sample_rate_hz: float, start_utc_s: float = None
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generates calibrated UTC timestamps with accumulated drift and quantization.
        Returns: (timestamps_utc_s, timestamp_uncertainties_s)
        """
        if start_utc_s is None:
            start_utc_s = self.epoch_start_s

        dt_ideal = 1.0 / sample_rate_hz
        indices = np.arange(num_samples)
        
        # Accumulate linear drift + random walk phase jitter
        time_elapsed = indices * dt_ideal
        linear_drift = time_elapsed * self.drift_fraction
        phase_jitter = self.rng.normal(0.0, self.resolution_s, size=num_samples)

        continuous_times = start_utc_s + self.sync_offset_s + time_elapsed + linear_drift + phase_jitter
        
        # Quantize to clock LSB resolution
        quantized_times = np.round(continuous_times / self.resolution_s) * self.resolution_s
        
        # Uncertainty propagates with elapsed duration
        uncertainties = np.sqrt(self.sync_uncertainty_s ** 2 + self.resolution_s ** 2 + (linear_drift ** 2))

        return quantized_times, uncertainties
