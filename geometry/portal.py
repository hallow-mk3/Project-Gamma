"""
PORTAL-01
Module 1: Geometry Engine

Portal coordinate system.

Provides vector mathematics and a local coordinate frame that can
translate points between normal Cartesian space and portal space.
"""

from dataclasses import dataclass
from math import sqrt


@dataclass
class Vector3D:
    """Represents a vector in three-dimensional Cartesian space."""

    x: float
    y: float
    z: float

    def magnitude(self) -> float:
        """Return the magnitude of the vector."""

        return sqrt(
            self.x ** 2 +
            self.y ** 2 +
            self.z ** 2
        )

    def normalized(self) -> "Vector3D":
        """Return a normalized copy of the vector."""

        magnitude = self.magnitude()

        if magnitude == 0:
            raise ValueError("Cannot normalize a zero-length vector.")

        return Vector3D(
            self.x / magnitude,
            self.y / magnitude,
            self.z / magnitude,
        )

    def dot(self, other: "Vector3D") -> float:
        """Return the dot product with another vector."""

        return (
            self.x * other.x +
            self.y * other.y +
            self.z * other.z
        )

    def cross(self, other: "Vector3D") -> "Vector3D":
        """Return the cross product with another vector."""

        return Vector3D(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def __add__(self, other: "Vector3D") -> "Vector3D":
        """Add two vectors."""

        return Vector3D(
            self.x + other.x,
            self.y + other.y,
            self.z + other.z,
        )

    def __sub__(self, other: "Vector3D") -> "Vector3D":
        """Subtract two vectors."""

        return Vector3D(
            self.x - other.x,
            self.y - other.y,
            self.z - other.z,
        )

    def __mul__(self, scalar: float) -> "Vector3D":
        """Multiply a vector by a scalar."""

        return Vector3D(
            self.x * scalar,
            self.y * scalar,
            self.z * scalar,
        )


@dataclass
class PortalFrame:
    """
    Represents a local coordinate frame attached to a portal.

    The frame consists of:
        - origin: portal center
        - right: local X axis
        - up: local Y axis
        - forward: local Z axis / portal normal
    """

    origin: Vector3D
    right: Vector3D
    up: Vector3D
    forward: Vector3D

    @classmethod
    def from_points(
        cls,
        origin: Vector3D,
        target: Vector3D,
    ) -> "PortalFrame":
        """
        Create a portal frame whose forward direction points
        from origin toward target.
        """

        forward = (target - origin).normalized()

        # Use the global Z axis as the reference up direction.
        reference_up = Vector3D(0.0, 0.0, 1.0)

        # If forward is parallel to global Z, use global Y instead
        # so the cross product does not collapse to zero.
        if abs(forward.dot(reference_up)) > 0.999:
            reference_up = Vector3D(0.0, 1.0, 0.0)

        right = forward.cross(reference_up).normalized()
        up = right.cross(forward).normalized()

        return cls(
            origin=origin,
            right=right,
            up=up,
            forward=forward,
        )

    def normal_to_portal(self, point: Vector3D) -> Vector3D:
        """
        Convert a point from normal-space coordinates into
        coordinates relative to this portal frame.
        """

        relative = point - self.origin

        return Vector3D(
            relative.dot(self.right),
            relative.dot(self.up),
            relative.dot(self.forward),
        )

    def portal_to_normal(self, point: Vector3D) -> Vector3D:
        """
        Convert a point from portal-space coordinates back into
        normal-space coordinates.
        """

        return (
            self.origin
            + self.right * point.x
            + self.up * point.y
            + self.forward * point.z
        )