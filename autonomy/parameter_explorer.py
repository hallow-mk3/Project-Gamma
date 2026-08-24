"""
PORTAL-01
Module 11: Autonomous Research - Parameter Explorer

Performs multi-dimensional parameter space sweeps across theoretical metrics,
instrument thresholds, and geometric properties to identify regions of maximal model variance.
"""

from typing import Dict, Any, List
import numpy as np


class ParameterExplorer:
    """
    Automates exploration of geometric, spacetime, and instrument parameter spaces.
    """

    @staticmethod
    def generate_grid_sweep(
        param_ranges: Dict[str, tuple[float, float, int]]
    ) -> List[Dict[str, float]]:
        """
        Generates Cartesian product parameter combinations.
        param_ranges format: {"throat_radius": (1.0, 20.0, 5), "u0": (0.05, 0.5, 5)}
        """
        keys = list(param_ranges.keys())
        grids = [np.linspace(param_ranges[k][0], param_ranges[k][1], param_ranges[k][2]) for k in keys]
        mesh = np.meshgrid(*grids, indexing="ij")
        
        combinations = []
        num_points = mesh[0].size
        for idx in range(num_points):
            pt = {}
            for i, k in enumerate(keys):
                pt[k] = float(mesh[i].ravel()[idx])
            combinations.append(pt)
        return combinations
