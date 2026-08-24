"""
PORTAL-01
Module 8: Physical Laboratory Integration Engine
"""

from lab.safety.limits import LaboratorySafetyInterlock, SafetyThresholds, SafetyViolationError
from lab.drivers.serial import SerialHardwareDriver
from lab.calibration.procedures import LaboratoryCalibrationEngine, CalibrationCertificate
from lab.hardware.timing import PhysicalTimingSource
from lab.experiment.real_exp001 import RealExperiment001Runner

__all__ = [
    "LaboratorySafetyInterlock",
    "SafetyThresholds",
    "SafetyViolationError",
    "SerialHardwareDriver",
    "LaboratoryCalibrationEngine",
    "CalibrationCertificate",
    "PhysicalTimingSource",
    "RealExperiment001Runner",
]
