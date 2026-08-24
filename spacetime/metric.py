"""
PORTAL-01
Module 2: Spacetime Engine - Metric Components

Implements the Morris-Thorne static spherically symmetric traversable wormhole metric:
ds^2 = -e^(2*Phi(r)) * c^2 * dt^2 + (1 - b(r)/r)^(-1) * dr^2 + r^2 * (dtheta^2 + sin^2(theta)*dphi^2)

For simplicity and standard zero-tidal-force traversal, the default redshift function is Phi(r) = 0.
"""

from typing import Optional, Callable
import numpy as np
from spacetime.shape_function import BaseShapeFunction, PowerLawShapeFunction


# Speed of light in SI units (m/s), or normalized to c=1 for geometric units
C_LIGHT = 299792458.0


class MorrisThorneMetric:
    """
    Morris-Thorne wormhole metric calculator.
    Supports arbitrary shape functions b(r) and redshift functions Phi(r).
    """

    def __init__(
        self,
        shape_function: BaseShapeFunction,
        redshift_func: Optional[Callable[[float | np.ndarray], float | np.ndarray]] = None,
        redshift_prime_func: Optional[Callable[[float | np.ndarray], float | np.ndarray]] = None,
        c: float = 1.0,
    ):
        """
        :param shape_function: An instance of BaseShapeFunction.
        :param redshift_func: Phi(r). Defaults to 0 (zero-tidal-force wormhole).
        :param redshift_prime_func: dPhi/dr. Defaults to 0.
        :param c: Speed of light (default = 1.0 for geometric units).
        """
        self.shape = shape_function
        self.r0 = shape_function.r0
        self.c = float(c)
        self.phi = redshift_func if redshift_func is not None else (lambda r: np.zeros_like(r) if isinstance(r, np.ndarray) else 0.0)
        self.phi_prime = redshift_prime_func if redshift_prime_func is not None else (lambda r: np.zeros_like(r) if isinstance(r, np.ndarray) else 0.0)

    def g_tt(self, r: float | np.ndarray) -> float | np.ndarray:
        """Metric component g_tt = -e^(2*Phi(r)) * c^2."""
        return -np.exp(2.0 * self.phi(r)) * (self.c ** 2)

    def g_rr(self, r: float | np.ndarray) -> float | np.ndarray:
        """
        Metric component g_rr = (1 - b(r)/r)^(-1).
        Approaches infinity at the throat r = r0 (coordinate singularity, not physical).
        """
        b_val = self.shape.b(r)
        denom = 1.0 - (b_val / r)
        # Avoid division by zero at exact throat in discrete array evaluations
        if isinstance(denom, np.ndarray):
            denom = np.where(np.abs(denom) < 1e-12, 1e-12, denom)
        elif abs(denom) < 1e-12:
            denom = 1e-12
        return 1.0 / denom

    def g_thetatheta(self, r: float | np.ndarray) -> float | np.ndarray:
        """Metric component g_theta_theta = r^2."""
        return r ** 2

    def g_phiphi(self, r: float | np.ndarray, theta: float | np.ndarray = np.pi / 2) -> float | np.ndarray:
        """Metric component g_phi_phi = r^2 * sin^2(theta)."""
        return (r ** 2) * (np.sin(theta) ** 2)

    def proper_radial_distance_integrand(self, r: float | np.ndarray) -> float | np.ndarray:
        """
        Integrand for proper radial distance dl = +- dr / sqrt(1 - b(r)/r).
        l(r) = int_{r0}^r dr / sqrt(1 - b(r')/r').
        """
        b_val = self.shape.b(r)
        factor = 1.0 - (b_val / r)
        factor = np.maximum(factor, 0.0)
        denom = np.sqrt(factor)
        if isinstance(denom, np.ndarray):
            denom = np.where(denom < 1e-12, 1e-12, denom)
        elif denom < 1e-12:
            denom = 1e-12
        return 1.0 / denom

    def line_element_squared(
        self,
        r: float,
        dt: float,
        dr: float,
        dtheta: float = 0.0,
        dphi: float = 0.0,
        theta: float = np.pi / 2,
    ) -> float:
        """Calculate ds^2 for given coordinate differentials."""
        return (
            self.g_tt(r) * (dt ** 2)
            + self.g_rr(r) * (dr ** 2)
            + self.g_thetatheta(r) * (dtheta ** 2)
            + self.g_phiphi(r, theta) * (dphi ** 2)
        )
