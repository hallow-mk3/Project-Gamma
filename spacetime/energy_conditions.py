"""
PORTAL-01
Module 2: Spacetime Engine - Energy Conditions

Evaluates classical energy conditions (Null Energy Condition - NEC, Weak Energy Condition - WEC)
from the Einstein Field Equations G_uv = (8 * pi * G / c^4) * T_uv for the Morris-Thorne metric.

Key results from Morris & Thorne (1988):
- Energy density rho(r) = (1 / (8 * pi * G)) * (b'(r) / r^2)
- Radial tension tau(r) = -p_r(r) = (1 / (8 * pi * G)) * [ (b(r)/r^3) - 2*(1 - b(r)/r) * (Phi'(r)/r) ]
- Tangential pressure p_t(r) = (r / 2) * [ (rho * c^2 - p_r) * Phi' + p_r' ] + p_r

At the throat (r = r0):
rho * c^2 + p_r = (c^4 / (8 * pi * G)) * [ (b'(r0) - 1) / r0^2 ]
Since the flare-out condition requires b'(r0) <= 1, (rho * c^2 + p_r) < 0 at the throat,
violating the Null Energy Condition (NEC) and implying exotic matter requirements.
"""

from typing import Optional
import numpy as np
from spacetime.shape_function import BaseShapeFunction
from spacetime.metric import MorrisThorneMetric


# Gravitational constant G and speed of light c in SI (or geometric units if G=1, c=1)
G_CONST = 6.67430e-11
C_LIGHT = 299792458.0


class EnergyConditionEvaluator:
    """
    Evaluates stress-energy tensor components and energy conditions for a given Morris-Thorne wormhole.
    """

    def __init__(self, metric: MorrisThorneMetric, G: float = 1.0, c: float = 1.0):
        """
        :param metric: MorrisThorneMetric instance.
        :param G: Gravitational constant (default = 1.0 for geometric units).
        :param c: Speed of light (default = 1.0 for geometric units).
        """
        self.metric = metric
        self.shape = metric.shape
        self.r0 = metric.r0
        self.G = float(G)
        self.c = float(c)
        self.kappa = (8.0 * np.pi * self.G) / (self.c ** 4)

    def energy_density(self, r: float | np.ndarray) -> float | np.ndarray:
        """
        Energy density rho(r) * c^2 in energy units per volume.
        rho(r) * c^2 = (c^4 / (8*pi*G)) * (b'(r) / r^2).
        """
        bp = self.shape.b_prime(r)
        return (bp / (r ** 2)) / self.kappa

    def radial_pressure(self, r: float | np.ndarray) -> float | np.ndarray:
        """
        Radial pressure p_r(r) = -tau(r).
        p_r(r) = -(1 / kappa) * [ (b(r) / r^3) - 2 * (1 - b(r)/r) * (Phi'(r) / r) ].
        """
        b_val = self.shape.b(r)
        phi_p = self.metric.phi_prime(r)
        term1 = b_val / (r ** 3)
        term2 = 2.0 * (1.0 - (b_val / r)) * (phi_p / r)
        return -(term1 - term2) / self.kappa

    def null_energy_condition_scalar(self, r: float | np.ndarray) -> float | np.ndarray:
        """
        Evaluates NEC: rho * c^2 + p_r.
        If NEC < 0, the Null Energy Condition is violated (requires exotic matter).
        """
        rho_c2 = self.energy_density(r)
        pr = self.radial_pressure(r)
        return rho_c2 + pr

    def evaluate_throat_state(self) -> dict[str, float | bool | str]:
        """
        Analyzes the energy conditions specifically at the throat r = r0.
        """
        r0 = self.r0
        nec_val = float(self.null_energy_condition_scalar(r0))
        rho_val = float(self.energy_density(r0))
        pr_val = float(self.radial_pressure(r0))
        bp_throat = float(self.shape.b_prime(r0))

        nec_violated = nec_val < 0.0
        exotic_matter_required = nec_violated

        return {
            "r0": r0,
            "b_prime_at_r0": bp_throat,
            "energy_density_at_r0": rho_val,
            "radial_pressure_at_r0": pr_val,
            "nec_value_at_r0": nec_val,
            "nec_violated": nec_violated,
            "exotic_matter_required": exotic_matter_required,
            "explanation": (
                f"At the throat (r0 = {r0:.2f}), b'(r0) = {bp_throat:.4f} <= 1 satisfies flare-out, "
                f"which results in NEC scalar = {nec_val:.4e} < 0. "
                "Traversable Morris-Thorne wormhole throats mathematically require exotic matter (negative energy density/tension)."
            ),
        }
