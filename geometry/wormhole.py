"""
PORTAL-01
Module 1: Geometry Engine

Hypothetical wormhole geometry model.

This module does not simulate a physically proven or buildable
wormhole. It provides a simplified mathematical shortcut model
for comparing normal-space travel with a hypothetical connection
between two points.
"""

from dataclasses import dataclass


@dataclass
class Wormhole:
    """Represents a simplified hypothetical shortcut through space."""

    entrance: str
    exit: str
    throat_length: float

    def shortcut_distance(self) -> float:
        """Return the hypothetical distance through the wormhole."""

        if self.throat_length <= 0:
            raise ValueError("Wormhole throat length must be greater than zero.")

        return self.throat_length

    def distance_reduction(
        self,
        normal_distance: float,
    ) -> float:
        """
        Calculate how much shorter the hypothetical wormhole path
        is compared with normal-space travel.
        """

        shortcut = self.shortcut_distance()
        reduction = normal_distance - shortcut

        return max(reduction, 0.0)

    def reduction_percentage(
        self,
        normal_distance: float,
    ) -> float:
        """
        Calculate the percentage reduction in travel distance.
        """

        if normal_distance <= 0:
            raise ValueError("Normal distance must be greater than zero.")

        reduction = self.distance_reduction(normal_distance)

        return (reduction / normal_distance) * 100