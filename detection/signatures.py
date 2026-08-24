"""
PORTAL-01
Module 3: Detection Engine - Theoretical Signatures

Calculates observable theoretical signatures produced by a Morris-Thorne wormhole:
1. Gravitational Microlensing: Deflection angle alpha(b) and magnification profile A(u)
   - Microlensing by a wormhole typically exhibits distinct features compared to standard Schwarzschild point masses,
     including negative effective mass or characteristic double-peak / ring magnification curves.
2. Frequency Shift / Redshift Signature:
   - Spectral line shift z = (nu_emitted - nu_observed) / nu_observed induced by gravitational potential / redshift function Phi(r).
3. Transit Delay Anomaly (Time-of-Flight delta t):
   - Anomalous pulse advance or delay across line-of-sight.
"""

from typing import Tuple
import numpy as np
from spacetime.metric import MorrisThorneMetric


class GravitationalLensingSignature:
    """
    Computes theoretical gravitational microlensing magnification and light deflection
    profiles caused by the wormhole throat geometry.
    """

    def __init__(self, metric: MorrisThorneMetric):
        self.metric = metric
        self.r0 = metric.r0

    def deflection_angle(self, impact_parameter_b: float | np.ndarray) -> float | np.ndarray:
        """
        Computes the deflection angle alpha(b) for a light ray passing at impact parameter b > r0.
        For an Ellis/Morris-Thorne wormhole with b(r) = r0^2 / r:
        alpha(b) ~ - (pi / 2) * (r0 / b)^2  (repulsive / divergent lensing effect characteristic of negative mass / exotic matter)
        """
        b = np.asarray(impact_parameter_b, dtype=float)
        b_safe = np.maximum(b, self.r0 * 1.001)
        # Standard first-order approximation for Ellis/Morris-Thorne wormhole:
        alpha = - (np.pi / 2.0) * ((self.r0 / b_safe) ** 2)
        return alpha

    def magnification_profile(
        self, impact_parameter_trajectory: np.ndarray, einstein_radius_scale: float = 1.0
    ) -> np.ndarray:
        """
        Calculates total magnification A(t) along an impact parameter trajectory u(t) = b(t) / r_scale.
        For wormhole microlensing, magnification A(u) = (u^2 + 2) / (u * sqrt(u^2 + 4)) + throat perturbation.
        """
        u = np.asarray(impact_parameter_trajectory, dtype=float) / max(einstein_radius_scale, 1e-5)
        u_abs = np.maximum(np.abs(u), 1e-4)
        
        # Standard point-source point-lens (PSPL) core
        a_pspl = (u_abs ** 2 + 2.0) / (u_abs * np.sqrt(u_abs ** 2 + 4.0))
        
        # Throat caustic perturbation (characteristic spike/dip near closest approach u -> 0)
        throat_ratio = (self.r0 / (einstein_radius_scale * u_abs)) ** 2
        throat_perturbation = 0.5 * np.exp(-u_abs) * np.tanh(throat_ratio)

        return a_pspl + throat_perturbation


class SpectralRedshiftSignature:
    """
    Calculates gravitational redshift/blueshift signatures across radial coordinate paths.
    """

    def __init__(self, metric: MorrisThorneMetric):
        self.metric = metric

    def redshift_factor(self, r_emission: float | np.ndarray) -> float | np.ndarray:
        """
        Gravitational redshift z = e^(-Phi(r)) - 1.
        For Phi(r) = 0 (zero-tidal force), z = 0 (pure geometric transit).
        For non-zero potential wells, returns fractional frequency shift.
        """
        r = np.asarray(r_emission, dtype=float)
        phi_val = self.metric.phi(r)
        return np.exp(-phi_val) - 1.0


class TransitTimingSignature:
    """
    Computes time-of-flight anomaly signatures (pulse arrival delays / advances).
    """

    def __init__(self, metric: MorrisThorneMetric, c: float = 1.0):
        self.metric = metric
        self.c = float(c)

    def timing_residual_profile(
        self, normal_travel_times: np.ndarray, throat_embedded_length: float
    ) -> np.ndarray:
        """
        Calculates timing delta = t_expected_normal - t_observed_wormhole.
        """
        # Time across metric throat for each path
        t_wormhole = (throat_embedded_length + 2.0 * self.metric.r0) / self.c
        residuals = np.maximum(0.0, normal_travel_times - t_wormhole)
        return residuals
