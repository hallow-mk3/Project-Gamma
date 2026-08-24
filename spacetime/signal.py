"""
PORTAL-01
Module 2: Spacetime Engine - Signal Propagation

Simulates signal (light / photon null geodesic) propagation through:
1. Normal flat Minkowski space: dt_flat = d_flat / c
2. Morris-Thorne curved throat:
   For radial null geodesics (ds^2 = 0 with dtheta=dphi=0):
   -e^(2*Phi(r)) * c^2 * dt^2 + (1 - b(r)/r)^(-1) * dr^2 = 0
   dt = +- (1 / c) * e^(-Phi(r)) * (1 - b(r)/r)^(-1/2) * dr

   Proper radial distance: dl = (1 - b(r)/r)^(-1/2) * dr
"""

from typing import Tuple
import numpy as np
from spacetime.metric import MorrisThorneMetric


class SignalSimulator:
    """
    Simulates and compares signal travel times between flat Minkowski space
    and through a Morris-Thorne wormhole metric.
    """

    def __init__(self, metric: MorrisThorneMetric, c: float = 1.0):
        self.metric = metric
        self.c = float(c)

    def proper_distance_integral(
        self, r_start: float, r_end: float, num_steps: int = 10000
    ) -> float:
        """
        Integrates proper radial distance dl = dr / sqrt(1 - b(r)/r) between r_start and r_end (r >= r0).
        """
        r_min = min(r_start, r_end)
        r_max = max(r_start, r_end)
        if r_min < self.metric.r0:
            raise ValueError(f"Radial coordinate cannot be inside throat r0={self.metric.r0}")

        # Use numerical trapezoidal quadrature with endpoint offset to avoid division by zero at r0
        r_vals = np.linspace(r_min + 1e-7, r_max, num_steps)
        integrand = self.metric.proper_radial_distance_integrand(r_vals)
        return float(np.trapezoid(integrand, r_vals))

    def wormhole_traversal_time(
        self,
        r_entrance_dist: float,
        r_exit_dist: float,
        throat_embedded_length: float = 0.0,
        num_steps: int = 10000,
    ) -> float:
        """
        Computes coordinate transit time dt for a radial null ray entering at r = r_entrance_dist,
        reaching the throat r0, traversing any designated throat region / junction, and exiting at r = r_exit_dist.

        dt = (1/c) * int_{r0}^{r_entrance} e^(-Phi(r)) / sqrt(1 - b(r)/r) dr
           + (1/c) * int_{r0}^{r_exit} e^(-Phi(r)) / sqrt(1 - b(r)/r) dr
           + (throat_embedded_length / c)
        """
        r0 = self.metric.r0
        if r_entrance_dist < r0 or r_exit_dist < r0:
            raise ValueError(f"Distances must be >= throat radius r0 ({r0})")

        # Ingoing leg from r_entrance to r0
        r_in = np.linspace(r0 + 1e-7, r_entrance_dist, num_steps)
        integrand_in = np.exp(-self.metric.phi(r_in)) * self.metric.proper_radial_distance_integrand(r_in)
        dt_in = np.trapezoid(integrand_in, r_in) / self.c

        # Outgoing leg from r0 to r_exit
        r_out = np.linspace(r0 + 1e-7, r_exit_dist, num_steps)
        integrand_out = np.exp(-self.metric.phi(r_out)) * self.metric.proper_radial_distance_integrand(r_out)
        dt_out = np.trapezoid(integrand_out, r_out) / self.c

        dt_throat = throat_embedded_length / self.c

        return float(dt_in + dt_out + dt_throat)

    def compare_signal_transit(
        self,
        normal_distance: float,
        r_entrance_boundary: float = 10.0,
        r_exit_boundary: float = 10.0,
        throat_embedded_length: float = 0.0,
    ) -> dict[str, float]:
        """
        Compares normal Minkowski signal travel time vs. wormhole signal travel time.
        """
        t_normal = normal_distance / self.c
        t_wormhole = self.wormhole_traversal_time(
            r_entrance_dist=r_entrance_boundary,
            r_exit_dist=r_exit_boundary,
            throat_embedded_length=throat_embedded_length,
        )

        time_saved = t_normal - t_wormhole
        speedup_factor = (t_normal / t_wormhole) if t_wormhole > 0 else float("inf")

        return {
            "normal_distance": normal_distance,
            "t_normal_space": t_normal,
            "t_wormhole_space": t_wormhole,
            "time_saved": time_saved,
            "speedup_factor": speedup_factor,
        }
