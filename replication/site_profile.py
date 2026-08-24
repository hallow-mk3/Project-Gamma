"""
PORTAL-01
Module 9: Replication & Multi-Lab - Site Profiles & Heterogeneous Hardware

Models independent laboratory environments, distinct hardware vendors,
and site-specific noise and calibration characteristics.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List
import numpy as np


@dataclass
class LaboratorySiteProfile:
    """Configuration profile representing an independent laboratory facility."""
    site_id: str
    facility_name: str
    location: str
    primary_instrument_vendor: str
    hardware_model: str
    lsb_resolution_ps: float
    hardware_rms_jitter_ps: float
    ambient_nominal_temp_c: float
    temp_stability_c: float
    ambient_em_v_m: float
    operator_blinded: bool = True
    calibration_uncertainty_ps: float = 12.0


def create_standard_dual_lab_profiles() -> tuple[LaboratorySiteProfile, LaboratorySiteProfile]:
    """
    Creates two distinct, heterogeneous laboratory site profiles for cross-lab verification:
    - Lab A (Primary Lab): Low-jitter Pico-based microcontroller TDC, high thermal stability
    - Lab B (Independent Verification Lab): High-speed FPGA / STM32-based TDC with distinct jitter profile
    """
    lab_a = LaboratorySiteProfile(
        site_id="SITE-ALPHA-01",
        facility_name="PORTAL-01 Primary Open Lab",
        location="Node-A (Cleanroom ISO-7)",
        primary_instrument_vendor="OpenHardware-Lab",
        hardware_model="MCU-Pico-TDC-v1",
        lsb_resolution_ps=10.0,
        hardware_rms_jitter_ps=35.0,
        ambient_nominal_temp_c=21.0,
        temp_stability_c=0.01,
        ambient_em_v_m=0.03,
        operator_blinded=True,
        calibration_uncertainty_ps=10.0,
    )

    lab_b = LaboratorySiteProfile(
        site_id="SITE-BETA-02",
        facility_name="Independent Collaborator Verification Facility",
        location="Node-B (Underground Shielded Lab)",
        primary_instrument_vendor="Independent-FPGA-Instruments",
        hardware_model="FPGA-TDC-Array-X200",
        lsb_resolution_ps=5.0,
        hardware_rms_jitter_ps=28.0,  # Lower jitter FPGA device
        ambient_nominal_temp_c=19.5,  # Different ambient baseline
        temp_stability_c=0.005,
        ambient_em_v_m=0.008,  # Better EM shielding
        operator_blinded=True,
        calibration_uncertainty_ps=8.0,
    )

    return lab_a, lab_b
