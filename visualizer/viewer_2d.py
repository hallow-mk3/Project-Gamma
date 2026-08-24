"""
PORTAL-01
Module 1: Geometry Engine

2D visualization for normal-space geometry and a
hypothetical wormhole shortcut.
"""

import matplotlib.pyplot as plt

from geometry.space import Point3D


def plot_geometry(
    point_a: Point3D,
    point_b: Point3D,
    normal_distance: float,
    wormhole_distance: float,
) -> None:
    """
    Visualize two points, their normal-space connection,
    and a conceptual wormhole shortcut.
    """

    fig, ax = plt.subplots(figsize=(10, 7))

    # Draw normal-space path.
    ax.plot(
        [point_a.x, point_b.x],
        [point_a.y, point_b.y],
        linestyle="--",
        linewidth=2,
        label=f"Normal space: {normal_distance:.2f} units",
    )

    # Draw points.
    ax.scatter(point_a.x, point_a.y, s=150, label="Point A")
    ax.scatter(point_b.x, point_b.y, s=150, label="Point B")

    # Draw conceptual wormhole shortcut.
    midpoint_x = (point_a.x + point_b.x) / 2
    midpoint_y = max(point_a.y, point_b.y) + 25

    ax.plot(
        [point_a.x, midpoint_x, point_b.x],
        [point_a.y, midpoint_y, point_b.y],
        linewidth=3,
        label=f"Hypothetical shortcut: {wormhole_distance:.2f} units",
    )

    # Labels.
    ax.annotate(
        "A",
        (point_a.x, point_a.y),
        xytext=(8, 8),
        textcoords="offset points",
        fontsize=12,
    )

    ax.annotate(
        "B",
        (point_b.x, point_b.y),
        xytext=(8, 8),
        textcoords="offset points",
        fontsize=12,
    )

    ax.set_title("PORTAL-01: Hypothetical Geometry Model")
    ax.set_xlabel("X coordinate")
    ax.set_ylabel("Y coordinate")
    ax.grid(True, alpha=0.3)
    ax.legend()

    plt.tight_layout()
    plt.show()