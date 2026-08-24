"""
PORTAL-01
Module 3: Detection Engine - Signal & Hypothesis Models

Formulates statistical hypotheses:
- Null Hypothesis (H0): Data consists only of background/instrumental noise and flat baseline (no wormhole).
- Alternative Hypothesis (H1): Data contains a genuine spacetime wormhole signature superimposed on noise.
"""

from dataclasses import dataclass
from typing import Optional
import numpy as np
from spacetime.metric import MorrisThorneMetric
from detection.signatures import GravitationalLensingSignature


@dataclass
class ObservationTimeSeries:
    """Represents a continuous sensor observation time series."""
    time_stamps: np.ndarray
    measured_data: np.ndarray
    uncertainties: np.ndarray
    true_signal: Optional[np.ndarray] = None


class SignalModelPipeline:
    """
    Generates parameterized expected templates for hypothesis evaluation.
    """

    def __init__(self, metric: MorrisThorneMetric):
        self.metric = metric
        self.lensing_sig = GravitationalLensingSignature(metric)

    def generate_lensing_template(
        self,
        time_stamps: np.ndarray,
        t0: float = 0.0,
        t_einstein: float = 10.0,
        u0: float = 0.2,
        baseline_flux: float = 1.0,
    ) -> np.ndarray:
        """
        Generates expected wormhole microlensing flux template given trajectory parameters:
        u(t) = sqrt(u0^2 + ((t - t0) / t_einstein)^2)
        """
        tau = (time_stamps - t0) / max(t_einstein, 1e-4)
        u_t = np.sqrt(u0 ** 2 + tau ** 2)
        mag = self.lensing_sig.magnification_profile(u_t, einstein_radius_scale=1.0)
        return baseline_flux * mag
