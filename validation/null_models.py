"""
PORTAL-01
Module 7: Scientific Validation & Red-Team - Null Models

Generates parameterized conventional and instrumental background physics models:
1. Pure Instrumental Thermal Gaussian + Shot Noise
2. Colored 1/f Flicker Drift & Baseline Breathing
3. Radio Frequency (RF) / Electromagnetic Pulse Interference (EMI)
4. Non-linear Instrument Sensor Saturation & ADC clipping
"""

from typing import Dict, Any, List
import numpy as np
from detection.noise import NoiseGenerator


class NullModelEngine:
    """
    Generates realistic conventional physics and instrumental artifact baselines.
    """

    def __init__(self, seed: int = 42):
        self.noise_gen = NoiseGenerator(random_seed=seed)
        self.rng = np.random.default_rng(seed=seed)

    def generate_pure_instrumental_null(
        self, length: int, thermal_sigma: float = 0.04, baseline_flux: float = 1.0
    ) -> np.ndarray:
        """Standard Gaussian white + Poisson shot noise null baseline."""
        white = self.noise_gen.gaussian_white_noise(length, sigma=thermal_sigma)
        clean = np.full(length, baseline_flux)
        shot = self.noise_gen.photon_shot_noise(clean, photons_per_unit=25000.0)
        return clean + white + shot

    def generate_emi_burst_artifact(
        self, length: int, burst_amplitude: float = 0.3, burst_width: float = 10.0
    ) -> np.ndarray:
        """Simulates an external RF/EMI burst that could mimic a lensing peak."""
        t = np.linspace(-length / 2, length / 2, length)
        # Asymmetric Lorentzian/Gaussian spike mimicking external interference
        burst = burst_amplitude / (1.0 + ((t - 2.0) / burst_width) ** 2)
        # Ringing oscillations characteristic of EMI filter resonance
        ringing = 0.2 * burst_amplitude * np.sin(2.0 * np.pi * 0.1 * t) * np.exp(-abs(t) / 15.0)
        baseline = self.generate_pure_instrumental_null(length)
        return baseline + burst + ringing

    def generate_thermal_expansion_drift(
        self, length: int, drift_rate: float = 0.15
    ) -> np.ndarray:
        """Simulates non-linear thermal baseline wander due to HVAC cycles."""
        t = np.linspace(0, 4.0 * np.pi, length)
        diurnal_cycle = drift_rate * np.sin(t) + (drift_rate * 0.3) * (t / (4.0 * np.pi))
        return self.generate_pure_instrumental_null(length) + diurnal_cycle
