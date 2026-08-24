"""
PORTAL-01
Module 3: Detection Engine - Noise Models

Simulates realistic experimental noise sources affecting detector systems:
1. Gaussian White Noise (Thermal / Johnson-Nyquist noise)
2. Poisson Noise (Photon shot noise in photometers/interferometers)
3. 1/f Pink Noise (Low-frequency detector flicker / drift)
4. Systematic Calibration Drift (Baseline wander)
"""

import numpy as np


class NoiseGenerator:
    """
    Generates synthetic stochastic and systematic noise components for sensor streams.
    """

    def __init__(self, random_seed: int = 42):
        self.rng = np.random.default_rng(seed=random_seed)

    def gaussian_white_noise(self, length: int, sigma: float = 0.05) -> np.ndarray:
        """Thermal / Gaussian random noise with zero mean and standard deviation sigma."""
        return self.rng.normal(loc=0.0, scale=sigma, size=length)

    def photon_shot_noise(self, signal: np.ndarray, photons_per_unit: float = 10000.0) -> np.ndarray:
        """
        Shot noise following Poisson statistics: Var = Mean.
        sigma_shot = sqrt(Signal * photons_per_unit) / photons_per_unit
        """
        scaled_counts = np.maximum(signal * photons_per_unit, 0.0)
        poisson_counts = self.rng.poisson(lam=scaled_counts)
        noisy_signal = poisson_counts / photons_per_unit
        return noisy_signal - signal

    def flicker_pink_noise(self, length: int, amplitude: float = 0.02) -> np.ndarray:
        """
        Generates 1/f pink noise using spectral filtering of white noise in Fourier space.
        """
        white = self.rng.normal(loc=0.0, scale=1.0, size=length)
        fft_white = np.fft.rfft(white)
        frequencies = np.fft.rfftfreq(length)
        frequencies[0] = 1e-6  # Avoid division by zero at DC component
        
        # 1/sqrt(f) filter for power spectrum ~ 1/f
        pink_filter = 1.0 / np.sqrt(frequencies)
        fft_pink = fft_white * pink_filter
        pink = np.fft.irfft(fft_pink, n=length)
        
        # Normalize and scale
        pink = (pink - np.mean(pink)) / (np.std(pink) + 1e-12)
        return pink * amplitude

    def systematic_drift(self, length: int, drift_rate: float = 0.01) -> np.ndarray:
        """Polynomial baseline drift representing thermal expansion or instrument aging."""
        t = np.linspace(0, 1, length)
        return drift_rate * (t ** 2 + 0.5 * np.sin(2.0 * np.pi * t))
