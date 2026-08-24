"""
PORTAL-01
Module 1: Geometry Engine

This module provides the basic mathematical representation
of points and distances in simulated 3D space.
"""

from dataclasses import dataclass
from math import sqrt


@dataclass
class Point3D:
    """Represents a point in three-dimensional Cartesian space."""

    x: float
    y: float
    z: float

    def distance_to(self, other: "Point3D") -> float:
        """
        Calculate the Euclidean distance between this point
        and another point.
        """

        dx = other.x - self.x
        dy = other.y - self.y
        dz = other.z - self.z

        return sqrt(dx ** 2 + dy ** 2 + dz ** 2)


class Space:
    """Represents the simulated space used by the geometry engine."""

    def __init__(self) -> None:
        self.points: dict[str, Point3D] = {}

    def add_point(self, name: str, point: Point3D) -> None:
        """Add a named point to the simulated space."""

        self.points[name] = point

    def get_point(self, name: str) -> Point3D:
        """Return a point by its name."""

        if name not in self.points:
            raise ValueError(f"Point '{name}' does not exist.")

        return self.points[name]

    def distance_between(self, point_a: str, point_b: str) -> float:
        """
        Calculate the normal Euclidean distance between
        two named points.
        """

        a = self.get_point(point_a)
        b = self.get_point(point_b)

        return a.distance_to(b)