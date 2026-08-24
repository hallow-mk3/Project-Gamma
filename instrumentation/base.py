"""
PORTAL-01
Module 5: Instrumentation & DAQ - Base Hardware Interfaces

Defines the standard abstract hardware device contracts so physical devices
(oscilloscopes, TDCs, photometers, DAQ cards) or emulators can plug seamlessly into PORTAL-01.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import numpy as np


@dataclass
class HardwareDeviceInfo:
    """Metadata describing a physical or emulated hardware instrument."""
    device_id: str
    manufacturer: str
    model: str
    serial_number: str
    firmware_version: str
    is_emulated: bool = False
    capabilities: List[str] = None


@dataclass
class RawDataBatch:
    """Immutable acquired data chunk from an instrument."""
    batch_id: str
    device_id: str
    channel_id: int
    timestamps_utc_s: np.ndarray
    raw_values: np.ndarray
    units: str
    dropped_samples_count: int = 0
    metadata: Dict[str, Any] = None


class BaseSensorDevice(ABC):
    """Abstract interface for all PORTAL-01 DAQ hardware instruments."""

    @abstractmethod
    def connect(self) -> bool:
        """Establish communication with hardware device."""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Safely close hardware connection."""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Check connection health."""
        pass

    @abstractmethod
    def configure(self, sample_rate_hz: float, trigger_mode: str, **kwargs) -> bool:
        """Apply hardware configuration."""
        pass

    @abstractmethod
    def acquire_batch(self, num_samples: int, timeout_s: float = 5.0) -> RawDataBatch:
        """Read a continuous batch of timestamped data from the hardware."""
        pass

    @abstractmethod
    def get_device_info(self) -> HardwareDeviceInfo:
        """Return device metadata."""
        pass
