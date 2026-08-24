"""
Unit tests for PORTAL-01 Geometry and Spacetime engines.
"""

import math
import numpy as np
import pytest
from geometry.space import Point3D, Space
from geometry.wormhole import Wormhole
from geometry.portal import PortalFrame, Vector3D
from spacetime.shape_function import PowerLawShapeFunction, ExponentialShapeFunction
from spacetime.metric import MorrisThorneMetric
from spacetime.energy_conditions import EnergyConditionEvaluator
from spacetime.signal import SignalSimulator


def test_geometry_space():
    space = Space()
    p1 = Point3D(0, 0, 0)
    p2 = Point3D(3, 4, 0)
    space.add_point("A", p1)
    space.add_point("B", p2)
    assert math.isclose(space.distance_between("A", "B"), 5.0)


def test_geometry_portal_frame():
    origin = Vector3D(0, 0, 0)
    target = Vector3D(10, 0, 0)
    frame = PortalFrame.from_points(origin, target)
    portal_coord = frame.normal_to_portal(target)
    reconstructed = frame.portal_to_normal(portal_coord)
    assert math.isclose(target.x, reconstructed.x, abs_tol=1e-6)
    assert math.isclose(target.y, reconstructed.y, abs_tol=1e-6)
    assert math.isclose(target.z, reconstructed.z, abs_tol=1e-6)


def test_power_law_shape_function():
    r0 = 5.0
    shape = PowerLawShapeFunction(r0=r0, gamma=1.0)
    # Throat condition b(r0) = r0
    assert math.isclose(shape.b(r0), r0)
    # Flare out at throat: b'(r0) = -1 <= 1
    assert shape.b_prime(r0) == -1.0
    # Boundary validation check
    val = shape.validate_conditions()
    assert val["all_passed"] is True


def test_exponential_shape_function():
    r0 = 2.0
    shape = ExponentialShapeFunction(r0=r0, lambda_param=1.5)
    assert math.isclose(shape.b(r0), r0)
    assert shape.b_prime(r0) < 1.0
    val = shape.validate_conditions()
    assert val["all_passed"] is True


def test_morris_thorne_metric():
    r0 = 3.0
    shape = PowerLawShapeFunction(r0=r0, gamma=1.0)
    metric = MorrisThorneMetric(shape_function=shape, c=1.0)
    
    # g_tt is -1.0 when Phi(r) = 0
    assert math.isclose(metric.g_tt(5.0), -1.0)
    
    # g_rr at r=5, b(5) = 9/5 = 1.8 -> 1 - 1.8/5 = 1 - 0.36 = 0.64 -> g_rr = 1/0.64 = 1.5625
    assert math.isclose(metric.g_rr(5.0), 1.0 / 0.64)


def test_energy_conditions_nec_violation():
    r0 = 4.0
    shape = PowerLawShapeFunction(r0=r0, gamma=1.0)
    metric = MorrisThorneMetric(shape_function=shape, c=1.0)
    evaluator = EnergyConditionEvaluator(metric, G=1.0, c=1.0)

    throat_analysis = evaluator.evaluate_throat_state()
    assert throat_analysis["nec_violated"] is True
    assert throat_analysis["exotic_matter_required"] is True
    assert throat_analysis["nec_value_at_r0"] < 0.0


def test_signal_propagation_simulation():
    r0 = 2.0
    shape = PowerLawShapeFunction(r0=r0, gamma=1.0)
    metric = MorrisThorneMetric(shape_function=shape, c=1.0)
    sim = SignalSimulator(metric=metric, c=1.0)

    res = sim.compare_signal_transit(
        normal_distance=100.0,
        r_entrance_boundary=10.0,
        r_exit_boundary=10.0,
        throat_embedded_length=5.0,
    )
    assert res["t_normal_space"] == 100.0
    assert res["t_wormhole_space"] < 100.0
    assert res["speedup_factor"] > 1.0
