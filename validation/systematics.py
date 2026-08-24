"""
PORTAL-01
Module 7: Scientific Validation & Red-Team - Systematics Engine

Deliberately models and injects complex systematic distortions:
1. Non-linear Sensor Saturation & Photodiode Compression
2. High-Frequency EMI Spurious Modes
3. Linear & Parabolic Thermal Baseline Drift
4. Clock Jitter / Decimation Timing Jumps
"""

from typing import Dict, Any
import numpy as np


class SystematicsEngine:
    """
    Applies realistic instrument imperfections and environmental systematics to signals.
    """

    @staticmethod
    def apply_sensor_saturation(
        stream: np.ndarray, saturation_threshold: float = 1.8, compression_factor: float = 0.5
    ) -> np.ndarray:
        """
        Compresses peaks exceeding photodiode/ADC linear range.
        """
        distorted = stream.copy()
        mask = distorted > saturation_threshold
        distorted[mask] = saturation_threshold + compression_factor * np.tanh(distorted[mask] - saturation_threshold)
        return distorted

    @staticmethod
    def apply_clock_phase_jump(
        stream: np.ndarray, jump_index: int = None, jump_phase_samples: int = 3
    ) -> np.ndarray:
        """
        Simulates sudden clock oscillator cycle slips or dropped timestamp steps.
        """
        if jump_index is None:
            jump_index = len(stream) // 2
        distorted = stream.copy()
        distorted[jump_index:] = np.roll(distorted[jump_index:], jump_phase_samples)
        return distorted

    @staticmethod
    def apply_complex_environmental_distortion(
        stream: np.ndarray,
        thermal_drift_rate: float = 0.05,
        emi_noise_amplitude: float = 0.02,
    ) -> np.ndarray:
        """
        Combines thermal drift with high-frequency electromagnetic pickup.
        """
        length = len(stream)
        t = np.linspace(0, 1, length)
        thermal = thermal_drift_rate * (t ** 2 + 0.3 * np.sin(4.0 * np.pi * t))
        emi = emi_noise_amplitude * np.sin(2.0 * np.pi * 15.0 * t)
        return stream + thermal + emi
