"""
PORTAL-01
Module 3: Detection Engine - Detection Algorithms

Implements detection algorithms for extracting weak signatures from noisy sensor data:
1. Matched Filter (Optimal linear filter maximizing SNR in colored/white Gaussian noise)
2. Normalized Cross-Correlation Template Bank Filter
3. Chi-squared goodness-of-fit difference test
"""

from typing import Dict, Tuple
import numpy as np


class MatchedFilterDetector:
    """
    Implements optimal matched filtering to detect known template waveforms within noise.
    SNR = (d | h) / sqrt(h | h)
    where (a | b) is the inner product.
    """

    def __init__(self):
        pass

    def run_matched_filter(
        self,
        measured_signal: np.ndarray,
        template_signal: np.ndarray,
        noise_std: float = 1.0,
    ) -> Dict[str, float | np.ndarray]:
        """
        Executes matched filtering over time shifts between measured data and the candidate template.
        """
        data = np.asarray(measured_signal, dtype=float)
        template = np.asarray(template_signal, dtype=float)
        
        # Zero-mean AC components for correlation
        d_zero = data - np.mean(data)
        h_zero = template - np.mean(template)
        
        # Template norm / variance
        template_power = np.sum(h_zero ** 2)
        if template_power < 1e-12:
            return {"snr_peak": 0.0, "time_lag_index": 0, "snr_series": np.zeros_like(data)}

        # Full cross-correlation via convolution in frequency domain
        correlation = np.correlate(d_zero, h_zero, mode="same")
        
        # SNR time series: corr / (sigma * sqrt(template_power))
        snr_series = correlation / (max(noise_std, 1e-6) * np.sqrt(template_power))
        
        peak_idx = int(np.argmax(np.abs(snr_series)))
        snr_peak = float(snr_series[peak_idx])

        return {
            "snr_peak": snr_peak,
            "best_fit_index": peak_idx,
            "snr_series": snr_series,
        }
