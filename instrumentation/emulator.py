"""
PORTAL-01
Module 5: Instrumentation & DAQ - Hardware Emulators

High-fidelity instrument emulators producing realistic digital signal streams
via the standard BaseSensorDevice interface without physical hardware connected.
"""

import time
import uuid
from typing import Dict, Any, Optional
import numpy as np
from instrumentation.base import BaseSensorDevice, HardwareDeviceInfo, RawDataBatch
from instrumentation.clock import PrecisionClock
from detection.noise import NoiseGenerator


class EmulatedPhotometerDevice(BaseSensorDevice):
    """
    Emulates an ultra-fast photon-counting detector / photometer over a standard DAQ interface.
    """

    def __init__(
        self,
        device_id: str = "EMU-PHOTOMETER-01",
        quantum_eff: float = 0.88,
        thermal_sigma: float = 0.03,
        seed: int = 101,
    ):
        self.device_id = device_id
        self.quantum_eff = quantum_eff
        self.thermal_sigma = thermal_sigma
        self.connected = False
        self.sample_rate_hz = 1000.0
        self.clock = PrecisionClock(clock_id=f"CLK-{device_id}", seed=seed)
        self.noise_gen = NoiseGenerator(random_seed=seed)

    def connect(self) -> bool:
        self.connected = True
        return True

    def disconnect(self) -> None:
        self.connected = False

    def is_connected(self) -> bool:
        return self.connected

    def configure(self, sample_rate_hz: float = 1000.0, trigger_mode: str = "CONTINUOUS", **kwargs) -> bool:
        self.sample_rate_hz = float(sample_rate_hz)
        return True

    def acquire_batch(
        self,
        num_samples: int,
        timeout_s: float = 5.0,
        synthetic_signal_input: Optional[np.ndarray] = None,
    ) -> RawDataBatch:
        if not self.connected:
            raise ConnectionError(f"Device {self.device_id} is not connected.")

        timestamps, _ = self.clock.generate_timestamps(
            num_samples=num_samples, sample_rate_hz=self.sample_rate_hz
        )

        if synthetic_signal_input is not None:
            if len(synthetic_signal_input) != num_samples:
                raise ValueError("Input signal length does not match requested sample count.")
            clean = synthetic_signal_input * self.quantum_eff
        else:
            clean = np.ones(num_samples) * self.quantum_eff

        noise = self.noise_gen.gaussian_white_noise(num_samples, sigma=self.thermal_sigma)
        shot = self.noise_gen.photon_shot_noise(clean, photons_per_unit=25000.0)
        raw_vals = clean + noise + shot

        return RawDataBatch(
            batch_id=str(uuid.uuid4()),
            device_id=self.device_id,
            channel_id=1,
            timestamps_utc_s=timestamps,
            raw_values=raw_vals,
            units="normalized_flux",
            dropped_samples_count=0,
            metadata={"sample_rate_hz": self.sample_rate_hz, "temperature_c": 20.0},
        )

    def get_device_info(self) -> HardwareDeviceInfo:
        return HardwareDeviceInfo(
            device_id=self.device_id,
            manufacturer="PORTAL-01 Instrumentation Lab",
            model="Emulated Precision Photometer",
            serial_number="EMU-PH-2026-X1",
            firmware_version="v2.4.0-sim",
            is_emulated=True,
            capabilities=["CONTINUOUS_SAMPLING", "PHOTON_COUNTING", "PTP_SYNC"],
        )
