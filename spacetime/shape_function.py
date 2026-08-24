"""
PORTAL-01
Module 2: Spacetime Engine - Shape Functions

Defines shape functions b(r) for static spherically symmetric traversable wormholes.
Implements the boundary and geometric conditions:
1. Throat condition: b(r0) = r0
2. Asymptotic flatness: b(r)/r -> 0 as r -> inf
3. Traversability / Non-singularity: 1 - b(r)/r > 0 for r > r0
4. Flare-out condition: b'(r0) <= 1 (and (b - b' r)/b^2 > 0 at throat)
"""

from abc import ABC, abstractmethod
import numpy as np


class BaseShapeFunction(ABC):
    """Abstract base class for wormhole shape functions b(r)."""

    def __init__(self, r0: float):
        if r0 <= 0:
            raise ValueError(f"Throat radius r0 must be positive, got {r0}")
        self.r0 = float(r0)

    @abstractmethod
    def b(self, r: float | np.ndarray) -> float | np.ndarray:
        """Evaluate the shape function b(r)."""
        pass

    @abstractmethod
    def b_prime(self, r: float | np.ndarray) -> float | np.ndarray:
        """Evaluate the radial derivative db/dr = b'(r)."""
        pass

    def flare_out_value(self, r: float | np.ndarray) -> float | np.ndarray:
        """
        Evaluate the flare-out condition quantity: (b(r) - r * b'(r)) / (2 * b(r)^2).
        For the wormhole throat to flare outward into asymptotically flat space,
        we require (b - r * b') / b^2 > 0 (or at the throat, b'(r0) < 1).
        """
        b_val = self.b(r)
        bp_val = self.b_prime(r)
        return (b_val - r * bp_val) / (2.0 * (b_val ** 2))

    def validate_conditions(self, test_r_max: float = 100.0, num_points: int = 1000) -> dict[str, bool]:
        """
        Validates mathematical traversability conditions for the shape function.
        """
        r_vals = np.linspace(self.r0, max(self.r0 * 10, test_r_max), num_points)
        
        # 1. Throat condition: b(r0) == r0
        throat_match = np.isclose(self.b(self.r0), self.r0, atol=1e-7)
        
        # 2. Metric validity: 1 - b(r)/r > 0 for r > r0 (and 0 at r0)
        r_outside = r_vals[1:]
        b_outside = self.b(r_outside)
        ratio_outside = b_outside / r_outside
        metric_valid = np.all(ratio_outside < 1.0 + 1e-7)
        
        # 3. Flare-out at throat: b'(r0) <= 1
        throat_flare_out = self.b_prime(self.r0) <= 1.0 + 1e-7
        
        # 4. Asymptotic flatness: b(r)/r -> 0 as r -> large
        r_far = self.r0 * 1000.0
        asymptotic_flatness = (self.b(r_far) / r_far) < 0.05

        return {
            "throat_condition": bool(throat_match),
            "metric_regularity": bool(metric_valid),
            "flare_out_condition": bool(throat_flare_out),
            "asymptotic_flatness": bool(asymptotic_flatness),
            "all_passed": bool(throat_match and metric_valid and throat_flare_out and asymptotic_flatness),
        }


class PowerLawShapeFunction(BaseShapeFunction):
    """
    Standard Morris-Thorne power-law shape function:
    b(r) = r0 * (r0 / r)^gamma

    For gamma = 1: b(r) = r0^2 / r (classic Ellis-Bronnikov / Morris-Thorne example).
    Requires gamma > 0 for asymptotic flatness.
    """

    def __init__(self, r0: float, gamma: float = 1.0):
        super().__init__(r0)
        if gamma <= 0:
            raise ValueError(f"Exponent gamma must be positive for asymptotic flatness, got {gamma}")
        self.gamma = float(gamma)

    def b(self, r: float | np.ndarray) -> float | np.ndarray:
        return self.r0 * (self.r0 / r) ** self.gamma

    def b_prime(self, r: float | np.ndarray) -> float | np.ndarray:
        return -self.gamma * (self.r0 / r) ** (self.gamma + 1)


class ExponentialShapeFunction(BaseShapeFunction):
    """
    Exponentially decaying shape function:
    b(r) = r0 * exp(-lambda_param * (r - r0) / r0)
    """

    def __init__(self, r0: float, lambda_param: float = 1.0):
        super().__init__(r0)
        if lambda_param <= 0:
            raise ValueError(f"Decay parameter lambda_param must be positive, got {lambda_param}")
        self.lambda_param = float(lambda_param)

    def b(self, r: float | np.ndarray) -> float | np.ndarray:
        return self.r0 * np.exp(-self.lambda_param * (r - self.r0) / self.r0)

    def b_prime(self, r: float | np.ndarray) -> float | np.ndarray:
        return -self.lambda_param * np.exp(-self.lambda_param * (r - self.r0) / self.r0)
