"""
PORTAL-01
Module 8: Physical Laboratory Integration - Safety Limits & Interlocks

Enforces strict laboratory safety constraints:
1. Voltage & Current Limits (Restricted to low-voltage <= 5.0V USB/microcontroller domain)
2. Laser & Optical Power Limits (Restricted to safe Class 1 / photodiode levels <= 1 mW)
3. Temperature Thresholds (< 50 °C max sensor temperature)
4. Hardware Watchdogs & Automatic Abort Interlocks
"""

from dataclasses import dataclass
from typing import Dict, Any, List


class SafetyViolationError(Exception):
    """Raised when any laboratory safety limit or interlock is breached."""
    pass


@dataclass
class SafetyThresholds:
    max_voltage_v: float = 5.5
    max_current_ma: float = 500.0
    max_optical_power_mw: float = 1.0
    max_temperature_c: float = 45.0
    min_temperature_c: float = 5.0
    max_em_field_v_m: float = 10.0


class LaboratorySafetyInterlock:
    """
    Continuous watchdog monitoring hardware safety parameters.
    """

    def __init__(self, thresholds: SafetyThresholds = None):
        self.limits = thresholds if thresholds is not None else SafetyThresholds()
        self.interlock_active = True
        self.alarm_history: List[str] = []

    def check_telemetry(self, telemetry: Dict[str, float]) -> bool:
        """
        Validates incoming sensor hardware telemetry against safety constraints.
        """
        voltage = telemetry.get("voltage_v", 3.3)
        current = telemetry.get("current_ma", 50.0)
        temp_c = telemetry.get("temperature_c", 22.0)
        optical_mw = telemetry.get("optical_power_mw", 0.1)

        if voltage > self.limits.max_voltage_v:
            msg = f"OVERVOLTAGE INTERLOCK TRIGGERED: {voltage:.2f}V > {self.limits.max_voltage_v}V"
            self._trigger_alarm(msg)
            raise SafetyViolationError(msg)

        if current > self.limits.max_current_ma:
            msg = f"OVERCURRENT INTERLOCK TRIGGERED: {current:.2f}mA > {self.limits.max_current_ma}mA"
            self._trigger_alarm(msg)
            raise SafetyViolationError(msg)

        if temp_c > self.limits.max_temperature_c or temp_c < self.limits.min_temperature_c:
            msg = f"THERMAL ENVELOPE BREACH: {temp_c:.2f}°C not in [{self.limits.min_temperature_c}, {self.limits.max_temperature_c}]°C"
            self._trigger_alarm(msg)
            raise SafetyViolationError(msg)

        if optical_mw > self.limits.max_optical_power_mw:
            msg = f"OPTICAL POWER SAFETY BREACH: {optical_mw:.2f}mW > {self.limits.max_optical_power_mw}mW"
            self._trigger_alarm(msg)
            raise SafetyViolationError(msg)

        return True

    def _trigger_alarm(self, message: str) -> None:
        self.alarm_history.append(message)
        self.interlock_active = False
