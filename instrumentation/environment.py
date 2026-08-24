"""
PORTAL-01
Module 5: Instrumentation & DAQ - Environmental Monitoring

Monitors and logs confounding laboratory variables:
1. Ambient Temperature (thermocouples / PT100 sensors)
2. Mechanical Vibration (seismic / piezoelectric accelerometers)
3. Electromagnetic Interference (EM Field strength probe)
4. Laboratory Atmospheric Pressure
"""

from dataclasses import dataclass
from typing import Dict, Any
import numpy as np


@dataclass
class EnvironmentalSnapshot:
    """Snapshot of ambient physical conditions during an experimental trial."""
    timestamp_utc_s: float
    temperature_c: float
    temperature_stability_std: float
    vibration_rms_g: float
    em_field_strength_v_per_m: float
    atmospheric_pressure_hpa: float
    is_chamber_shielded: bool


class EnvironmentalMonitor:
    """
    Logs and verifies environmental constraints during acquisition.
    """

    def __init__(
        self,
        nominal_temp_c: float = 20.0,
        temp_drift_std: float = 0.005,
        nominal_em_v_m: float = 0.05,
        seed: int = 42,
    ):
        self.nominal_temp = nominal_temp_c
        self.temp_std = temp_drift_std
        self.nominal_em = nominal_em_v_m
        self.rng = np.random.default_rng(seed=seed)

    def capture_snapshot(
        self, current_time_s: float, shielded: bool = True
    ) -> EnvironmentalSnapshot:
        """
        Takes an environmental snapshot.
        """
        temp_c = self.nominal_temp + self.rng.normal(0.0, self.temp_std)
        vib_g = max(0.0001, self.rng.normal(0.001, 0.0002))
        
        # EM field drops significantly when inside Faraday chamber
        em_field = (self.nominal_em * 0.01) if shielded else (self.nominal_em + self.rng.normal(0.1, 0.02))

        return EnvironmentalSnapshot(
            timestamp_utc_s=current_time_s,
            temperature_c=temp_c,
            temperature_stability_std=self.temp_std,
            vibration_rms_g=vib_g,
            em_field_strength_v_per_m=em_field,
            atmospheric_pressure_hpa=1013.25 + self.rng.normal(0.0, 0.1),
            is_chamber_shielded=shielded,
        )
