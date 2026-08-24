"""
PORTAL-01
Module 3: Detection Engine - Synthetic Sensors

Models instrument sensor responses, including:
1. Photometric / Optical Sensor (Measuring light flux curves with quantum efficiency and bandwidth)
2. Interferometric / Timing Sensor (Measuring phase and high-precision pulse arrival times)
"""

from typing import Dict
import numpy as np
from detection.noise import NoiseGenerator


class SyntheticPhotometer:
    """
    Models an optical/infrared photometer detecting flux variations (e.g., microlensing light curves).
    """

    def __init__(
        self,
        baseline_flux: float = 1.0,
        quantum_efficiency: float = 0.85,
        thermal_noise_sigma: float = 0.02,
        pink_noise_amplitude: float = 0.01,
        seed: int = 42,
    ):
        self.baseline_flux = float(baseline_flux)
        self.quantum_efficiency = float(quantum_efficiency)
        self.thermal_noise_sigma = float(thermal_noise_sigma)
        self.pink_noise_amplitude = float(pink_noise_amplitude)
        self.noise_gen = NoiseGenerator(random_seed=seed)

    def observe(self, true_magnification: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Simulates the raw detected sensor stream from a true input magnification signal.
        """
        length = len(true_magnification)
        clean_signal = self.baseline_flux * true_magnification * self.quantum_efficiency

        # Noise contributions
        white_noise = self.noise_gen.gaussian_white_noise(length, sigma=self.thermal_noise_sigma)
        shot_noise = self.noise_gen.photon_shot_noise(clean_signal, photons_per_unit=50000.0)
        pink_noise = self.noise_gen.flicker_pink_noise(length, amplitude=self.pink_noise_amplitude)
        drift = self.noise_gen.systematic_drift(length, drift_rate=0.005)

        total_noise = white_noise + shot_noise + pink_noise + drift
        measured_signal = clean_signal + total_noise

        return {
            "clean_signal": clean_signal,
            "measured_signal": measured_signal,
            "total_noise": total_noise,
            "white_noise": white_noise,
            "shot_noise": shot_noise,
            "pink_noise": pink_noise,
        }


class SyntheticTimingDetector:
    """
    Models high-resolution pulse/RF timing sensors (e.g., pulsar timing / coherent clock arrays).
    """

    def __init__(self, timing_jitter_sigma: float = 0.05, seed: int = 42):
        self.jitter_sigma = float(timing_jitter_sigma)
        self.noise_gen = NoiseGenerator(random_seed=seed)

    def observe(self, true_time_residuals: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Observes timing delay/advance signals subject to clock jitter and instrumental delay noise.
        """
        length = len(true_time_residuals)
        noise = self.noise_gen.gaussian_white_noise(length, sigma=self.jitter_sigma)
        measured = true_time_residuals + noise
        return {
            "clean_residuals": true_time_residuals,
            "measured_residuals": measured,
            "jitter_noise": noise,
        }
